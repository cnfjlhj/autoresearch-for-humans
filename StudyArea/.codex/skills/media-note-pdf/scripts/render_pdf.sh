#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: render_pdf.sh /abs/path/to/file.tex" >&2
  exit 64
fi

tex_file="$1"

if [[ ! -f "$tex_file" ]]; then
  echo "TeX file not found: $tex_file" >&2
  exit 66
fi

if ! command -v xelatex >/dev/null 2>&1; then
  echo "xelatex is not installed or not on PATH" >&2
  exit 69
fi

workdir="$(cd "$(dirname "$tex_file")" && pwd)"
basename_tex="$(basename "$tex_file")"
basename_root="${basename_tex%.tex}"

cd "$workdir"
mkdir -p _build
for pass in 1 2; do
  xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error \
    -output-directory=_build "./$basename_tex"
done
test -s "_build/$basename_root.pdf"
cp -- "_build/$basename_root.pdf" "./$basename_root.pdf"
printf '%s\n' "$workdir/$basename_root.pdf"
