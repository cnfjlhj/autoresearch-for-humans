> Migrated from standalone `dse-loop` into `research-pipeline/references/dse-contract.md`. For local foreground sweeps with immutable evaluators, pair this contract with `../scripts/research_loop.py`.

# DSE Loop: Bounded Adaptive Experiment Search

Use prior experiment results to choose the next approved design point, run it through the project's existing experiment machinery, and stop at an objective or budget gate.

This Skill adds one capability that `experiment-plan`, `run-experiment`, and `experiment-diagnosis` do not provide by themselves: **adaptive selection of the next parameter point**. It does not replace those Skills.

## Hard boundary

A DSE loop is autonomous only **inside a user-approved contract**. It must not invent a scientific search space, expand one, change source code, alter controls, spend unapproved compute, or reinterpret the objective.

Never treat a generic request such as “optimize this” as authorization to launch DSE. First determine whether the user means code optimization, method improvement, fixed-grid tuning, or adaptive parameter search.

Follow the project-level `AGENTS.md`, `PROJECT_GUIDE.md`, compute contract, and artifact-owner rules before this Skill.

## Route adjacent work instead of duplicating it

- Use `../experiment-plan/SKILL.md` to define claims, controls, metrics, budgets, and the initial approved matrix.
- Use ``projects/_shared/tools/experiment_queue/`` for offline fixed-batch manifest preparation; its executor is disabled. Use an authorized compatible project-native scheduler for actual runs.
- Use `../run-experiment/SKILL.md` for the approved local or remote execution route.
- Use `../monitor-experiment/SKILL.md` for long-running job status.
- Use `../experiment-diagnosis/SKILL.md` for final statistical and scientific interpretation.

DSE owns the next-point policy and its state ledger. Existing launchers, queues, run directories, logs, and result files remain owned by their existing workflows.

## Required DSE contract

Before launching iteration 0, record all fields below in `DSE_PLAN.md` or an equivalent project-owned plan:

1. **Question** — what bounded engineering or scientific tuning question is being answered?
2. **Execution route** — the validated command, queue manifest generator, or existing experiment launcher.
3. **Approved parameter space** — every tunable parameter, type, allowed values or numeric bounds, and any forbidden combinations.
4. **Immutable controls** — task, method family, dataset, split, seed policy, batch/rollout semantics, loss, optimizer, evaluation protocol, and other fields that must not drift.
5. **Objective** — metric name, minimize/maximize direction, parser, aggregation rule, and tie-breaking rule.
6. **Constraints** — validity, quality, latency, memory, cost, or safety constraints that make a point infeasible.
7. **Budget** — maximum iterations, wall-clock limit, GPU-hours or cost limit when applicable, and maximum concurrency.
8. **Stop gates** — target value, patience, minimum meaningful improvement, or other objective stopping rules.
9. **Artifact owner** — the existing project directory that will own DSE state and reports.
10. **Execution approval** — the user's approval for this parameter space, budget, and compute route.

If any field is missing, ambiguous, or contradicted by existing project policy, prepare the contract and stop for approval. Do not fill scientific ranges from generic domain intuition.

### Parameter-space rule

Reading code and configs to discover defaults, types, or supported values is allowed. Those findings are proposals, not authorization.

- Do not automatically widen a range when the best point lies on a boundary.
- Do not add a new parameter because it appears promising.
- Do not change source constants when a command-line or generated override is unavailable.
- Do not alter immutable controls to rescue a poor result.

Any such change requires a **PLAN CHANGE ALERT** containing the evidence, proposed diff to the contract, budget impact, and the user's approval before another run.

## Artifact contract

Resolve `DSE_ROOT` from the project's existing output conventions. Do not create a generic root-level `dse_results/` directory when the project already owns experiment or analysis artifacts elsewhere. If no durable owner exists, ask before creating one.

Inside `DSE_ROOT`, maintain:

```text
DSE_PLAN.md              approved contract and revisions
DSE_STATE.json           current machine-readable state
DSE_LOG.csv              one row per attempted design point
configs/                 generated per-point overrides only
round_receipts/          launch/result/decision receipts
DSE_REPORT.md            final bounded conclusion
```

Large raw logs, checkpoints, and result trees remain in the existing run owner's directory. Record their canonical paths and, when useful, size or hash in the receipt rather than copying them.

Follow:

- `../shared-references/output-versioning.md`
- `../shared-references/output-manifest.md`
- `../shared-references/output-language.md`
- `../shared-references/external-cadence.md`

## Phase 0: Validate the harness

