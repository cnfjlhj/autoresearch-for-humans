#!/usr/bin/env bash
# ARIS Meta-Optimize: readiness check for Claude-hook and Pi-derived events.
# This script is read-only. Pi/HAPI calls it manually after refreshing
# `.aris/meta/pi_events.jsonl`; Claude Code may still call it from SessionEnd.

set -euo pipefail

ARIS_META_DIR="${ARIS_META_DIR:-${CLAUDE_PROJECT_DIR:-.}/.aris/meta}"
LAST_RUN_FILE="$ARIS_META_DIR/.last_optimize"
LAST_MODEL_FILE="$ARIS_META_DIR/.last_optimize_model"

EVENT_FILES=()
for candidate in "$ARIS_META_DIR/events.jsonl" "$ARIS_META_DIR/pi_events.jsonl"; do
    [ -f "$candidate" ] && EVENT_FILES+=("$candidate")
done
[ "${#EVENT_FILES[@]}" -gt 0 ] || exit 0

LAST_TS=""
LAST_MODEL=""
[ -f "$LAST_RUN_FILE" ] && LAST_TS=$(cat "$LAST_RUN_FILE")
[ -f "$LAST_MODEL_FILE" ] && LAST_MODEL=$(cat "$LAST_MODEL_FILE")

python3 - "$LAST_TS" "$LAST_MODEL" "${EVENT_FILES[@]}" <<'PY'
import json
import sys

last_ts = sys.argv[1]
last_model = sys.argv[2]
paths = sys.argv[3:]
total = 0
since_last = 0
latest_model = ""
latest_model_ts = ""

for path in paths:
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError:
        continue
    with fh:
        for raw in fh:
            try:
                event = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = str(event.get("ts", ""))
            if event.get("event") == "skill_invoke":
                total += 1
                if not last_ts or ts > last_ts:
                    since_last += 1
            if event.get("event") == "session_start" and event.get("model") and ts >= latest_model_ts:
                latest_model_ts = ts
                latest_model = str(event["model"])

if since_last >= 5:
    print(f"📊 ARIS has logged {since_last} skill runs since the last optimization "
          f"({total} total in current event files). Run /meta-optimize to check for improvements.")
if last_model and latest_model and last_model != latest_model:
    print(f"🔁 Model changed since the last optimization ({last_model} → {latest_model}). "
          "Re-evaluate model-compensation scaffolding; the model change alone does not justify deletion.")
PY
