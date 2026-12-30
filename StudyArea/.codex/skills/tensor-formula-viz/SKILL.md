---
name: tensor-formula-viz
description: 为矩阵或张量运算绘制可编辑的教学图，核对轴、掩码、索引与分片。只问形状或需要原图时直接回答或查看原图。
---

# 看懂一根轴去了哪里

Start with the learner's question. For example, if `X[m,k] @ W[k,n]` produces `Y[m,n]`, pin down one output cell. Highlight the row and column that meet there. Explain why `k` is summed out before discussing the full grid. If a drawing would reveal the answer to a practice problem, show only the givens and leave the unknown axis unlabeled until the learner has tried.

Distinguish an explanatory redraw from a source figure. Keep the original code's axis names when they carry meaning.

## Select the mode

- Use `quick` for one operation with obvious object types and no sharding, collectives, discrete routing, or multi-stage axis changes.
- Use `publication` for attention, multi-stage code paths, indices/masks, global-versus-local shapes, distributed computation, or any figure entering a handout, paper-reading page, slide, or public artifact.

Use the default three-zone composition when it helps: compact formula at the top, computation blocks in the middle, and axis/object/mechanism meaning at the bottom. Adapt the layout to the host document instead of forcing every figure into one canvas.

## Workflow

1. Reduce the input to one primary computation path. Preserve variable names from code when useful and state every inferred convention.
2. Create a JSON semantic ledger before drawing. Start from `assets/minimal-matmul-ledger.json` and validate it:

   ```bash
   python3 scripts/validate_ledger.py path/to/figure-ledger.json
   ```

3. For `publication` mode, read `references/tensor-invariants.md` completely. For `quick` mode, read at least its object, geometry, operation, and delivery rules relevant to the computation.
4. Copy `assets/minimal-matmul.tex` as a portable standalone starting point. Keep all required style definitions inside the resulting `.tex`; do not make the delivered source depend on this installed skill path.
5. Draw tensors from the ledger. Keep equal shapes geometrically equal, show every axis-changing operation explicitly, and route connectors without crossing unrelated objects.
6. Render into a fresh output directory with the bundled tool. Only use `--force` for a known, replaceable build.

   ```bash
   python3 scripts/render_figure.py path/to/figure.tex \
     --output-dir path/to/output --strict
   ```

7. Recompute the shapes independently, compare the ledger against the formula/code, and inspect the latest white-background PNG at original size and thumbnail size with an image viewer. Rendering success is not visual or mathematical validation.
8. Show the requested format and explain the key operation. Keep the editable source, other exports, ledger, and receipt together for reuse. Label a redraw as an explanatory reconstruction when source provenance matters.

## Output contract

For source stem `<slug>`, retain:

```text
<slug>.tex
<slug>-ledger.json
<slug>.pdf
<slug>.svg
<slug>-white.png
<slug>-transparent.png
<slug>-build.log
<slug>-receipt.json
```

The renderer compiles with XeLaTeX and disabled shell escape, exports vector and raster forms, checks the single-page contract, parses the SVG/PNG outputs, records hashes and dimensions, and rejects overfull boxes or missing glyphs in strict mode.

## Non-negotiable checks

- Distinguish values, scores/logits, probabilities, indices/IDs, masks/support, permutations, counts, and shape parameters.
- Close selection chains: scores -> values/indices -> gather/scatter/mask/route -> selected values.
- Preserve leading axes for last-dimension linear layers and distinguish global from per-rank shapes.
- Make contraction, broadcast, reduction, transpose, reshape, split, concat, and collective axes explicit.
- Draw square shapes as squares, transposes with swapped geometry, contracted axes with equal physical edge lengths, and shards that tile their parent exactly.
- Use color for stable semantic roles. Use structural support, not decorative texture, for masks, sparsity, diagonals, and partitions.
- Never insert an author handle, watermark, or branding line unless the user explicitly requests it.
- Never claim a redraw came from the source material. Preserve the source-versus-explanation boundary.

## Upstream provenance

This StudyArea-local adaptation derives from `wdkns/wdkns-skills` `tensor-formula-viz` at commit `22bcf90e53d2126aabe43181ab7503bf684318ed`, distributed under GPL-3.0. It removes the upstream mandatory identification line and the unneeded external style-reference image, adds deterministic tooling and a portable example, and narrows the trigger and routing contract. Preserve this provenance and review GPL-3.0 obligations before distributing the adapted skill itself.

Modified by StudyArea on 2026-12-30. Added a one-cell teaching example, clarified figure scope and made overwriting opt-in. The agent metadata now uses Chinese labels and a one-element example prompt. See [credits](../SOURCES.md) and the [GPLv3 license](../GPL-3.0.txt).
