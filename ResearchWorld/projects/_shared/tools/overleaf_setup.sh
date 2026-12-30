#!/usr/bin/env bash
# overleaf_setup.sh — Overleaf Git bridge setup and credential refresh.
#
# CRITICAL: this script is meant to be run by the USER directly in their terminal,
# NEVER through an LLM agent. The user types the token into a hidden prompt. The
# token is sent only through stdin to Git's credential interface; it never appears
# in process arguments, a clone URL, output, or repository configuration.
#
# Usage:
#   bash tools/overleaf_setup.sh <project-id-or-url> [clone-dir]
#   bash tools/overleaf_setup.sh --refresh <project-id-or-url> [clone-dir]
#
# Example:
#   bash tools/overleaf_setup.sh https://www.overleaf.com/project/69e478... paper-overleaf
set -euo pipefail

# ── Refuse to run from a non-interactive context (i.e. inside an agent) ────────
if [ ! -t 0 ] || [ ! -t 1 ]; then
    echo "ERROR: overleaf_setup.sh requires an interactive terminal."
    echo "       Do NOT run this through an LLM agent — run it yourself in a terminal."
    echo "       The token must be typed into a hidden prompt, not pasted into chat."
    exit 1
fi

# ── Args ──────────────────────────────────────────────────────────────────────
MODE=setup
if [ "${1:-}" = --refresh ]; then
    MODE=refresh
    shift
fi
if [ $# -lt 1 ]; then
    echo "Usage: $0 [--refresh] <project-id-or-url> [clone-dir]"
    echo ""
    echo "  project-id-or-url:  e.g. 'abc123def456' or 'https://www.overleaf.com/project/abc123def456'"
    echo "  clone-dir:          defaults to 'paper-overleaf'"
    echo "  --refresh:          update credentials for an existing token-free clone"
    exit 1
fi

RAW_INPUT="$1"
CLONE_DIR="${2:-paper-overleaf}"
# Strip URL down to project ID
PROJECT_ID="${RAW_INPUT##*/}"
PROJECT_ID="${PROJECT_ID%%\?*}"
if ! [[ "$PROJECT_ID" =~ ^[a-f0-9]{20,}$ ]]; then
    echo "ERROR: project ID '$PROJECT_ID' does not look like an Overleaf project ID."
    echo "       Expected a hex string of 20+ characters."
    exit 1
fi

if [ "$MODE" = setup ] && [ -e "$CLONE_DIR" ]; then
    echo "ERROR: '$CLONE_DIR' already exists. Use --refresh for an existing clone, or choose another dir."
    exit 1
fi
if [ "$MODE" = refresh ]; then
    if [ ! -d "$CLONE_DIR/.git" ]; then
        echo "ERROR: '$CLONE_DIR' is not an existing Git clone."
        exit 1
    fi
    EXPECTED_REMOTE="https://git.overleaf.com/${PROJECT_ID}"
    ACTUAL_REMOTE=$(git -C "$CLONE_DIR" remote get-url origin 2>/dev/null || true)
    if [ "$ACTUAL_REMOTE" != "$EXPECTED_REMOTE" ]; then
        echo "ERROR: origin does not match the expected token-free Overleaf URL."
        exit 1
    fi
fi
# ── Read token securely (no echo, never enters shell history) ─────────────────
echo "Setting up Overleaf bridge for project $PROJECT_ID → ./$CLONE_DIR/"
echo ""
echo "Get a token at: https://www.overleaf.com/user/settings → Git Integration → Create Token"
echo ""
read -r -s -p "Paste Overleaf token (input hidden): " OL_TOKEN
echo ""

if [ -z "$OL_TOKEN" ]; then
    echo "ERROR: empty token"
    exit 1
fi
if [[ ! "$OL_TOKEN" =~ ^olp_[A-Za-z0-9]+$ ]]; then
    echo "WARNING: token does not start with 'olp_' — proceeding but verify it's correct."
fi

# ── Select a repository-local credential helper ──────────────────────────────────
case "$(uname -s)" in
    Darwin) HELPER=osxkeychain ;;
    Linux)  HELPER=cache       ;;
    MINGW*|MSYS*|CYGWIN*) HELPER=manager ;;
    *)
        unset OL_TOKEN
        echo "ERROR: no supported non-persistent credential helper for this platform."
        exit 1
        ;;
