#!/usr/bin/env bash
set -euo pipefail

host="${MEDIA_REMOTE_HOST:-}"

usage() {
  cat >&2 <<'EOF'
Usage: provision_3070_media.sh [--host SSH_ALIAS]

Provision the user-space media stack used by the explicitly configured media compute route:
uv, Deno, yt-dlp, static ffmpeg/ffprobe, and a faster-whisper CUDA environment.
No sudo or global Python installation is used.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --host)
      host="${2:-}"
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

if [[ ! "$host" =~ ^[A-Za-z0-9._@-]+$ ]]; then
  echo "Unsafe SSH host value: $host" >&2
  exit 64
fi

ssh -o BatchMode=yes -o ConnectTimeout=8 "$host" 'bash -s' <<'REMOTE'
set -euo pipefail
umask 022

bin_dir="$HOME/.local/bin"
work_dir="$HOME/.local/share/media-workbench"
venv_dir="$work_dir/.venv"
tmp_dir="$(mktemp -d /tmp/provision-media.XXXXXX)"
trap 'rm -rf "$tmp_dir"' EXIT

mkdir -p "$bin_dir" "$work_dir"

printf 'host=%s user=%s home=%s\n' "$(hostname)" "$(whoami)" "$HOME"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader

if ! "$bin_dir/uv" --version >/dev/null 2>&1; then
  printf '[provision] installing uv in user directory\n'
  wget -q -O "$tmp_dir/uv.tar.gz" \
    https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-unknown-linux-gnu.tar.gz
  tar -xzf "$tmp_dir/uv.tar.gz" -C "$tmp_dir"
  uv_dir="$(find "$tmp_dir" -maxdepth 1 -type d -name 'uv-x86_64-unknown-linux-gnu' -print -quit)"
  test -n "$uv_dir"
  install -m 0755 "$uv_dir/uv" "$bin_dir/uv"
  install -m 0755 "$uv_dir/uvx" "$bin_dir/uvx"
else
  printf '[provision] uv already ready\n'
fi

if ! "$bin_dir/ffmpeg" -version >/dev/null 2>&1 || ! "$bin_dir/ffprobe" -version >/dev/null 2>&1; then
  printf '[provision] installing static ffmpeg and ffprobe in user directory\n'
  wget -q -O "$tmp_dir/ffmpeg.tar.xz" \
    https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz
  tar -xJf "$tmp_dir/ffmpeg.tar.xz" -C "$tmp_dir"
  ffmpeg_dir="$(find "$tmp_dir" -maxdepth 1 -type d -name 'ffmpeg-*-linux64-gpl' -print -quit)"
  test -n "$ffmpeg_dir"
  install -m 0755 "$ffmpeg_dir/bin/ffmpeg" "$bin_dir/ffmpeg"
  install -m 0755 "$ffmpeg_dir/bin/ffprobe" "$bin_dir/ffprobe"
else
  printf '[provision] ffmpeg and ffprobe already ready\n'
fi

if ! "$bin_dir/deno" --version >/dev/null 2>&1; then
  printf '[provision] installing Deno JavaScript runtime for yt-dlp\n'
  wget -q -O "$tmp_dir/deno.zip" \
    https://github.com/denoland/deno/releases/latest/download/deno-x86_64-unknown-linux-gnu.zip
  python3 -m zipfile -e "$tmp_dir/deno.zip" "$tmp_dir/deno-unpacked"
  install -m 0755 "$tmp_dir/deno-unpacked/deno" "$bin_dir/deno"
else
  printf '[provision] Deno already ready\n'
fi

printf '[provision] creating isolated faster-whisper environment\n'
"$bin_dir/uv" venv --python 3.11 --allow-existing "$venv_dir"
"$bin_dir/uv" pip install --python "$venv_dir/bin/python" --upgrade \
  faster-whisper nvidia-cublas-cu12 nvidia-cudnn-cu12 yt-dlp

printf '[provision] installing yt-dlp wrapper backed by isolated Python 3.11\n'
cat > "$bin_dir/yt-dlp" <<'YTDLP'
#!/usr/bin/env bash
export PATH="$HOME/.local/bin:$PATH"
exec "$HOME/.local/share/media-workbench/.venv/bin/python" -m yt_dlp \
  --js-runtimes "deno:$HOME/.local/bin/deno" "$@"
YTDLP
chmod 0755 "$bin_dir/yt-dlp"

nv_libs="$("$venv_dir/bin/python" -c 'import site; from pathlib import Path; print(":".join(str(p) for root in site.getsitepackages() for p in (Path(root)/"nvidia"/"cublas"/"lib", Path(root)/"nvidia"/"cudnn"/"lib") if p.is_dir()))')"
test -n "$nv_libs"
LD_LIBRARY_PATH="$nv_libs${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
  "$venv_dir/bin/python" -c 'import ctranslate2; import faster_whisper; print("ctranslate2", ctranslate2.__version__); print("cuda_devices", ctranslate2.get_cuda_device_count())'

uv_version="$("$bin_dir/uv" --version)"
yt_dlp_version="$("$bin_dir/yt-dlp" --version)"
deno_version="$("$bin_dir/deno" --version | head -n 1)"
ffmpeg_version="$("$bin_dir/ffmpeg" -version | head -n 1)"
ffprobe_version="$("$bin_dir/ffprobe" -version | head -n 1)"
python_version="$("$venv_dir/bin/python" --version 2>&1)"

{
  printf 'updated_at=%s\n' "$(date -Iseconds)"
  printf 'host=%s\n' "$(hostname)"
  printf 'gpu='
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
  printf 'uv=%s\n' "$uv_version"
  printf 'yt_dlp=%s\n' "$yt_dlp_version"
  printf 'deno=%s\n' "$deno_version"
  printf 'ffmpeg=%s\n' "$ffmpeg_version"
  printf 'ffprobe=%s\n' "$ffprobe_version"
  printf 'python=%s\n' "$python_version"
  printf 'binary_sha256_begin\n'
  sha256sum "$bin_dir/uv" "$bin_dir/uvx" "$bin_dir/deno" "$bin_dir/yt-dlp" "$bin_dir/ffmpeg" "$bin_dir/ffprobe"
  printf 'binary_sha256_end\n'
  printf 'packages_begin\n'
  "$bin_dir/uv" pip freeze --python "$venv_dir/bin/python"
  printf 'packages_end\n'
} > "$work_dir/toolchain-manifest.txt"

printf '[provision] manifest=%s\n' "$work_dir/toolchain-manifest.txt"
REMOTE
