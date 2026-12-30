#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat >&2 <<'EOF'
Usage:
  remote_faster_whisper_asr.sh (--audio /local/path | --remote-audio /remote/path) --out-dir /abs/path/out [options]

Options:
  --host HOST          SSH host alias (default: MEDIA_REMOTE_HOST or explicit --host)
  --audio PATH         Local audio/video file to transcribe
  --remote-audio PATH  Existing absolute media path on the selected remote host
  --out-dir PATH       Local output directory for pulled transcript artifacts
  --remote-dir PATH    Remote working directory (default: /tmp/media-note-asr-<timestamp>)
  --model NAME         faster-whisper model name (default: small)
  --device NAME        Inference device: cuda or cpu (default: cuda)
  --compute-type NAME  CTranslate2 compute type (default: float16)
  --threads N          CPU threads on remote host (default: 16)
  --language CODE      Language hint, e.g. zh, en (default: zh)
  --cleanup            Remove the default /tmp remote workspace after pulling results

The default route is strict: explicitly selected host, CUDA inference, and no silent CPU or
alternate-host fallback. Use another host or CPU only through explicit options.

Outputs:
  transcript.<model>.txt
  transcript.<model>.segments.json
  transcript.<model>.meta.json
EOF
}

log() {
  printf '[remote-faster-whisper-asr] %s\n' "$*" >&2
}

host="${MEDIA_REMOTE_HOST:-}"
audio_path=""
remote_audio_path=""
out_dir=""
remote_dir=""
model="small"
device="cuda"
compute_type="float16"
threads="16"
language="zh"
cleanup="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --host)
      host="${2:-}"
      shift 2
      ;;
    --audio)
      audio_path="${2:-}"
      shift 2
      ;;
    --remote-audio)
      remote_audio_path="${2:-}"
      shift 2
      ;;
    --out-dir)
      out_dir="${2:-}"
      shift 2
      ;;
    --remote-dir)
      remote_dir="${2:-}"
      shift 2
      ;;
    --model)
      model="${2:-}"
      shift 2
      ;;
    --device)
      device="${2:-}"
      shift 2
      ;;
    --compute-type)
      compute_type="${2:-}"
      shift 2
      ;;
    --threads)
      threads="${2:-}"
      shift 2
      ;;
    --language)
      language="${2:-}"
      shift 2
      ;;
    --cleanup)
      cleanup="true"
      shift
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

if [[ -z "$out_dir" || ( -z "$audio_path" && -z "$remote_audio_path" ) || ( -n "$audio_path" && -n "$remote_audio_path" ) ]]; then
  usage
  exit 64
fi

if [[ -n "$audio_path" && ! -f "$audio_path" ]]; then
  echo "Audio file not found: $audio_path" >&2
  exit 66
fi

if [[ -n "$remote_audio_path" && ( ! "$remote_audio_path" =~ ^/[A-Za-z0-9._/-]+$ || "$remote_audio_path" == *".."* ) ]]; then
  echo "Unsafe remote audio path: $remote_audio_path" >&2
  exit 64
fi

if [[ ! "$host" =~ ^[A-Za-z0-9._@-]+$ ]]; then
  echo "Unsafe SSH host value: $host" >&2
  exit 64
fi

if [[ ! "$model" =~ ^[A-Za-z0-9._-]+$ ]]; then
  echo "Unsafe model name: $model" >&2
  exit 64
fi

if [[ ! "$language" =~ ^[A-Za-z0-9._-]+$ ]]; then
  echo "Unsafe language value: $language" >&2
  exit 64
fi

if [[ "$device" != "cuda" && "$device" != "cpu" ]]; then
  echo "Unsupported device: $device" >&2
  exit 64
fi

if [[ ! "$compute_type" =~ ^(float16|float32|int8|int8_float16|int8_float32)$ ]]; then
  echo "Unsupported compute type: $compute_type" >&2
  exit 64
fi

if [[ ! "$threads" =~ ^[1-9][0-9]*$ ]]; then
  echo "Threads must be a positive integer: $threads" >&2
  exit 64
fi

if [[ -n "$audio_path" ]]; then
  audio_path="$(cd "$(dirname "$audio_path")" && pwd)/$(basename "$audio_path")"
fi
mkdir -p "$out_dir"
out_dir="$(cd "$out_dir" && pwd)"

default_remote_dir="false"
if [[ -z "$remote_dir" ]]; then
  remote_dir="/tmp/media-note-asr-$(date +%Y%m%d-%H%M%S)-$$"
  default_remote_dir="true"
fi

