# Resubmission Protocol (Text-Only Microedit & Physical Isolation)

Use this reference **only** in `rebuttal` `resubmission` mode (porting an already-polished manuscript to a new target venue while absorbing prior reviewer concerns under strict text-only / frozen-bibliography / never-overwrite constraints). Do **not** activate this protocol for ordinary OpenReview rebuttals or response letters.

## Scope & Hard Invariants

- **Never overwrite prior submission directories.** The new target venue always composes into a brand-new sibling directory via atomic `mkdir` (never `mkdir -p`, never mutate the base directory).
- **Physical copies only — no cross-directory `\input{../...}` or symlinks.** Symlinks break Overleaf zip export; cross-directory `\input` risks mutating prior submissions.
- **Frozen bibliography & claims (default text-only mode).** No new experiments, no new theorems, no new `\cite{...}` or `.bib` edits, and no silent deletion of existing `\cite{...}` (`delete_existing_cite` blocked unless explicitly authorized). Citation issues are handled via `integrity-audit` (`citation` mode, `--soft-only`) as sentence-softening microedits.
- **Escalate out-of-scope concerns.** If prior reviews demand genuinely new experiments, new theorems, or framework redesign, stop and surface `BLOCKED (out_of_scope_microedit)` for the user to decide whether to relax constraints or run full research/writing workflows.

## Phase 0: Physical Isolation Setup

```bash
set -euo pipefail
[[ "$TARGET_VENUE" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "Expected a single venue directory name" >&2; exit 2; }
NEW_VENUE_DIR="$(dirname -- "$PAPER_BASE_DIR")/$TARGET_VENUE"
mkdir -- "$NEW_VENUE_DIR" || {
  echo "ERROR: cannot create a fresh venue directory; never overwrite prior submissions." >&2
  exit 1
}
mkdir -p "$NEW_VENUE_DIR/.aris"
```

Composition rules:
1. **`main.tex`**: fresh skeleton for the target venue `.sty`, transferring `\title{}`, `\author{}` (anonymized if double-blind), abstract, and section `\input` lines.
2. **Sections & macro files**: copy reviewed regular files into matching package-local subdirectories, not entire trees or symlinks.
3. **Figures**: copy only the used figure assets into package-local paths (no `../Figure/` escape); inspect metadata for anonymity.
4. **Bibliography**: physically copy the approved frozen database(s) into the **new package**, byte-for-byte, during initial composition (before enforcing the edit whitelist). For a single database, in the fresh target directory:

```bash
set -euo pipefail
[[ -f "$APPROVED_BIB" && ! -L "$APPROVED_BIB" ]]
[[ ! -e "$NEW_VENUE_DIR/references.bib" && ! -L "$NEW_VENUE_DIR/references.bib" ]]
cp -- "$APPROVED_BIB" "$NEW_VENUE_DIR/references.bib"
cmp -- "$APPROVED_BIB" "$NEW_VENUE_DIR/references.bib"
```

   Use `\bibliographystyle{<venue-bst>}` and `\bibliography{references}` in the package's `main.tex`. Include required nonstandard BST, class, style and other approved inputs as regular files; for multiple databases preserve distinct local names. Never point to an ancestor, use symlinks or “fix” a missing key by modifying the frozen Bib. Record source/package digests in the **local ledger**, not in the source submission. A byte mismatch, missing dependency or uncertain disclosure scope blocks delivery.

Generate `$NEW_VENUE_DIR/.aris/edit_whitelist.yaml`:

```yaml
allowed_paths:
  - "sec/*.tex"
  - "sections/*.tex"
  - "main.tex"
  - "appendix.tex"
forbidden_paths:
  - "**/*.bib"
  - "**/*.sty"
  - "**/*.bst"
  - "../*Submission/**"
  - "../*Camera/**"
  - "templates/**"
forbidden_operations:
  - new_cite             # blocks adding \cite/\citep/\citet/\citeauthor
  - delete_existing_cite # blocks silent removal of existing \cite{...}
  - new_bibitem          # blocks adding \bibitem entries
  - new_theorem_env      # blocks adding theorem/lemma/proposition/corollary envs
  - numerical_claim      # blocks introducing numbers/metrics absent from original/verified results
rationale: "Resubmission text-only microedit mode; bibliography and core results frozen."
```

## Phase 0.5: Clean Compile + 5-Layer Anonymity Scan (Zero Text Edits)

1. **Compile & measure page budget** via `paper-compile` (`compile` + `submission-check` against verified target-venue official rules).
2. **5-Layer Anonymity Scan** (mandatory for double-blind venues; skip only if explicitly non-double-blind):
   1. **Surface identifiers**: author surnames, affiliations, lab codenames, institution names, grant IDs.
   2. **Self-citation phrasing**: first-person self-citations (`\b(we|our|my|I)\s+(showed|proved|demonstrated|prior work|earlier paper|previous paper)\b`) → rewrite to third-person (`X et al. [year] showed...`).
   3. **Acknowledgments & funding**: comment out institution-specific thanks, named collaborators, grant numbers.
   4. **Cross-rebuttal references**: remove any mention of prior venue names, prior rebuttal discussions, or "addressing Reviewer N from venue X".
   5. **Internal codenames / project links**: repo URLs (`github.com/<user>/<project>`), internal wiki/Slack links, identifying dataset codenames, PDF metadata (`pdfinfo`).
