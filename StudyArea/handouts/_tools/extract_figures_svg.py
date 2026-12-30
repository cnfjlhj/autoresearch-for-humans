#!/usr/bin/env python3
"""Extract TikZ figures from a lecture handout as standalone SVGs (dvisvgm).

Generic version parameterized by a JSON config:
  extract_figures_svg.py <config.json>
Config keys: ws, assets (blog assets dir), sections_dir (optional, default ws/sections)
"""

import json
import re
import subprocess
import sys
from pathlib import Path

CFG = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
WS = Path(CFG["ws"])
ASSETS = Path(CFG["assets"])
SECTIONS = Path(CFG.get("sections_dir", WS / "sections"))

PREAMBLE = r"""\documentclass[border=2pt]{standalone}
\usepackage[fontset=fandol]{ctex}
\usepackage{amsmath, amssymb}
\usepackage{graphicx}
\usepackage{ifthen}
\usepackage{tikz}
\usetikzlibrary{positioning, arrows.meta, calc, shapes.geometric, fit, backgrounds, decorations.pathreplacing}
\newcommand{\ts}[1]{{\scriptsize\texttt{#1}}}
\begin{document}
"""

# \textwidth is undefined in standalone; replace the resizebox scale target with 0.98\linewidth
# (graphicx is loaded; standalone sets \linewidth to the natural box width, so keep the
#  original tikzpicture size by dropping the resizebox wrapper semantics is unsafe —
#  instead compile with the wrapper replaced by \scalebox{0.98}.)
def adapt_tikz(tik: str) -> str:
    return tik.replace(r"\resizebox{\textwidth}{!}{%", r"\scalebox{0.98}{%")

def main() -> None:
    tex = (WS / "lecture_notes.tex").read_text(encoding="utf-8")
    # handout preambles may define custom colors used inside tikzpictures
    # (e.g. noteborder/quotecolor); carry them into the standalone preamble.
    color_lines = [l.strip() for l in tex.splitlines()
                   if l.strip().startswith((r"\definecolor", r"\colorlet"))]
    preamble = PREAMBLE if not color_lines else PREAMBLE.replace(
        "\n\\begin{document}\n", "\n" + "\n".join(color_lines) + "\n\n\\begin{document}\n")
    figs = []
    sources = sorted(SECTIONS.glob("*.tex")) if SECTIONS.is_dir() else [WS / "lecture_notes.tex"]
    for name in sources:
        src = tex if name == WS / "lecture_notes.tex" else name.read_text(encoding="utf-8")
        for m in re.finditer(
                r"\\begin\{(?:figure|wrapfigure)\}(?:\[[^\]]*\])?(?:\{[^}]*\}\{[^}]*\})?([\s\S]*?)\\end\{(?:figure|wrapfigure)\}", src):
            body = m.group(1)
            tik = re.search(r"\\begin\{tikzpicture\}([\s\S]*?)\\end\{tikzpicture\}", body)
            if not tik:
                continue
            lm = re.search(r"\\label\{([^}]+)\}", body)
            label = lm.group(1) if lm else f"fig:auto{len(figs) + 1}"
            figs.append((label, adapt_tikz(tik.group(0).strip())))
    print(f"found {len(figs)} tikz figures")
    ASSETS.mkdir(parents=True, exist_ok=True)
    work = WS / "_build" / "figs"
    work.mkdir(parents=True, exist_ok=True)
    for idx, (label, tik) in enumerate(figs, 1):
        stem = work / f"fig{idx:02d}"
        (stem.with_suffix(".tex")).write_text(preamble + tik + "\n\\end{document}\n", encoding="utf-8")
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error",
                            f"-output-directory={work}", str(stem.with_suffix('.tex'))],
                           capture_output=True, text=True, cwd=work)
        pdf = stem.with_suffix(".pdf")
        if r.returncode != 0 or not pdf.exists():
            print(f"  fig{idx} ({label}): LATEX FAIL")
            print("   ", "\n".join(l for l in r.stdout.splitlines() if l.startswith("!"))[:400])
            continue
        svg = ASSETS / f"figure-{idx:02d}.svg"
        r2 = subprocess.run(["dvisvgm", "--pdf", "--no-fonts", "--exact", "--bbox=papersize",
                             "-o", str(svg), str(pdf)], capture_output=True, text=True)
        if r2.returncode != 0 or not svg.exists():
            print(f"  fig{idx} ({label}): DVISVGM FAIL: {r2.stderr[:300]}")
            continue
        print(f"  figure-{idx:02d} ({label}): {svg.stat().st_size} bytes")


if __name__ == "__main__":
    main()
