> Migrated from standalone `experiment-bridge` into `research-engineer/references/execution-bridge.md`. Captures sanity-first verification, evidence-based recovery after failed patches, and authorized plan-to-run handoffs.

# Experiment Bridge

Implement, sanity-check, and (when authorized) deploy experiments for: **$ARGUMENTS**

## Overview

This reference supports a **plan-to-execution handoff** when the task needs one. It accepts an experiment plan, a `problem-framing` hypothesis/mechanism note, or an active project's experiment protocol. Implement only missing work, validate changed or uncertain behavior with suitable evidence, deploy authorized runs, and reuse the project's own records. Select only the phases relevant to the task; the phase order below is illustrative, not a required pipeline.

Compatible with `research-pipeline` campaigns and existing `refine-logs/` / `idea-stage/` project artifacts.

## Optional legacy workflow settings

- **AUTO_DEPLOY = false** — Do **not** launch compute runs without current authorization (either directly from the user or within an enclosing authorized autonomous research campaign). A flag alone grants no authority. When `false`, stop at the requested pre-deploy boundary.
- **CODE_REVIEW** — If an independent reviewer route is available and warranted, review consequential code before spending heavy compute. Do not require a separate review for a routine repair; do not hardcode a model or report an unavailable review as done.
- **SANITY_FIRST** — Honor a project-required check; otherwise reuse valid evidence and run a targeted sanity check only when it exercises a changed or critical path, catches a realistic failure, and affects the next decision.
- **MAX_PARALLEL_RUNS** — A limit only when supplied by the active run or project. Respect current authorization, resource occupancy, budget and host/project limits; no shared numerical default.
- **BASE_REPO = false** — Optional base codebase URL/path to build on top of.
- **COMPACT = false** — Optional compact log mode (`EXPERIMENT_LOG.md`).
- **EXPERIMENT_JOURNAL = `refine-logs/EXPERIMENT_JOURNAL.jsonl`** — Legacy journal location only when required by the project or caller.
- **JOURNAL_MODE** — Append planned/running/done/failed/skipped rows only to an authorized designated journal; do not create a new ledger just because no existing journal was found.

## Inputs

Accept whichever authoritative inputs exist for the task (do **not** require legacy pipeline filenames to exist):

When an enclosing workflow supplies selected-idea, proposal, plan, or run identity paths, verify that they all refer to the same active project and selected task before touching code or compute. Do not silently fall back to a fixed-path artifact from another run; preserve it and report a blocked handoff or request a matching plan.

1. Explicit experiment plan or specification from `$ARGUMENTS`, current conversation, `problem-framing`, or `experiment-plan`
2. Project-canonical protocol & control docs (`AGENTS.md`, `CURRENT.md`, `PROJECT_GUIDE.md`, `docs/project-control/`, `EXPERIMENT_PROTOCOL.md`) and target host policy cards (`~/.codex/ops/hosts/`)
3. Existing pipeline artifacts when present (`refine-logs/EXPERIMENT_PLAN.md`, `refine-logs/EXPERIMENT_TRACKER.md`, `refine-logs/EXPERIMENT_JOURNAL.jsonl`, `refine-logs/FINAL_PROPOSAL.md`, `idea-stage/SELECTED_IDEA.json`, `idea-stage/IDEA_CANDIDATES.md`, `idea-stage/IDEA_REPORT.md`)

If neither conversation context nor project files specify what to implement/run, ask the user.

## Workflow

### Phase 1: Parse Plan, Project Protocol, and Host Constraints

Before touching code or compute:

1. Read the active project's `AGENTS.md` / protocol and the target host card in `~/.codex/ops/hosts/` (never override project fairness, concurrency, locking, or compute-authorization rules).
2. Extract the actual dependencies, meaningful milestones, datasets/splits, variants, metrics, setup details, success criteria, and compute budget. A task may start from existing evidence, a small exploratory comparison, or a verified implementation; no fixed sanity/baseline/main/ablation sequence is required.
3. Reuse existing journal or project run records so already-completed or known-failed paths are preserved.
4. Do **not** auto-create legacy `idea-stage/docs/research_contract.md` files unless an enclosing legacy workflow explicitly expects one.

### Phase 2: Implement Experiment Code

**If `BASE_REPO` is set** — clone the repo first:

```bash
git clone <BASE_REPO> base_repo/
```

For the required work, in dependency order, implement the missing experiment scripts or extend the existing ones:

1. **Check existing code** — scan the project (or cloned `base_repo/`) for existing experiment scripts, model code, and data loaders. Reuse as much as possible.

2. **Implement missing pieces:**
   - Training scripts with proper argparse (all hyperparameters configurable)
   - Evaluation scripts computing the specified metrics
   - Data loading / preprocessing if needed
   - Baseline implementations if not already present
   - Record and control relevant randomness according to the protocol
   - Results saved to JSON/CSV for later analysis
   - Reuse native logging; use W&B only with current authorization for the exact destination (configuration alone is not permission)

