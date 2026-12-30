---
name: academic-presentation
description: "Unified academic presentation and conference talk production: talk narrative and pacing, editable PPTX with native OMML math formulas (PptxGenJS + Python scripts), Beamer LaTeX slides, speaker notes/scripts, and per-page visual polish. Use for 做PPT, 做幻灯片, conference talk, seminar/thesis slides, Beamer, or polishing academic slide decks."
---

# Academic Presentation

Plan, build, polish, or refine an academic presentation for: **$ARGUMENTS**

## Core Approach

- **Adapt narrative to the science, audience, and time budget**: Organize talks around what makes the work compelling—whether a **counterintuitive phenomenon**, **historical evolution**, **scientific problem/bottleneck**, **mathematical mechanism**, or **claim-first empirical result**. Do **not** force every talk into a rigid Claim-first mold or generate unnecessary intermediate state files.
- **Keep facts grounded in source material**: Slide claims, numbers, citations, and figures must match the paper or research notes; never invent results or silently weaken anonymity placeholders.
- **Preserve original decks during edits**: When polishing or revising an existing deck, keep a snapshot of the original (`<stem>_pre_polish.<ext>`) and write to a versioned copy unless in-place editing is explicitly requested.
- **Always visually inspect rendered slides**: Compiling a `.pptx` or `.pdf` does not guarantee readable layout—render slide previews and check typography, overlaps, formula rendering, and visual hierarchy.

## Capabilities & On-Demand References / Tools

| Presentation Need | Path & Tools |
|---|---|
| **Editable Academic PPTX + Native OMML Math** *(default for editable decks)* | Build via **PptxGenJS** (`package.json`, `pptxgenjs-reference.md`, `references/themes.md`) + `scripts/inject_omml.py` (LaTeX → native editable PowerPoint OMML equations), `scripts/render_latex.py`, `scripts/render_diagrams.py`, `scripts/check_overlaps.py`, `scripts/soffice.py`, `scripts/thumbnail.py`. See `formula-rendering.md` and `diagram-rendering.md`. |
| **Beamer LaTeX Slides & Talk Narrative / Scripts** | See `references/talk-and-beamer.md` for pacing (`poster-talk` 3–5 min / `spotlight` 5–8 min / `oral` 15–20 min / `invited` 30–45 min), Beamer templates (`pdflatex` / `xelatex` for CJK), and optional `SLIDE_OUTLINE.md`, `speaker_notes.md`, `TALK_SCRIPT.md`. |
| **Per-Page Visual & Layout Polish** | See `references/slides-polish.md` for rendered per-page review, typography scaling (with `1.6×` Beamer→PPTX scale as a heuristic reference, not a hard rule), overflow fixes, and preserving speaker notes intact during pure visual polish. |
| **Generic PPTX Mechanics / Direct OOXML Editing** | Reuse global `~/.codex/skills/pptx` rather than reimplementing generic `.pptx` editing. |
| **Reference Image → Object-Level Editable PPTX Replica** | Reuse global `~/.codex/skills/ppt-visual-replica` when recreating a visual slide/infographic reference into independently editable PowerPoint objects. |
| **Optional Pre-Conference Assurance Check** | Only when requested for high-stakes / anonymous talks: run `integrity-audit` (`claim` / `citation` mode) on slide content and check anonymity boundaries. |

## Environment Dependencies (Verify Live Before Use)

- **Node.js + PptxGenJS**: see this Skill's `package.json` for dependencies. This distribution has no lockfile. Check the existing environment first; install only with permission in a dedicated working copy.
- **Native OMML formula injection (`scripts/inject_omml.py`)**: requires `lxml` (use `uv run --with lxml` if not in system Python) and `pandoc` (if `pandoc` is missing on the host, report honestly or use `uv run --with pypandoc-binary` / fallback `render_latex.py` PNG math when authorized).
- **Slide-to-PDF / PNG visual verification**: `soffice` (LibreOffice headless) for PPTX→PDF and `pdftoppm` for PDF→PNG; if `soffice` is absent locally, report the boundary clearly rather than claiming rendered visual QA passed.
- **LaTeX Beamer**: `pdflatex` / `xelatex` + `latexmk`.

## Clean Handoffs

- **Single-page conference posters**: use `paper-poster-html`.
- **Scientific figures & data plots**: use `scientific-visualization`.
- **Code-driven animated research videos**: use `hyperframes` (render on an explicitly approved capable host).
- **Markdown/JSON report HTML previews**: use `render-html`.
