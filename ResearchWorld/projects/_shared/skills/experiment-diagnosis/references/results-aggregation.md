> Migrated from standalone `analyze-results` into `experiment-diagnosis/references/results-aggregation.md`. Handles raw comparison tables, `EXPERIMENT_JOURNAL.jsonl` experiment-tree summaries, and multi-seed aggregation alongside `experiment-diagnosis`.

# Analyze Experiment Results

Answer `$ARGUMENTS` with the relevant evidence. Use only the parts that help. A journal alone does not require a report; an explicit request or project contract can.

## Constants

- **EXPERIMENT_JOURNAL = `refine-logs/EXPERIMENT_JOURNAL.jsonl`** — Optional lightweight experiment-tree input when present.
- **RESULTS_REPORT = `refine-logs/RESULTS_ANALYSIS.md`** — Optional persistent summary target when requested or when an enclosing workflow expects it (otherwise deliver inline).

## Locate relevant evidence

Use the project's authoritative records and the specific runs in scope. Possible sources, not a search checklist:

1. explicit result paths passed in `$ARGUMENTS` or project-canonical analysis/output directories
2. `refine-logs/EXPERIMENT_JOURNAL.jsonl`
3. `refine-logs/EXPERIMENT_RESULTS.md` / `refine-logs/EXPERIMENT_TRACKER.md`
4. JSON/CSV files under `results/`, `figures/`, `outputs/`, or project-specific run directories
5. W&B exports or raw log files when the project uses them

If a journal or run log exists, keep failed, skipped, and inconclusive nodes. They are evidence about the search path, not noise.

## Comparing measurements

Choose the level of detail that can answer the question. Equal scores can hide different errors: compare matched cases if available; totals alone cannot establish overlap. When a comparison table is useful, include the relevant fields:
- **Independent variables**: model type, hyperparameters, data config
- **Dependent variables**: primary metric (e.g., perplexity, accuracy, loss), secondary metrics
- **Delta vs baseline**: report raw values, units, metric direction and the absolute change `method - baseline`. A percentage improvement is optional and valid only for comparable measurements on a meaningful ratio scale with a strictly positive baseline: use `100 * (method - baseline) / baseline` for higher-is-better, or `100 * (baseline - method) / baseline` for lower-is-better. For zero/negative baselines or non-ratio scores, mark percentage improvement **N/A** and keep the absolute change; do not invent an epsilon denominator or silently use `abs(baseline)`. Distinguish percentage points from relative percent.
- **Progressive stage** when present:
  `S1_initial`, `S2_baseline`, `S3_creative`, `S4_ablation`
- **Journal node** when present: `node_id`, `parent_id`, `action`,
  `decision`, and linked `claim_ids`

For an experiment-tree summary, use the journal's own structure and include as applicable:

- total nodes
- planned/running/done/failed/skipped counts
- good/buggy/inconclusive/blocked decisions
- best valid node among comparable runs by the specified primary metric, respecting `metric.maximize`; give ID, stage if present, metric, parent and artifact source. Do not rank incomparable runs.
- metric history by stage
- parent/child relations for improvement or debug paths
- failed-path lessons that should constrain the next run

## Statistical interpretation

- For comparable multi-seed results, retain mean +/- std, seed count, missing runs and reproducibility checks. Show individual outcomes when the summary hides important differences.
- If sweeping a parameter: identify trends (monotonic, U-shaped, plateau)
- Flag outliers or suspicious results
- State when a missing baseline or ablation limits the claim. An exploratory result is still informative; don't require a particular stage naming scheme.

## Interpreting a finding

Distinguish observations from explanations and indicate what changes for the question. A valid negative or inconclusive result can stand on its own.

For journal-based decisions, link supporting and contradicting nodes. Distinguish a valid negative result from a failed measurement. If asked for next candidates, describe the relevant debug, improvement, seed evaluation or ablation options; do not append or launch them on the strength of a diagnosis.

## Deliver and hand off

Answer inline by default. A single sourced number, a pair of examples or a plot can be sufficient.

- Only write or update `refine-logs/RESULTS_ANALYSIS.md` (or the project's canonical analysis location) when persistent output is requested or required by an enclosing pipeline.
- For deeper mechanistic interpretation, anomaly discovery, or deciding the next scientific direction, hand off to `experiment-diagnosis` (for numeric-vs-raw verification, use `integrity-audit` claim mode or `projects/_shared/tools/evidence_check.py`).

## Full analysis report

When the user or an authorized workflow requires the full report, preserve its required fields. For the standard report include:
1. Raw data table
2. Experiment journal summary, if `EXPERIMENT_JOURNAL.jsonl` exists
3. Best node and metric, if determinable
4. Failed / inconclusive paths considered
5. Key findings (numbered, concise)
6. Suggested next experiments (if any)

Use this structure for the standard `RESULTS_ANALYSIS.md`. Mark missing or inapplicable fields explicitly rather than inventing stages, winners or follow-ups:

```markdown
# Results Analysis

## Sources
- Journal: refine-logs/EXPERIMENT_JOURNAL.jsonl
- Result files:

## Raw Data Table
| Run | Node | Stage | System | Metric | Delta vs Baseline | Status |
|-----|------|-------|--------|--------|-------------------|--------|

## Experiment Journal Summary
- Nodes total:
- Done / failed / skipped:
- Good / buggy / inconclusive / blocked:
- Stage coverage:

## Best Node
- Node:
- Stage:
- Metric:
- Parent:
- Artifacts:

## Findings
1.

## Failed / Inconclusive Paths
- Node:
- Lesson:

## Next Expansion Candidates
- Node/action:
- Reason:
```

## Rules

- Failed paths are evidence. Do not drop them just because they are not the best
  run.
- Do not infer a general claim from the best metric alone; check baseline,
  seed, and ablation coverage.
- Preserve provenance: every numeric claim should point to a result file, run
  id, or journal node.
