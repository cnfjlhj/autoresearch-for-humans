# Algorithmic Comparison Grid

## What This Pattern Is

A visual comparison format for a family of methods that solve the same task loop
but differ in a few mechanism modules.

Each method is shown as a compact pseudocode box. All boxes use shared notation,
so the reader can identify differences by scanning the lines rather than reading
long prose.

The seed reference is Dynamic Cheatsheet Figure 3, preserved locally at:

```text
references/dynamic-cheatsheet-figure3-algorithmic-grid.png
```

## Why It Works

This pattern is effective because it compares **algorithmic structure**, not just
metrics or feature checkmarks.

It turns questions such as:

```text
Does this method use memory?
Does it retrieve examples?
Does it curate or rewrite memory?
Does it concatenate full history?
Does it use a verifier gate?
```

into visible pseudocode differences.

## Visual Grammar

Use this layout when methods share a common loop:

```text
for i in [1,...,n]:
    ... build memory/context/evidence ...
    ... generate answer ...
    ... optionally evaluate/verify ...
    ... optionally update memory/context ...
```

Recommended visual elements:

1. **One box per method**.
2. **Consistent notation across all boxes**.
3. **Short method labels** in colored headers.
4. **Color families** for method types, e.g. baseline / retrieval / dynamic memory / ours.
5. **Right-side role annotations** in gray italic text, e.g. `Retrieval`, `Memory curation`, `Solution generation`.
6. **Minimal prose inside the figure**; put detailed explanation in the caption.

## When To Use

Use this pattern for:

- baseline vs proposed method comparison;
- static memory vs dynamic memory;
- full-history vs retrieval-based context;
- ACE-style playbook vs MCE-style skill evolution;
- verifier-gated updates vs prompt-only updates;
- ablation over modules such as retriever, curator, reflector, verifier, or regression gate.

## When Not To Use

Avoid this pattern if:

- methods do not share a comparable control flow;
- the main comparison is empirical results only;
- the figure would need too many low-level implementation details;
- the notation cannot be made consistent across boxes.

## EquationalCheatsheet Adaptation

For EquationalCheatsheet, this pattern can compare:

```text
BL: No Cheatsheet
SC: Static Cheatsheet
DC: Dynamic Cheatsheet
ACE: Agentic Playbook
MCE: Skill-Evolved Context
Ours: Verifier-Gated Typed Equational Cheatsheet
```

A possible box for our method:

```text
M_0 <- typed seed rules
for i in [1,...,n] do
    R_i = RetrieveRules(x_i, M_{i-1})          ▷ Rule retrieval
    y_i = Solve(x_i, R_i)                     ▷ Solution generation
    e_i = Verify(x_i, y_i)                    ▷ Proof/counterexample verification
    Δ_i = CuratePatch(M_{i-1}, x_i, y_i, e_i) ▷ Memory patch proposal
    M_i = Gate(M_{i-1}, Δ_i, regression, V)   ▷ Regression-gated update
end for
```

This makes the intended contribution visually explicit:

```text
dynamic memory
+ typed rule representation
+ verifier evidence
+ regression gate
+ solver transfer path
```

## Stored Reference Material

- `references/dynamic-cheatsheet-figure3-algorithmic-grid.png` — original user-provided reference screenshot.
- `metadata.yaml` — searchable tags and source/provenance information.
- `template.md` — reusable text scaffold for adapting the pattern.
- `usage-notes.md` — practical guidance and pitfalls.
