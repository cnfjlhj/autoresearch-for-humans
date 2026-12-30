#!/usr/bin/env bash
# Refresh privacy-preserving Pi/HAPI evidence for ResearchWorld meta-optimization.
# Raw session JSONL is read-only; all generated files stay under ignored .aris/meta/.

set -euo pipefail

SCRIPT_FILE=$(readlink -f "${BASH_SOURCE[0]}")
SCRIPT_DIR=$(cd "$(dirname "$SCRIPT_FILE")" && pwd)
RW_ROOT=$(cd "$SCRIPT_DIR/../../../.." && pwd)
SHARED_SKILLS="$RW_ROOT/projects/_shared/skills"
META_DIR="${ARIS_META_DIR:-$RW_ROOT/.aris/meta}"
RULES_FILE="${ARIS_PI_TRIGGER_RULES:-$SCRIPT_DIR/pi_trigger_rules.json}"

# A caller must supply one exact, previously authorized session root.
# This script does not discover historical roots or global skills on its own.
if [[ -z "${ARIS_APPROVED_SESSION_ROOT:-}" || ! -d "$ARIS_APPROVED_SESSION_ROOT" ]]; then
    echo "Set ARIS_APPROVED_SESSION_ROOT to the exact user-approved session directory." >&2
    exit 2
fi
SESSION_ARGS=(--session-root "$ARIS_APPROVED_SESSION_ROOT")
SKILL_ARGS=(--skills-root "$SHARED_SKILLS")

mkdir -p "$META_DIR"
chmod 700 "$META_DIR"

python3 "$SCRIPT_DIR/pi_session_ingest.py" \
    "${SESSION_ARGS[@]}" \
    --workspace-root "$RW_ROOT" \
    "${SKILL_ARGS[@]}" \
    --shared-skills-root "$SHARED_SKILLS" \
    --output-dir "$META_DIR"

python3 "$SCRIPT_DIR/pi_trigger_eval.py" \
    "${SESSION_ARGS[@]}" \
    --workspace-root "$RW_ROOT" \
    "${SKILL_ARGS[@]}" \
    --rules "$RULES_FILE" \
    --out "$META_DIR/pi_trigger_report.json"

ARIS_META_DIR="$META_DIR" bash "$SCRIPT_DIR/check_ready.sh"
