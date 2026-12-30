#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 3 || "$1" != /* || "$2" != --client ]]; then
  echo 'Usage: materialize_researchworld_skill_bridge.sh /absolute/target --client {codex,agents,claude,neutral,tools} [--skill NAME ...] [--fix] [--json]' >&2
  echo 'Preview by default; --fix creates only absent links. It never rewrites existing links, indexes or local Skills.' >&2
  exit 2
fi

target="$1"
shift
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 -B "$script_dir/researchworld_skill_bridge_doctor.py" --target "$target" "$@"
