---
name: overleaf-sync
description: "Two-way sync between a local paper directory and an Overleaf project, so ARIS audit/edit workflows stay on the local copy while collaborators edit in the Overleaf web UI. Use when user says \"同步 overleaf\", \"overleaf sync\", \"推送到 overleaf\", \"connect overleaf\", \"Overleaf 桥接\", \"pull overleaf\", \"push overleaf\", or wants to bridge their ARIS paper directory with an Overleaf project."
argument-hint: "[setup <project-id> | refresh <project-id> | pull | push | status]"
allowed-tools: Bash(*), Read, Grep, Glob, Edit, Write, Skill
---

# Overleaf Sync

Bridge a local paper directory with an Overleaf project so that:

- **You** can keep editing in the Overleaf web UI (or share editing access with collaborators)
- **ARIS** can read your changes, run audits (`/integrity-audit (claim mode)`, `/integrity-audit (citation mode)`, `/research-review`), and push fixes back

This uses the official **Overleaf Git bridge** (Premium feature). The agent **never sees your authentication token** — you do the one-time auth manually so the token is handled by Git's configured credential helper, not chat history or `.git/config`. On Linux, the bundled setup script uses the memory-only `cache` helper, so credentials expire when that cache exits.

<!-- Adapted from wanshuiyin/Auto-claude-code-research-in-sleep@26b95cfa under the MIT license; see ../ARIS-UPSTREAM-LICENSE.txt. -->

## ResearchWorld / Pi compatibility and safety overrides

These rules override conflicting examples below:

- For this ResearchWorld installation, **RESEARCHWORLD_SHARED_ROOT** points to the current checkout’s `projects/_shared`; helper scripts are under its `tools/` directory.
- `overleaf_setup.sh` remains user-terminal-only. Never request, echo, log, or handle an Overleaf token in Pi/HAPI.
- Copy only explicitly reviewed manuscript paths through `scripts/prepare_sync.py`; do not mirror a whole tree or propagate deletions. The helper's preview digest binds roots, exact paths and before/after bytes.
- Stage only the intended paths reported by `git status --short`; never use `git add -A`.
- Separate local preparation, an authorized local commit and remote transmission. A push request may prepare a plan; the exact destination, branch, commit and outgoing range must be shown and explicitly approved before any transmission.
- All unattended `fetch`, `pull`, and `push` commands must set `GIT_TERMINAL_PROMPT=0`; an expired credential fails closed instead of waiting for input.
- Do not force-push, hard-reset, rewrite history, or overwrite collaborator changes.

## When to Use This Skill

- You want to use Overleaf as the editing surface (better collaboration, shared with team) but still run ARIS pipelines locally
- You want to take an existing local ARIS paper and push it to Overleaf for a co-author to edit
- A collaborator made changes in Overleaf and you want to pull + diff them before continuing local work

## Constants

- **CLONE_DIR_DEFAULT** = `paper-overleaf` (sibling of existing `paper/`, NOT inside `paper/`)
- **CREDENTIAL_HELPER** = `osxkeychain` (macOS) / `manager` (Windows) / `cache` (Linux fallback)
- **TOKEN_HANDLING** = **NEVER write token to disk, argv, URL, env var, or chat**. User enters it once in a terminal-only hidden prompt; the script sends it through stdin to the configured Git credential helper.

## Architecture

```
┌─────────────────┐       git pull/push      ┌─────────────────┐
│  Local paper/   │ ◄─── rsync ──── ►       │ paper-overleaf/ │ ◄──► Overleaf web
│  (ARIS audits)  │                          │ (git bridge)    │     (collaborators)
└─────────────────┘                          └─────────────────┘
```

The `paper-overleaf/` directory is a **git clone of the Overleaf project**. `paper/` remains the active local editing copy. Synchronize only approved files with the bundled `scripts/prepare_sync.py` (reverse direction for pull); neither a local copy nor a local commit contacts Overleaf.

**Single-source-of-truth rule**: at any given time, treat *one* of them as authoritative for active editing. Switch directions explicitly with `pull` or `push`, and run a `status` check before either to surface unexpected divergence.

## Sub-commands

### `setup <project-id>` — one-time

Sets up the bridge for a new Overleaf project. **The user runs this in their own terminal, never through the agent.** The skill ships with a hardened setup script that:

1. Refuses to run unless stdin/stdout are a TTY (won't run inside an agent harness)
2. Reads the token from a hidden prompt (no chat history, no shell history)
3. Sends the token only through Git's credential stdin; it never appears in clone arguments or the remote URL
4. Configures a repository-local credential helper (`osxkeychain`, `manager`, or Linux memory cache)
5. Installs a token-pattern pre-commit check as defense in depth. It checks staged diff content, not every outgoing blob or the full history; this is not permission to skip reviewing the complete outgoing range.

The agent's only role here is to print the user instruction:

```
Run this in your own terminal (NOT through me), from the project root that contains `paper/`:

    cd <target-project-root>
    bash <ResearchWorld-root>/projects/_shared/tools/overleaf_setup.sh <project-id-or-url> paper-overleaf

When it finishes, tell me "setup done" and I'll verify.
```

After the user reports "setup done", the agent verifies (token-free):

```bash
git -C paper-overleaf status --short
# Do not print raw remote URLs or credential-helper values.
# A fetch is a separate authorized remote read, not part of offline status.
git -C paper-overleaf rev-parse --verify HEAD >/dev/null 2>&1 && git -C paper-overleaf log --oneline -3 || echo "empty Overleaf project: no commits yet"
ls paper-overleaf/.git/hooks/pre-commit             # must exist
bash <ResearchWorld-root>/projects/_shared/tools/overleaf_audit.sh paper-overleaf   # must report "Audit clean"
```

If `paper-overleaf/` exists but is empty, prepare only the explicitly reviewed initial manuscript file list. Before initial transmission, confirm the remote is empty through an authorized remote read; an empty local directory is not proof of an empty remote.

If credentials expire later, the user refreshes them in their own terminal without recloning:

```bash
bash <ResearchWorld-root>/projects/_shared/tools/overleaf_setup.sh --refresh <project-id-or-url> paper-overleaf
```

This updates the configured credential helper entry for the existing token-free remote; it does not rewrite history or touch paper files.

### `pull` — before each editing session

Use this network operation only within the user's authorized sync scope for the named project, with a clean bridge and no unrelated staged changes. If credentials or permission are unavailable, leave the local files untouched. A default `status` remains offline.

```bash
if ! git -C paper-overleaf rev-parse --verify HEAD >/dev/null 2>&1; then
  echo "Empty Overleaf project: use the initial-population branch of the push workflow."
  exit 1
fi
BEFORE=$(git -C paper-overleaf rev-parse HEAD)
GIT_TERMINAL_PROMPT=0 git -C paper-overleaf pull --ff-only

# Show what changed since this pull started
git -C paper-overleaf diff --stat "$BEFORE"..HEAD
git -C paper-overleaf diff "$BEFORE"..HEAD -- 'sec/*.tex'        # detailed view for prose changes
```

**Diff protocol — DO NOT blindly merge into local `paper/`.** Overleaf edits frequently include:

- **Half-finished sentences** (collaborator clicked save mid-thought)
- **Typos** that aren't in canonical references (`Lrage` for `Large`)
- **Commented-out blocks** that may be intentional or may be a stash
- **Number changes** that should re-trigger `/integrity-audit (claim mode)`
- **Cite key changes** that should re-trigger `/integrity-audit (citation mode)`

For each diff hunk, decide one of:

| Hunk character | Action |
|----------------|--------|
| Clean editorial improvement | Sync into `paper/`, no audit needed |
| Numerical / claim change | Sync, then re-run `/integrity-audit (claim mode)` |
| New `\cite{...}` | Sync, then re-run `/integrity-audit (citation mode)` |
| Half-sentence / obvious typo | Flag to user, do NOT auto-sync |
| New section / restructure | Stop, ask user before syncing |

After deciding per-hunk:

```bash
PREP="$RESEARCHWORLD_SHARED_ROOT/skills/overleaf-sync/scripts/prepare_sync.py"
python3 "$PREP" paper-overleaf paper sec/0.abstract.tex
```

Review the resulting file/byte-hash plan, then repeat exactly with `--apply <preview_sha256>` only if the whole file is approved. For a subset of hunks, use scoped native edits rather than copying the whole file. The roots must be existing, disjoint, trusted local directories; changed previews and links are refused.

### `push` — after local editing

Use after ARIS skills have edited `paper/` and you want collaborators on Overleaf to see the changes.

First inspect the bridge's actual state. Within an authorized sync, refresh the named remote noninteractively and refuse divergence or drift; do not overwrite collaborator changes. If the bridge has no HEAD, confirm through an authorized remote read that the remote has no branches before preparing a single reviewed initial commit. Unknown remote state is not approval to transmit.

**Local preparation:** explicitly name every collaborator-visible file, including required Bib, style and figure assets. Review contents, TeX comments and image/PDF metadata; extensions are not a disclosure policy. Use the technical allowlist helper, not exclusion-only `rsync`:

```bash
PREP="$RESEARCHWORLD_SHARED_ROOT/skills/overleaf-sync/scripts/prepare_sync.py"
python3 "$PREP" paper paper-overleaf main.tex sec/method.tex references.bib
```

The helper rejects directories, traversal, links, hidden/private names and known credential patterns; it is not general DLP. Show the before/after hashes and actual content changes. After approval of this **local copy**, repeat exactly with `--apply <preview_sha256>`. No deletion, Git operation or network call occurs in the helper. A changed plan is refused. Work on quiescent trees; after interruption inspect both copies and preview again.

**Local commit:** only when authorized, check that the complete changed/staged file list is exactly the approved plan, with no unrelated pre-existing index content. Stage those exact paths, show staged diff/stat including new files and binary hashes, then create the local commit. Report **prepared, not transmitted** and record the exact commit ID.

**Separate transmission gate:** show the named project, branch, exact commit and entire outgoing range on the verified common base, not only the tip diff. The initial population must be a single reviewed root commit on a confirmed empty remote. Stop on unknown state, drift, unreviewed history or unknown hooks/configuration. Only after explicit approval for that transmission may the named commit be sent:

```bash
# APPROVED_COMMIT and APPROVED_BRANCH must match the separately approved plan.
GIT_TERMINAL_PROMPT=0 git -C paper-overleaf push origin "$APPROVED_COMMIT:refs/heads/$APPROVED_BRANCH"
```

Do not force, push tags/other refs, or silently retry after rejection. Confirm the actual remote branch equals the approved commit before reporting synchronization success; a prepared local tree, local commit or successful helper exit is not remote success.

**Commit message protocol**: include the ARIS skill that produced the change so collaborators on Overleaf understand provenance. Examples:

- `paper-write: regenerated sec/3.assurance after audit cascade refactor`
- `integrity-audit (citation): fix 14 metadata entries (madaan2023, lee2024, ...)`
- `integrity-audit (claim): correct sec/5 numbers vs results/run_2026_04_19.json`

**Confirmation gate**: `push` writes to a shared resource. ALWAYS show the user the staged diff/stat (and a representative hunk for prose changes) before running `git push`, then wait for explicit confirmation. `auto: true` does not bypass this remote-write approval boundary.

### `status` — diagnostic

```bash
echo 'Offline status: cached tracking refs only; remote freshness is unknown until an authorized fetch.'
echo "=== Remote-vs-local divergence ==="
if git -C paper-overleaf rev-parse --verify HEAD >/dev/null 2>&1; then
  BRANCH=$(git -C paper-overleaf branch --show-current)
  REMOTE_REF="origin/$BRANCH"
  if git -C paper-overleaf show-ref --verify --quiet "refs/remotes/$REMOTE_REF"; then
    git -C paper-overleaf log --oneline HEAD.."$REMOTE_REF"    # remote ahead
    git -C paper-overleaf log --oneline "$REMOTE_REF"..HEAD    # local ahead
  else
    echo "No remote-tracking ref for $BRANCH (initial push may be pending)."
  fi
else
  echo "Empty Overleaf project: no local commit yet."
fi
echo "=== paper/ vs paper-overleaf/ divergence ==="
diff -rq --brief paper/ paper-overleaf/ 2>/dev/null \
  | grep -v "Only in paper/.*\.\(aux\|log\|out\|fls\|fdb_latexmk\|bbl\|blg\|synctex\|toc\)" \
  | grep -v "Only in paper-overleaf/.git" \
  | grep -v "DS_Store"
```

Assess after an authorized fresh fetch. Missing tracking ref, detached HEAD, stale fetch or a failed comparison means UNKNOWN, not clean. Check `git -C paper-overleaf status --porcelain` separately: preserve any staged, unstaged or untracked work and inspect before syncing. Directory agreement does not imply remote agreement.

| Remote ahead? | Local commits ahead? | Paper sources differ? | Interpretation (status only; no automatic sync) |
|---|---|---|---|
| No | No | No | Clean only if the clone is clean too. |
| No | Yes | Either | Local commits not pushed. Review outgoing commits and any additional edits. |
| No | No | Yes | Inspect both copies to identify which changed; do not infer direction. |
| Yes | No | No | Remote updates pending; check fast-forward eligibility before any approved pull. |
| Yes | No | Yes | Reconcile paper edits with incoming updates before syncing. |
| Yes | Yes | Either | Histories diverged. Stop and surface both sides; never force sync. |

## Conflict Resolution

If `git pull --ff-only` fails because of true divergence:

1. **Do not** run `git pull` (which would auto-merge).
2. **Do not** run `git reset --hard` or `git push --force` (destructive).
3. Resolve the current upstream with `git -C paper-overleaf rev-parse --abbrev-ref --symbolic-full-name '@{upstream}'`, then show the user the upstream-only and local-only commits with `git -C paper-overleaf log <upstream> ^HEAD` and `git -C paper-overleaf log HEAD ^<upstream>`.
4. Ask the user which side to take per file, or to manually merge in Overleaf and then re-pull.

## Token Security — Defense in Depth

Use these technical guards as defense in depth, not a complete token/DLP or remote-approval guarantee. Review the explicit file list and the entire outgoing range separately; local preparation cannot authorize or prove transmission.

| Layer | Guard | Where enforced |
|-------|-------|---------------|
| 1. Setup | `overleaf_setup.sh` refuses to run without an interactive TTY (agents don't have one) | `tools/overleaf_setup.sh` |
| 2. Input | Token is read by `read -s` (hidden prompt, no shell history, never enters chat) | `tools/overleaf_setup.sh` |
| 3. Storage | Token goes through Git credential stdin into a repository-local supported helper; clone arguments and the remote URL remain token-free | `tools/overleaf_setup.sh` |
| 4. Commits | The pre-commit token-pattern check examines staged diff content; inspect all outgoing blobs/history separately | auto-installed by setup script |
| 5. Audit | `overleaf_audit.sh` scans working tree, remote URLs, git history, credential files | `tools/overleaf_audit.sh` |

Behavioral rules (still apply, but secondary):

- **Never** ask the user to paste a token into chat. If they do anyway: (a) acknowledge it, (b) tell them to revoke it at https://www.overleaf.com/user/settings, (c) recover via keychain if already primed.
- **Never** write a token to a file (`.env`, `.netrc`, `tools/*.sh`, etc.) committed to any repo.
- **Never** include a token in a `git remote -v` URL — strip it after clone.
- On `401 Unauthorized` from push/pull, tell the user the credential helper entry expired and ask them to run `overleaf_setup.sh --refresh <project-id-or-url> [clone-dir]` in their own terminal. Do **not** ask for a fresh token in chat.

## Mutual-Exclusion Rule

The single biggest source of pain in two-way sync is **simultaneous editing on both sides**.

- If the user is in an active Overleaf editing session, ARIS skills should **read-only** access `paper/` until the user runs `/overleaf-sync pull`.
- If an agent is in the middle of `/paper-write` or `/rebuttal` resubmission microedits, the user should pause Overleaf editing until the pass finishes and `/overleaf-sync push` is run.

When in doubt, run `status` first.

## Output Contract

- `paper-overleaf/` directory at repo root, git clone of Overleaf project (origin URL has NO token)
- `paper/` directory unchanged in role — still the ARIS working copy
- Each operation reports its actual stage: previewed / copied locally / committed locally / transmitted and remotely confirmed, with file list, commit identity and any unverified boundary. Never call local preparation a completed remote sync.

## See Also

- `/integrity-audit (claim mode)` — re-run after pulling Overleaf changes that touch numbers
- `/integrity-audit (citation mode)` — re-run after pulling Overleaf changes that add/edit `\cite{...}`
- `/paper-compile` — local LaTeX build; Overleaf compiles independently in the cloud
- Overleaf Git bridge docs: https://www.overleaf.com/learn/how-to/Using_Git_and_GitHub