3. **Residual markup scan**: flag leftover `\revise{}`, `\fix{}`, `\new{}`, `\todo{}`, `\textcolor{red}{}` from prior camera-ready/rebuttal passes.

Any hit in layers 1–5 pauses with `BLOCKED (anonymity_scan_failed)` until resolved or explicitly waived by the user. Write initial snapshot to `$NEW_VENUE_DIR/BASELINE.md`.

## Phase 1: Parallel Read-Only Audits & Concern Atomization

Run applicable audits read-only on `$NEW_VENUE_DIR/`:
- `proof-checker` (`--restatement-check`) when theorems/proofs exist
- `integrity-audit` (`claim` mode) — numerical fidelity against verified results
- `integrity-audit` (`citation` mode, `--soft-only`) — sentence-softening proposals without `.bib` mutations
- Atomize prior reviews into `$NEW_VENUE_DIR/KNOWN_WEAKNESSES.md` (`W1, W2, ...` with `severity`, `type`, `source`, `concern`, `addressability: text-fixable | partial | unaddressable-under-constraints`, `recommended_fix`).

## Phase 2: Bounded Microedit Loop (`paper-write` + `research-review`)

1. Snapshot `$NEW_VENUE_DIR/` to `$NEW_VENUE_DIR/.aris/snapshots/round-0/` via `rsync -a --exclude='.aris' --exclude='*.pdf' --exclude='*.aux'` (works with or without Git).
2. Apply targeted microedits via `paper-write` (`revision` / `compression` modes) where **every edit cites a `W<n>` ID or Phase 1 audit finding ID** and obeys `edit_whitelist.yaml`.
3. After each round (default max 2 rounds; a 3rd round requires explicit user approval), generate `diff -ruN` against the prior snapshot:
   - Verify whitelist compliance (`forbidden_paths` and `forbidden_operations` untouched).
   - Run selective regression checks: if theorem environments changed → re-run `proof-checker`; if numbers/metrics changed → re-run `integrity-audit (claim)`.
   - Review via fresh `research-review` (`paper` / `writing` mode) and stop once converged (no new CRITICAL/MAJOR text-fixable findings, within page limit, audits clean).

## Page-Shrink Heuristic (Ordered Least-Risky to Most-Risky)

Stop as soon as verified page count fits the target venue limit:
1. Compress Conclusion / Future Work prose (~0.3–0.7 pages).
2. Tighten Abstract / Introduction hedging (~0.2–0.4 pages).
3. Move non-load-bearing figures to Appendix (~0.5–1.0 pages/figure).
4. Move proof sketches / extended remarks to Appendix (keep theorem statements + 1-line intuition in main; ~0.5–2.0 pages).
5. Condense Related Work prose into a structured comparison table (~0.3–0.5 pages).

Forbidden under text-only shrink: dropping experiments, dropping main theorems, or deleting citations. If still over budget after step 5, emit `BLOCKED (page_shrink_failed_under_constraints)` for user decision.

## Phase 3: Adversarial Residual-Risk Gate & Final Verification

1. Optional high-stakes pass: `research-review` (`adversarial` mode) to triage residual critical risks into `text-fixable` vs `user escalation queue (outside text-only constraint)`.
2. Final `paper-compile` (`compile` + `submission-check`) + final `integrity-audit` (`claim` mode; plus `forensics` mode if opted in).
3. Generate full unified diff `$NEW_VENUE_DIR/.aris/DIFF_REPORT.md` vs `$PAPER_BASE_DIR` and master ledger `$NEW_VENUE_DIR/RESUBMIT_REPORT.{md,json}`.
4. **Portable source check**: enumerate the intended deliverable (manuscript, frozen Bib, style and figure dependencies only; exclude snapshots, reports, prior reviews and build outputs). Copy only that manifest into a fresh independent temporary directory outside the project. With no custom `TEXINPUTS`/`BIBINPUTS`/`BSTINPUTS` pointing back, compile from scratch there. Inspect the **last-pass** TeX log and BibTeX/Biber diagnostics for unresolved keys, confirm expected keys resolve in the generated bibliography (`.bbl`) and corresponding citations/reference text actually render in the PDF (not `[?]`). Compare packaged Bib bytes to the frozen source. `latexmk` exit 0 alone is insufficient. For a non-citing manuscript, state that explicitly instead of claiming citation verification.
5. If Overleaf upload is explicitly requested, hand off strictly to `overleaf-sync` (never invent a parallel push path).