if [[ ! "$remote_dir" =~ ^/[A-Za-z0-9._/-]+$ || "$remote_dir" == *".."* ]]; then
  echo "Unsafe remote directory: $remote_dir" >&2
  exit 64
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
runner_path="$script_dir/remote_faster_whisper_runner.py"
if [[ ! -f "$runner_path" ]]; then
  echo "Remote runner not found: $runner_path" >&2
  exit 66
fi

remote_audio_name="input-media"
remote_runner_name="remote_faster_whisper_runner.py"
txt_name="transcript.${model}.txt"
json_name="transcript.${model}.segments.json"
meta_name="transcript.${model}.meta.json"

ssh_opts=(-o BatchMode=yes -o ConnectTimeout=8)
ssh_cmd=(ssh "${ssh_opts[@]}" "$host")
scp_cmd=(scp "${ssh_opts[@]}")

log "Checking strict remote surface: $host"
"${ssh_cmd[@]}" 'printf "host=%s user=%s pwd=%s\n" "$(hostname)" "$(whoami)" "$(pwd)"; test -x "$HOME/.local/share/media-workbench/.venv/bin/python"; command -v nvidia-smi >/dev/null; nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader'

log "Creating remote workspace: $remote_dir"
"${ssh_cmd[@]}" "mkdir -p '$remote_dir'"

if [[ -n "$remote_audio_path" ]]; then
  log "Using existing remote media: $remote_audio_path"
  "${ssh_cmd[@]}" "test -f '$remote_audio_path' && cp -- '$remote_audio_path' '$remote_dir/$remote_audio_name'"
fi

if command -v rsync >/dev/null 2>&1 && "${ssh_cmd[@]}" 'command -v rsync >/dev/null 2>&1'; then
  if [[ -n "$audio_path" ]]; then
    log "Uploading local media with rsync"
    rsync -a --partial -e "ssh -o BatchMode=yes -o ConnectTimeout=8" "$audio_path" "$host:$remote_dir/$remote_audio_name"
  fi
  log "Uploading runner with rsync"
  rsync -a -e "ssh -o BatchMode=yes -o ConnectTimeout=8" "$runner_path" "$host:$remote_dir/$remote_runner_name"
else
  if [[ -n "$audio_path" ]]; then
    log "rsync unavailable; uploading local media with scp"
    "${scp_cmd[@]}" "$audio_path" "$host:$remote_dir/$remote_audio_name"
  fi
  log "Uploading runner with scp"
  "${scp_cmd[@]}" "$runner_path" "$host:$remote_dir/$remote_runner_name"
fi

log "Running faster-whisper on $host with device=$device compute_type=$compute_type model=$model"
"${ssh_cmd[@]}" "
set -euo pipefail
remote_python=\"\$HOME/.local/share/media-workbench/.venv/bin/python\"
nv_libs=\"\$(\"\$remote_python\" -c 'import site; from pathlib import Path; print(\":\".join(str(p) for root in site.getsitepackages() for p in (Path(root)/\"nvidia\"/\"cublas\"/\"lib\", Path(root)/\"nvidia\"/\"cudnn\"/\"lib\") if p.is_dir()))')\"
export LD_LIBRARY_PATH=\"\$nv_libs\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}\"
cd '$remote_dir'
\"\$remote_python\" '$remote_dir/$remote_runner_name' \\
  --audio '$remote_dir/$remote_audio_name' \\
  --text-output '$remote_dir/$txt_name' \\
  --json-output '$remote_dir/$json_name' \\
  --meta-output '$remote_dir/$meta_name' \\
  --model '$model' \\
  --device '$device' \\
  --compute-type '$compute_type' \\
  --threads '$threads' \\
  --language '$language'
"

log "Pulling transcript artifacts"
"${scp_cmd[@]}" "$host:$remote_dir/$txt_name" "$out_dir/$txt_name"
"${scp_cmd[@]}" "$host:$remote_dir/$json_name" "$out_dir/$json_name"
"${scp_cmd[@]}" "$host:$remote_dir/$meta_name" "$out_dir/$meta_name"

if [[ "$cleanup" == "true" ]]; then
  if [[ "$default_remote_dir" != "true" || "$remote_dir" != /tmp/media-note-asr-* ]]; then
    echo "Refusing cleanup outside an automatically created /tmp/media-note-asr-* directory: $remote_dir" >&2
    exit 64
  fi
  log "Cleaning remote workspace"
  "${ssh_cmd[@]}" "rm -rf '$remote_dir'"
fi

printf '%s\n' "$out_dir/$txt_name"
printf '%s\n' "$out_dir/$json_name"
printf '%s\n' "$out_dir/$meta_name"
