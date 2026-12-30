# Result Templates

Adapted from CCFA-Skills (`ccf-experiment-designer/references/result-templates.md`, MIT License, Copyright (c) 2026 Chaoyue Li) for ResearchWorld.

Use these templates to create fill-in result schemas from an experiment design. For manuscript LaTeX, reuse `\emptycell` or define `\newcommand{\emptycell}{\textemdash}` once. For Markdown use `—`.

Missing values are **not** zero, failure, or inapplicability (use separately explained `N/A` for inapplicability). Never write `TBD` in manuscript prose, compute aggregates over unknown cells, bold/highlight an unknown winner, or fabricate predicted result analysis.

These are optional schema examples, not a mandatory experiment package. Include only tables that serve the actual scientific question or manuscript structure. Internal planning notes (expected observations, claim status) do not automatically become paper text.

## Question / Claim–Evidence Matrix

```md
| Question / Claim | Competing explanation | Discriminating evidence | Task / benchmark | Comparisons | Measurements | Result placeholder | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  | — | planned / running / done |
```

## Main Comparison Table

```md
| Method / Variant | Source & Version | Setting / Budget | Metric 1 ↑/↓ | Metric 2 ↑/↓ | Metric 3 ↑/↓ | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Proposed method | current work |  | — | — | — |  |
| Baseline A | verified source |  | — | — | — |  |
| Baseline B | verified source |  | — | — | — |  |
```

## Mechanism / Ablation Table

```md
| Variant | Component / Condition Changed | Mechanism Tested | Metric 1 ↑/↓ | Metric 2 ↑/↓ | Interpretation (fill only after results) |
| --- | --- | --- | --- | --- | --- |
| Full method | none | full mechanism | — | — |  |
| w/o component A | remove A | necessity of A | — | — |  |
| simpler replacement | replace A | specificity of A | — | — |  |
```

## Robustness / Stress / Boundary Table

```md
| Condition / Shift | Why It Matters | Task / Workload | Metric | Observed Result | Boundary / Failure Mode | Question Resolved |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  | — |  |  |
```

## Qualitative / Behavioral Trajectory Table

```md
| Case / Trajectory | Selection Rule | Phenomenon Observed | Raw Evidence Path | Mechanism Clue | Limitation / Scope |
| --- | --- | --- | --- | --- | --- |
|  | representative / hard / failure / anomaly | — |  |  |  |
```

## Execution Priority Table

```md
| Priority | Experiment | Question / Decision Resolved | Est. Cost | Dependency | Scope (core / optional) | Stop Condition |
| --- | --- | --- | --- | --- | --- | --- |
| P0 |  |  | low / medium / high |  | core |  |
```

## No-Fabrication Reminder

When delivering unfilled schemas alongside a plan or draft, include a brief note outside manuscript prose:

```text
Empty cells (—) await actual results from the stated method, budget, and protocol. Update all dependent aggregates and textual claims only after primary results are verified.
```
