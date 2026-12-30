#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage:
  send_cc_connect_artifact.sh --file /abs/path/to/artifact [options]

Options:
  --file PATH          Artifact to send
  --message TEXT       Companion message sent with the attachment
  --project NAME       Explicit cc-connect project key, e.g. codex_new
  --cc-bin PATH        Explicit cc-connect binary path
  --cc-repo PATH       Claude-Code-Remote repo root for direct Telegram fallback
  --retries N          Number of cc-connect attempts before fallback (default: 3)

Behavior:
  1. Resolve a verified project from --project, CC_PROJECT, or CC_CONNECT_SESSION
  2. Try cc-connect send --file with that explicit project
  3. Retry a few times
  4. Fall back to direct Telegram document send if the repo sender exists
EOF
}

log() {
  printf '[send-cc-connect-artifact] %s\n' "$*" >&2
}

file_path=""
message=""
project=""
cc_bin=""
cc_repo=""
retries=3

while [[ $# -gt 0 ]]; do
  case "$1" in
    --file)
      file_path="${2:-}"
      shift 2
      ;;
    --message)
      message="${2:-}"
      shift 2
      ;;
    --project)
      project="${2:-}"
      shift 2
      ;;
    --cc-bin)
      cc_bin="${2:-}"
      shift 2
      ;;
    --cc-repo)
      cc_repo="${2:-}"
      shift 2
      ;;
    --retries)
      retries="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 64
      ;;
  esac
done

if [[ -z "$file_path" ]]; then
  usage
  exit 64
fi

if [[ ! -f "$file_path" ]]; then
  echo "Artifact not found: $file_path" >&2
  exit 66
fi

file_path="$(cd "$(dirname "$file_path")" && pwd)/$(basename "$file_path")"

if [[ -z "$cc_bin" ]]; then
  if command -v cc-connect >/dev/null 2>&1; then
    cc_bin="$(command -v cc-connect)"
  elif [[ -n "${CC_CONNECT_ROOT:-}" && -x "$CC_CONNECT_ROOT/bin/cc-connect" ]]; then
    cc_bin="$CC_CONNECT_ROOT/bin/cc-connect"
  fi
fi

if [[ -z "$cc_repo" ]]; then
  if [[ -n "$cc_bin" ]] && [[ "$cc_bin" == */bin/cc-connect ]]; then
    cc_repo="$(cd "$(dirname "$cc_bin")/.." && pwd)"
  elif [[ -n "${CC_CONNECT_ROOT:-}" && -d "$CC_CONNECT_ROOT" ]]; then
    cc_repo="$CC_CONNECT_ROOT"
  fi
fi

project_is_resolvable() {
  local candidate="$1"
  local resolver="$cc_repo/src/utils/session-telegram-target.js"

  [[ -n "$candidate" ]] || return 1
  if [[ ! -f "$resolver" ]]; then
    return 0
  fi

  node - "$resolver" "$candidate" <<'NODE'
const resolverPath = process.argv[2];
const candidate = process.argv[3];
const { hasResolvableCcConnectSessionName } = require(resolverPath);
if (!hasResolvableCcConnectSessionName(candidate, process.env.HOME)) {
  process.exit(1);
}
NODE
}

infer_project() {
  local candidate
  local resolver="$cc_repo/src/utils/session-telegram-target.js"

  for candidate in "$project" "${CC_PROJECT:-}" "${CC_CONNECT_PROJECT:-}" "${CC_CONNECT_SESSION:-}"; do
    if project_is_resolvable "$candidate"; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done

  if [[ -f "$resolver" ]]; then
    node - "$resolver" <<'NODE'
const resolverPath = process.argv[2];
const { detectSessionName } = require(resolverPath);
try {
  process.stdout.write(`${detectSessionName({ homeDir: process.env.HOME })}\n`);
} catch (error) {
  console.error(error.message);
  process.exit(1);
}
NODE
    return $?
  fi

  return 1
}

if [[ -z "$project" && -n "$cc_bin" ]]; then
  project="$(infer_project || true)"
fi

if [[ -z "$project" ]]; then
  echo "Unable to resolve a unique cc-connect project. Pass --project explicitly." >&2
  exit 64
fi

cc_attempt() {
  local -a cmd
  cmd=("$cc_bin" send)
  if [[ -n "$project" ]]; then
    cmd+=(-p "$project")
  fi
  if [[ -n "$message" ]]; then
    cmd+=(--message "$message")
  fi
  cmd+=(--file "$file_path")
  "${cmd[@]}"
}

if [[ -n "$cc_bin" ]]; then
  log "Primary delivery via cc-connect"
  if [[ -n "$project" ]]; then
    log "Using project: $project"
  else
    log "Project inference unavailable; relying on active session"
  fi

  for attempt in $(seq 1 "$retries"); do
    if cc_attempt; then
      log "cc-connect delivery succeeded on attempt $attempt"
      exit 0
    fi
    if [[ "$attempt" -lt "$retries" ]]; then
      sleep $((attempt * 2))
      log "Retrying cc-connect delivery ($((attempt + 1))/$retries)"
    fi
  done
  log "cc-connect delivery failed after $retries attempts"
else
  log "cc-connect binary not found; skipping primary lane"
fi

if [[ -n "$cc_repo" ]] && [[ -f "$cc_repo/src/channels/telegram/send-pdf.js" ]]; then
  log "Falling back to direct Telegram document send"
  if node "$cc_repo/src/channels/telegram/send-pdf.js" "$file_path" "$message"; then
    log "Direct Telegram fallback succeeded"
    exit 0
  fi
fi

echo "Artifact delivery failed for: $file_path" >&2
exit 1