1. Read the approved DSE contract and project execution instructions.
2. Confirm the execution route exists and that its environment is already validated.
3. Identify the baseline configuration and canonical output location.
4. Reuse an existing metric parser when available. Otherwise create a parser inside `DSE_ROOT` and test it against a completed known run.
5. Verify that parsing the same completed result twice returns the same value and feasibility classification.
6. Confirm that one proposed baseline or canary run fits the approved compute and wall-clock budget.
7. Write `DSE_STATE.json` with status `ready`, iteration `0`, the contract revision, and remaining budget.

Do not start adaptive search while metric comparability, environment identity, or output ownership is unresolved.

## Phase 1: Baseline and initial points

Run or import a baseline using the same evaluation semantics as every later point.

Then choose a small initial set from the **approved** space:

- prefer existing completed points before launching duplicates;
- cover boundaries and a small number of interior points;
- use a fixed grid for a very small discrete space;
- use a seeded space-filling selection for a larger approved space;
- preserve the seed or deterministic selection receipt.

Parallel execution is allowed only when the project launcher supports it, the points are independent, and the approved concurrency and GPU allocation remain satisfied.

## Phase 2: Adaptive selection

After each settled round:

1. Load `DSE_LOG.csv` and all new result receipts.
2. Exclude infeasible points from “best” even when their raw objective is attractive.
3. Check that metric and environment identity remain comparable.
4. Select the next point using the simplest justified policy:
   - fine grid around a promising region for one to three parameters;
   - coordinate descent for several mostly separable parameters;
   - categorical enumeration for a small discrete space;
   - binary/golden-section search only for a demonstrably ordered one-dimensional objective;
   - Pareto tracking for explicitly approved multi-objective search.
5. Reject duplicates by canonicalized parameter tuple.
6. Write a round decision receipt before launch.
7. Launch through the approved existing route.
8. Record terminal evidence before choosing another point.

Do not present a heuristic proposal as a statistically established optimum.

## Per-point ledger

`DSE_LOG.csv` must contain enough information to reproduce the decision path. At minimum:

```text
iteration,round,parameter_tuple,objective,feasible,status,run_id,result_path,environment_id,started_at,finished_at,decision_reason,contract_revision
```

Log every attempted point, including launch failures, invalid outputs, constraint violations, timeouts, and user-cancelled runs. Never silently remove a failed row.

Each `round_receipts/round_<N>.json` should record:

- state hash or revision read before selection;
- candidates considered;
- selected point and deterministic reason;
- remaining budget before launch;
- launch receipt or existing run identifier;
- terminal evidence and parser result;
- next stop/go decision.

## Stop conditions

Stop before starting another run when any condition holds:

- objective target reached;
- maximum iterations, wall-clock, GPU-hours, or cost budget exhausted;
- approved patience exhausted;
- no untried feasible point remains;
- improvement is below the approved meaningful threshold;
- parser, environment, or metric comparability becomes uncertain;
- the same infrastructure or harness failure occurs three times with different points;
- a required range or source change lies outside the approved contract;
- the user stops or changes the plan.

A stopped loop may recommend a contract change, but it must not apply that change itself.

## Failure handling

- A failed experiment is evidence about that point, not permission to mutate the method.
- Diagnose one concrete failure before retrying. Do not mechanically repeat the same hypothesis.
- If the generated wrapper or parser is defective, repair only that task-owned artifact, then re-validate it against a completed result.
- If the same failure persists after a clean wrapper/parser repair, stop and report the environment or specification as the blocker.
- Never delete the ledger, receipts, existing project logs, user source, or result directories to “start clean”.
- Do not kill processes the loop did not start.
- Do not commit, push, or synchronize remote code implicitly.

## Recovery

Resume only from durable state:

1. Read `DSE_PLAN.md` and its approved revision.
2. Read `DSE_STATE.json` and `DSE_LOG.csv`.
3. Reconcile any `running` point against the actual launcher, queue, process, and expected output.
4. Mark it terminal only with evidence; process disappearance alone is not success.
5. Recompute remaining budget.
6. Continue with the next untried point only if the contract still matches the project and user request.

## Final report

Write `DSE_REPORT.md` with:

- approved question, space, objective, constraints, and budget;
- baseline and best feasible observed point;
- search trajectory and terminal reason;
- parameter sensitivity supported by observed points;
- Pareto frontier when applicable;
- failed and infeasible regions;
- exact evidence paths and receipt coverage;
- what was not searched;
- whether the result is a best observed point, a local optimum candidate, or a bounded exhaustive optimum;
- recommended next action and any proposed contract change.

Then route scientific interpretation to `analyze-results` when the DSE result is intended to support a research claim.

## Completion gate

Do not claim completion until:

- every launched point has terminal evidence or is explicitly marked unresolved;
- ledger and state agree;
- the budget and stop reason are recorded;
- the reported best point satisfies all constraints;
- generated configs and parsers have a runnable validation receipt;
- output manifest entries are current;
- no unapproved parameter, control, source, or route change occurred.
