---
name: scientific-visualization
description: "Unified scientific visualization and figure production: publication-quality quantitative data plots (Python figure library, templates, and recipes), deterministic editable SVG/Mermaid architecture and workflow diagrams, and generative scientific/conceptual diagram design with visual QA. Use for 探索现象、对照轨迹、可交互的科学比较、数据分析图, quantitative/ablation plots, 架构图, 流程图, 概念插图, 绘图美化, 重绘, and existing-figure edits."
---

# Scientific Visualization

<!-- Adapted from CCFA-Skills ccf-visual-composer (MIT License, Copyright (c) 2026 Chaoyue Li) with medium-matched deterministic SVG/Mermaid support and decoupled image-generation backend. -->

Design, render, edit, and verify scientific figures for: **$ARGUMENTS**

## Exploring a question vs. communicating a result

For exploration, let the researcher inspect the contrast behind a claim. Reuse the existing plot or viewer. For example, place the aggregate beside the same observations split by difficulty, with counts and consistent scales. If interaction is useful and supported, let the reader change one assumption, keep the baseline visible and provide reset. Verify both views against source rows, including an empty slice. Label reweighting and simulations; never present them as new measurements. A small paired table can be enough.

For a requested publication figure or a fixed-format edit, preserve the requested medium. Do not add a dashboard, commentary or extra artifacts by default.

## Medium Selection (Match Output Format to Scientific Need)

Choose the right production path based on the scientific content and editability requirement—do **not** force raster-only workflows when deterministic vector or editable formats fit better:

| Task | Route & Backing Tools |
|---|---|
| **Quantitative data plots, ablations, distributions, statistical panels** | **Python figure library** (`resources/python/ccfa_figure_library.py`, `ccfa_plot_recipes.py`, `ccfa_analysis_panels.py`, `ccfa_analysis_templates.py`, `ccfa_figure_layouts.py`) + built-in design catalog (`resources/figure-library/`). Export publication-ready vector (`pdf`/`svg`) and/or high-DPI `png`; emit `figures/latex_includes.tex` when requested for LaTeX papers. |
| **Deterministic editable architecture, pipeline, or workflow diagrams** | **FigureSpec JSON → editable SVG** via `scripts/figure_renderer.py` (see `references/figure-spec-svg.md`), or global `~/.codex/skills/mermaid-diagram` for lightweight flowcharts / state machines / sequence diagrams. |
| **Generative method, mechanism, or conceptual illustrations** | Follow the CCFA design workflow below (`Understand → Prompt P → Draft → Quality-Driven Refine`; see `references/architecture-diagram-generation.md`). **Image-generation backend is decoupled**: use the active authorized image-generation interface configured on the host (e.g., GPT Image 2.5 when provided). If no image-generation backend is available, deliver the complete structured prompt `P` and explicitly report the missing backend—**never** fabricate generated image outputs or fall back to retired legacy bridges. |
| **Combine conceptual illustration with quantitative results** | Keep numerical marks, axes, units, and labels code-rendered and unaltered; verify numerical fidelity after any compositing. |
| **Modify or polish an existing figure** | Edit the existing code/SVG/source locally for deterministic figures, or run a scoped regional edit on the existing image for raster figures. |

## Understand the Figure Before Drawing

Read the relevant method, caption, raw data, and target slot first. Establish what the reader should learn, the necessary objects and actual relationships, input types, units, and statistical meanings. Distinguish an explanatory causal relation from an implemented computation; latent/unknown quantities are not observed inputs.

## Data-Template Fidelity (Python Plotting Library)

- When a named template, gallery entry, or supplied JSON/Python spec is selected, open and reuse that exact specification/implementation—replace only the supplied scientific data and requested fields while preserving layout, palette identities, subplot/axis structure, and statistical definitions. Never leave demonstration values mixed into a real-data figure.
- For a new design without a selected template, classify input data and chart type with `python3 resources/python/ccfa_figure_library.py route` and inspect the chosen candidates and `element_plan`.
- Verify sample pairing by identity/matching contract (equal lengths alone do not establish pairing) and verify interval definitions (std vs SEM vs CI) before rendering.

## Generative Conceptual Diagram Workflow (Quality-Driven, Decoupled Backend)

1. **Prepare structured prompt `P`**: Expand established scientific understanding into content, reference roles, typography/color hierarchy, compact groups, and clear paths. Preserve supported inputs, operations, labels/equations, and topology without inventing modules.
2. **Generate draft `G0`**: Invoke the host's configured image-generation interface with `P` and authorized reference images/materials. If no image backend is configured on the host, stop cleanly here, return `P`, and state that the image-generation backend is unavailable.
3. **Quality-driven refinement**: Inspect `G0` at publication size for scientific accuracy, topology, labels, clipping, and readability.
   - If `G0` already meets visual and scientific standards, deliver it directly—do **not** run redundant edits merely to satisfy a fixed pass count.
   - If defects remain, run targeted refinement passes preserving accepted layout and content until visual and scientific quality are genuinely satisfactory (rather than capping arbitrarily or nudging blindly).

## Visual Requirements & Acceptance QA

- Preserve modules, connections, labels, equations, values, units, uncertainty, and statistical definitions.
- Fit the actual paper slot with compact meaningful groups, aligned peers, clear short lines, readable fonts (CJK fallback supported), and coherent semantic colorblind-safe palettes (`references/palette-and-accessibility.md`).
- Always inspect the actual rendered output at target size (`references/render-qa.md`): check clipping, missing glyphs, overlaps, alignment, legend clarity, and data-to-source fidelity.

## Selective References

Load only what matches the current figure task:

| Need | Reference |
|---|---|
| Data chart routing, templates, and Python recipes | `references/figure-design-library.md`, `references/python-plot-recipes.md`, `references/figure-examples.md`, `references/plot-inspiration-map.md` |
| Deterministic JSON → editable SVG diagrams | `references/figure-spec-svg.md` + `scripts/figure_renderer.py` |
| Generative diagram prompts & visual style | `references/architecture-diagram-generation.md`, `references/adaptive-architecture-style.md` |
| Color palettes, accessibility, layout & LaTeX placement | `references/palette-and-accessibility.md`, `references/figure-table-layout.md` |
| Scientific encoding consistency & final render inspection | `references/visual-contract.md`, `references/render-qa.md` |

Deliver the requested figure and reproducible source first, with concise provenance and actual verification checks. Keep process instructions out of the image.


## Portable distribution note

This edition includes CCFA chart metadata and an original synthetic grouping PNG for `mechanism_overview` demos only. It does not include the paper corpus, external source registry or original reference images. Supply an authorized PNG for real method illustrations. Use authorized upstream originals when required; if unavailable, report the gap.