3. **Follow the actual plan and dependencies** — choose the smallest meaningful validation and reuse completed work; do not require all example milestones.

4. **Self-review before deploying:**
   - Are the protocol's relevant settings reflected in the resolved configuration and actual computation?
   - Is randomness controlled or recorded as the comparison requires?
   - Are results saved in a parseable format (JSON/CSV)?
   - Does the code preserve the specified scientific mechanism?
   - Is the evaluator appropriate for the intended question, with genuine ground truth or explicitly scoped proxy, simulated, self-supervised, or human evaluation? Follow [experiment integrity](../../shared-references/experiment-integrity.md); never present another model's output as dataset ground truth.

5. **Bind to the project's run ID and designated ledger.** Only for an authorized legacy journal, prepare rows as follows:
   - Reuse planned `node_id` from `EXPERIMENT_JOURNAL.jsonl` when present.
   - Otherwise allocate deterministic IDs such as `S1-R001`, `S2-R002`.
   - Set `parent_id` to the prior best node when a run improves/debugs a
     previous path; use `null` for root sanity/baseline drafts.
   - Set `action` to `draft`, `debug`, `improve`, `ablation`, or `seed_eval`.

### Phase 3: Targeted Sanity Check (when needed and authorized)

If an applicable required check or evidence gap justifies a new probe, run the smallest relevant authorized check. Do not repeat a verified equivalent check (or launch any check on discussion-only or status-only requests). A project can use its native command; the standalone route is:

```
/run-experiment [sanity experiment command]
```

Wait for completion. Verify:
- Training loop runs without errors
- Metrics are computed and saved correctly
- GPU memory usage is within bounds
- Output format matches expectations

If sanity fails, inspect the bound traceback and original output before changing code. Never rerun unchanged hoping for a different result. For surprising reviewer verdicts see [`review-tracing.md`](../../shared-references/review-tracing.md) § *Debugging With Traces*.

- If the observer failed, recover the reading from the verified native path. Preserve valid results and charges; do not regenerate them to repair reporting.
- If computation failed, isolate the first divergence that actually explains the failure. Make the smallest supported fix, then repeat the failing check and a known-good case. Do not deploy with a broken sanity check.
- Repeated failure calls for a different explanation, not automatic rewriting. Prefer an existing working path. Only consider an isolated reimplementation when the fault is structural and replacement is authorized. Preserve previous attempts, plans, data, results and budgets. If still blocked, report the mismatch, command and relevant log evidence; seek an authorized second opinion for unresolved high-impact questions, respecting project limits.

### Phase 4: Deploy Full Experiments (Only When Authorized)

Verify deployment authorization (explicit user approval or active enclosing autonomous campaign authorization) and target host compatibility before launching:

