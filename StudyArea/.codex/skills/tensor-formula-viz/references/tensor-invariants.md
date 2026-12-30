# Tensor visualization invariants

Use this reference to audit a tensor figure before delivery. The semantic ledger is the source of truth; labels, geometry, formulas, and prose must agree with it.

## 1. Object and axis semantics

Give every tensor one semantic object. Classify it as one of:

- `value`: activations, parameters, features, embeddings, or outputs;
- `score`: unnormalized compatibility, routing score, or logit;
- `probability`: normalized non-negative weights with a stated normalization axis;
- `index`: integer coordinate, rank, position, or ID with an explicit range;
- `mask`: Boolean or additive support with an explicit convention;
- `permutation`: an ordering or bijective index map;
- `count`: cardinality or frequency;
- `shape`: a dimension or configuration parameter.

State dtype/domain and what one entry means. Shape alone is insufficient. Keep score values, selected indices, masks, and selected values separate even when they share a producer.

For every axis, record a stable symbolic name and one meaning. Distinguish axes that have equal numeric sizes but different meanings, such as query position `T_q`, key position `T_k`, selected slot `r`, and source position `s`.

For discrete selection, show the complete chain once:

```text
scores -> TopKValues and TopKIndices -> gather/scatter/mask/route -> selected values
```

State ordering, duplicate, padding, and variable-cardinality conventions when they matter. An integer index tensor is not a Boolean mask. A useful address mapping is:

```text
G[b,t,r,:] = X[b,S[b,t,r],:]
M[b,t,s] = 1[s in S[b,t,:]]
```

## 2. Geometry ledger

Map matrix face shape `a x b` to physical height `a` and width `b`. Leading batch/head/rank axes use depth, offset sheets, or repeated panels; they do not silently change the last-two-axis face geometry.

Apply these invariants:

1. Equal face shapes have identical physical width and height throughout the figure.
2. An `a x a` matrix is square.
3. A transpose physically swaps face height and width.
4. In `(m x k)(k x n) -> (m x n)`, both occurrences of `k` use the same physical edge length.
5. Explicit shards tile their parent exactly on the declared split axis; equal shards have equal size.
6. Concatenation reverses its split. Size parts from declared shapes instead of visual convenience.
7. Geometry changes only at a labeled transpose, reshape, flatten, split, concat, gather, or similar operation.
8. Illustrative cell counts may compress real dimensions, but may not violate equality, square, transpose, contraction, or partition invariants.

Include the full offset stack in the object's bounding box. Do not hide semantic cells behind decorative back sheets.

## 3. Operation contracts

### Matmul, linear, and einsum

- Expose contracted axes and preserve all non-contracted leading axes.
- For a last-dimension linear layer:

  ```text
  (B x T x d_in)(d_in x d_out) -> B x T x d_out
  ```

- For `einsum`, list input axis strings, output axis string, and every removed/contracted axis in the ledger.

### Broadcast and reduction

- Show which absent or singleton axes are broadcast.
- State the reduction axis and whether it is removed or retained with size one.
- For softmax, name the normalization axis and show masks before softmax when that is the implemented order.

### Reshape, transpose, split, and concat

- Write the before/after axis order, not only the element count.
- For head splitting, state identities such as `d = h d_h` and retain batch/sequence axes.
- Never change a label without changing geometry when the last two axes swap.

### Sharding and collectives

- Record global and local shapes separately.
- Name the partitioned axis and rank count `p`; state divisibility assumptions such as `d_out % p = 0`.
- Show whether partial results are concatenated, summed, gathered, reduced, or scattered.
- Connect communication nodes to the actual producer and consumer. A collective is an operation, not decoration.

For column-parallel then row-parallel matrix multiplication, make the algebra explicit:

```text
X [W1^(1) | ... | W1^(p)] = [H^(1) | ... | H^(p)]
sum_r H^(r) W2^(r) = Y
```

### Attention

- Distinguish `T_q` and `T_k` unless self-attention equality is an explicit assumption.
- Show `Q K^T / sqrt(d_h)`, mask application, softmax over `T_k`, and multiplication by `V` in their implemented order.
- Preserve `B` and `h`; identify whether panels depict one batch/head or the full stacked tensor.

### MoE and routing

- Distinguish token axes, expert axes, selected-slot axes, capacity axes, and hidden axes.
- Show routing scores/probabilities separately from expert IDs.
- State whether weights are renormalized after Top-k and where capacity/drop/padding enters.

## 4. Visual and layout contract

- Prefer a white background, natural crop, restrained mid-chroma colors, neutral borders, and at most four active hue families in one algebraic row.
- Reuse one color per semantic role, rank, or head. Do not reuse a hue for unrelated objects merely to balance the composition.
- Render known zeros unfilled. Draw exact support for causal, diagonal, block, sparse, or partition masks.
- Reserve separate lanes for formula, stage labels, connectors, tensor/operator row, tensor names, shapes, and meaning text.
- Treat all tensors, offset stacks, brackets, labels, arrows, and meaning boxes as collision boxes. Tangency between unrelated boxes counts as collision.
- Connectors stay behind objects, touch only their source/target borders, and do not cross unrelated tensors or labels.
- Keep the smallest readable type hierarchy. When space fails, shorten secondary prose, widen the crop, or add a row before shrinking text.
- Do not force a title, dashboard, decorative pills, shadows, or branding into the figure.

## 5. Delivery audit

Before delivery:

1. Validate the JSON ledger.
2. Recompute all shapes from the formula or code independently.
3. Verify every operation's inputs, outputs, and changed axes.
4. Compile and export with `render_figure.py --strict`.
5. Inspect the white PNG at original size for clipping, overlap, tangency, glyph loss, and connector crossings.
6. Inspect a thumbnail for semantic color reuse, hierarchy, and overall reading order.
7. Compare the figure against the ledger one last time.
8. Deliver source, vectors, rasters, ledger, receipt, preview, and a concise mechanism explanation.

Compilation proves syntax. The ledger validator proves required fields. Neither proves the mathematics or the visual layout; those require independent recomputation and visual inspection.