esac

printf 'protocol=https\nhost=git.overleaf.com\nusername=git\npassword=%s\n\n' "$OL_TOKEN" \
    | git -c credential.helper= -c credential.helper="$HELPER" credential approve

if [ "$MODE" = setup ]; then
    echo "Cloning…"
    if ! GIT_TERMINAL_PROMPT=0 git \
         -c credential.helper= -c credential.helper="$HELPER" clone \
         "https://git.overleaf.com/${PROJECT_ID}" "$CLONE_DIR"; then
        unset OL_TOKEN
        echo "ERROR: clone failed"
        exit 1
    fi
    cd "$CLONE_DIR"
    git remote set-url origin "https://git.overleaf.com/${PROJECT_ID}"
else
    cd "$CLONE_DIR"
    if ! GIT_TERMINAL_PROMPT=0 git -c credential.helper= -c credential.helper="$HELPER" ls-remote origin >/dev/null; then
        unset OL_TOKEN
        echo "ERROR: credential refresh validation failed"
        exit 1
    fi
fi

git config --local --replace-all credential.helper ""
git config --local --add credential.helper "$HELPER"
unset OL_TOKEN

# ── Install hard-block pre-commit hook ────────────────────────────────────────
HOOK_DIR=".git/hooks"
mkdir -p "$HOOK_DIR"
cat > "$HOOK_DIR/pre-commit" <<'HOOK'
#!/usr/bin/env bash
# Auto-installed by overleaf_setup.sh. Refuses to commit anything containing
# what looks like an Overleaf token pattern. Cannot be bypassed by any agent
# without --no-verify (which the ARIS protocol forbids without explicit user OK).
set -e
if git diff --cached | grep -qE 'olp_[A-Za-z0-9]{20,}'; then
    echo "ERROR: Overleaf token pattern (olp_…) detected in staged changes."
    echo "       Refusing to commit. Remove the token before committing."
    echo "       Also revoke it at https://www.overleaf.com/user/settings"
    exit 1
fi
HOOK
chmod +x "$HOOK_DIR/pre-commit"

# ── Verify token was actually stripped from remote ────────────────────────────
if git remote -v | grep -qE 'olp_'; then
    echo ""
    echo "FATAL: token still present in remote URL after strip. Aborting."
    cd .. && rm -rf "$CLONE_DIR"
    exit 1
fi

# ── Set local commit identity (best-effort) ───────────────────────────────────
if [ -z "$(git config user.email 2>/dev/null)" ]; then
    GLOBAL_EMAIL="$(git config --global user.email 2>/dev/null || true)"
    if [ -n "$GLOBAL_EMAIL" ]; then
        git config user.email "$GLOBAL_EMAIL"
    else
        echo "NOTE: no git user.email set. Run:"
        echo "    cd $CLONE_DIR && git config user.email <your-email>"
    fi
fi

# ── Final report ──────────────────────────────────────────────────────────────
cd ..
echo ""
if [ "$MODE" = refresh ]; then
    echo "✅ Credential refresh complete."
else
    echo "✅ Setup complete."
fi
echo ""
echo "  Clone:        ./$CLONE_DIR/"
echo "  Remote URL:   $(cd "$CLONE_DIR" && git remote get-url origin)   ← no token"
echo "  Credential:   configured through $HELPER"
echo "  Pre-commit:   installed (blocks olp_… patterns)"
echo ""
echo "Agents must set GIT_TERMINAL_PROMPT=0 for unattended pull/push."
echo "If authentication fails with 401, run this script with --refresh in your terminal."