- Use `run-experiment` (or the project's native authorized launcher per `AGENTS.md` and `~/.codex/ops/hosts/`) for single/small runs, Slurm clusters, or Ascend NPU hosts.
- The shared `experiment-queue` executor is disabled. For batches or phase dependencies, use an authorized project-native scheduler compatible with the actual host; if none exists, report the blocker. Existing project-local copies are not automatically updated or trusted.

For each milestone:
1. Deploy experiments only through an authorized compatible launcher, within the approved parallelism and budget.
2. Use `/monitor-experiment` or the project's authorized read-only monitor; do not assume a queue state file proves success.
3. Collect results as experiments complete
4. Record verified transitions in the project's designated system when authorized. For a legacy append-only journal use `running|done|failed|skipped`; do not rewrite previous rows.

Backend lifecycle rules:
- **Vast.ai**: record instance id, SSH endpoint, mounted data/checkpoints, estimated hourly cost, and cleanup policy. If `auto_destroy` is configured, write the exact cleanup command before launch.
- **Modal**: verify app/function, image/dependencies, secrets, volumes, and output persistence before launch.
- **Local/SSH**: verify GPU availability, environment activation, log path, and result path before launching.
- If a backend is unreachable or misconfigured, stop with a configuration issue instead of silently switching backend.

**Pre-deploy checkpoint (when the task calls for one):**

```
🔧 Code implementation complete. Ready to deploy:

Milestone 0 (sanity): [status — passed/pending]
Milestone 1 (baseline): [N experiments, ~X GPU-hours]
Milestone 2 (main method): [N experiments, ~X GPU-hours]
Milestone 3 (ablations): [N experiments, ~X GPU-hours]

Total estimated: [actual resource units and allocation]

Pending authorization or dependency: [only if required]
```

Use only applicable rows; a ready-to-run implementation need not produce a full campaign estimate.

### Phase 5: Collect Initial Results

As experiments complete:

1. **Parse output files** (JSON/CSV/logs) for key metrics
2. **Training quality check** — follow [`training-and-validation.md`](training-and-validation.md) with available local logs/metrics; use [`monitor-experiment` training diagnostics](../../monitor-experiment/references/training-diagnostics.md) for running jobs. W&B is optional; report checks that lacked evidence as unassessed.
3. **Use the project's authoritative status and evidence records.** Update only when authorized; never create parallel trackers or duplicate native receipts.
4. **Check the agreed success criteria** against the actual outputs, not just the exit status.
5. **Legacy fallback only:** if the project uses `refine-logs/EXPERIMENT_JOURNAL.jsonl`, append a row in its schema, for example:

```json
{
  "timestamp": "<UTC ISO-8601>",
  "node_id": "S1-R001",
  "parent_id": null,
  "stage": "S1_initial|S2_baseline|S3_creative|S4_ablation",
  "action": "draft|debug|improve|ablation|seed_eval",
  "run_id": "R001",
  "command": "python ...",
  "status": "done|failed|skipped",
  "metric": {"name": "", "value": null, "maximize": true},
  "decision": "good|buggy|inconclusive|blocked",
  "claim_ids": ["C1"],
  "artifacts": ["results/...json"],
  "failure_reason": "",
  "next_action": "continue|debug|improve|ablate|stop"
}
```

6. **Summarize in the designated channel.** Only use this legacy file template when required by the project:

```markdown
# Initial Experiment Results

**Date**: [today]
**Plan**: refine-logs/EXPERIMENT_PLAN.md
**Journal**: refine-logs/EXPERIMENT_JOURNAL.jsonl

## Results by Milestone

### M0: Sanity — PASSED
- [result]

### M1: Baselines
| Run | System | Key Metric | Status |
|-----|--------|-----------|--------|
| R001 | baseline_1 | X.XX | DONE |

### M2: Main Method
| Run | System | Key Metric | Status |
|-----|--------|-----------|--------|
| R003 | our_method | X.XX | DONE |

### M3: Ablations
...

## Summary
- [X/Y] must-run experiments completed
- Journal nodes: [total], good: [N], buggy/failed: [N], inconclusive: [N]
- Best node: [node_id + metric]
- Main result: [positive/negative/inconclusive]
- Ready for diagnosis/review (`experiment-diagnosis` / `research-review`): [YES/NO]

## Next Step
→ `experiment-diagnosis` / `research-pipeline`
```

### Phase 5.5: Write Compact Log (when COMPACT = true)

**Skip entirely if `COMPACT` is `false`.**

Append each completed experiment to `EXPERIMENT_LOG.md`:

```markdown
## [Run ID] — [timestamp]
- **System**: [method name]
- **Config**: [key hyperparameters]
- **Result**: [primary metric = X.XX]
- **Verdict**: [positive / negative / inconclusive]
- **Reproduce**: `python train.py --config configs/run_id.yaml --seed 42`
```

### Phase 5.6: Mechanism-Driven Ablation Planning (When In Scope)

When results leave a mechanism or confound unresolved, use [ablation design](../../experiment-plan/references/ablation-design.md) in `experiment-plan`. A protocol-valid negative or inconclusive result can warrant the most discriminating intervention; do not gate planning on a positive main result. If execution or measurement failed, diagnose or repair that first; do not interpret the failure as a scientific negative.

Identify what each comparison could distinguish, record proposed runs separately from completed outcomes, and reuse the project's plan/tracker when it exists. If the evidence or budget cannot support a useful comparison, report why. Planning does not authorize deployment.

### Phase 6: Task-Driven Handoff

Match the handoff to what the user or enclosing task actually requested—do **not** force `experiment-diagnosis` or `research-pipeline` if the user only asked to implement or deploy experiments:

- **Deploy-only request**: verify the worker or scheduler state against the run, report the actual status and evidence paths, then stop. Submission is not verified progress.
- **Scientific analysis / discovery follow-up**: pass collected results and journal/log paths to `experiment-diagnosis`; use its [results aggregation reference](../../experiment-diagnosis/references/results-aggregation.md) for summary tables and `integrity-audit` (experiment mode) for integrity checks.
- **Legacy caller**: preserve `refine-logs/EXPERIMENT_RESULTS.md`, `EXPERIMENT_TRACKER.md`, and `EXPERIMENT_JOURNAL.jsonl` where required. Using `research-pipeline` alone does not require these files.

## Composing with Other Skills

```
/problem-framing       -> research question, hypothesis, and mechanism
/experiment-plan       -> exploratory or confirmatory experiment design
/research-engineer     -> implement, sanity-check, deploy (when authorized), log
/experiment-diagnosis  -> scientific interpretation, anomaly discovery, next direction
```

Enclosing autonomous runs (`research-pipeline`) remain compatible with existing `refine-logs/` artifacts.
