# NOTICE — third-party provenance

`paper-poster-html` vendors part of **posterly** and adds ARIS-specific components on top.
This file records the vendor boundary so upstream sync stays clean and attribution is preserved.

## Vendored from posterly (MIT)

- **Source chain**: [Posterly before the license change](https://github.com/Chenruishuo/posterly/tree/ed6d445b8a938b73cf48a9725d7b29dfacd29930) → [ARIS import, 2026-06-07](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/commit/855c417c220486b263a2f5d8266db1dfccd24c18) → ResearchWorld. The Posterly revision is a historical comparison point, not a claim that every file was imported verbatim from that commit.
- **License at import**: MIT, © 2026 Ruishuo Chen. See [the included license](LICENSES/posterly-MIT.txt). Posterly [changed to AGPL-3.0 on 2026-06-08](https://github.com/Chenruishuo/posterly/commit/d65ed4bc64603f224c404eb7ad853a54512f24ad).
- **Local changes**: this is a bundled copy, not a runtime dependency. For example, `scripts/_posterly/render.py` has a local Chromium selection fallback. The table identifies origins, not byte-for-byte equality.

Vendored components:

| Path | Origin in posterly |
|------|--------------------|
| `scripts/poster_check.py` | `tools/poster_check.py` (measure / preflight / polish / verify-final) |
| `scripts/render_preview.py` | `tools/render_preview.py` (Playwright print render) |
| `scripts/_posterly/` | `tools/_posterly/` internal modules (measure, render, polish, preflight, canvas, verify_final, textutil) |

Vendored and **adapted** (templates):

| Path | Origin | ARIS modifications |
|------|--------|--------------------|
| `templates/landscape_4col.html` | `templates/landscape_4col_neutral.html` | flat de-gradient, `--fs-*` token scale, zero-inline-style utility classes, `data-source`/`data-color-exempt` contracts |
| `templates/landscape_hero.html` | `templates/landscape_hero_neutral.html` | (same modifications) |
| `templates/portrait_2col.html` | `templates/portrait_2col_neutral.html` | (same modifications) |

The component **class names** are inherited verbatim from posterly; the catalog in
`templates/COMPONENTS.md` therefore describes both the originals and the ARIS forks.

## ARIS-side additions (not from posterly)

These are original ARIS work, layered on top of the vendored base:

- `scripts/style_check.py` — style hard-gate, 12 rules (DESIGN_FINAL §3 / §12.5 nit 1).
- `scripts/asset_check.py` — real-figure provenance gate (DESIGN_FINAL §4).
- `scripts/run_gates.py` — runs all gates in canonical order, writes `GATE_REPORT.json`
  (DESIGN_FINAL §7).
- `scripts/extract_pdf_figures.py` — PDF → contact sheet → candidate crops (DESIGN_FINAL §4).
- `scripts/preprocess_figures.py` — autocrop / format-convert / resolution check.
- `templates/tokens/*.json` — generic + venue color packs (generic, iclr, icml, neurips, cvpr,
  acl).
- `templates/COMPONENTS.md`, `templates/README.md`, this `NOTICE.md`.
- The template modifications listed above (de-gradient, token scale, zero-inline-style
  utilities, contract attributes).

## Upstream-sync rule

Do not replace the bundled files from current upstream under the historical MIT notice. Check the license of the exact revision and review local changes first. Keep the ARIS additions and local adaptations distinct from the upstream files.
