# Autonomous Research Protocol (CCFA-Adapted for ResearchWorld)

> Adapted from `CCFA-Skills/ccf-pipeline-orchestrator/references/autonomous-research.md` (MIT License) for ResearchWorld's Cognitive Layer and dual local/remote execution architecture.

Use this protocol **only** when the user explicitly authorizes iterative scientific work (hypothesis development, experiments, observed feedback, and evidence-driven continuation). An ordinary discussion, plan request, or idea review does **not** authorize autonomous execution.

## Scope And Ownership

The orchestrator integrates evidence, enforces the run contract and budget, and coordinates actual authorized host tools. Loading specialist guidance does not require spawning a separate agent for every step; delegate only when isolation or parallelism materially helps.

| Contribution | ResearchWorld Owner |
|---|---|
| Candidate mechanism, changed assumption, problem redefinition, or search strategy | `problem-framing` (and `research-review` for consequential concept critique without imposing premature experiment rules) |
| Closest prior work, intellectual history, novelty overlap, dataset/baseline provenance | `research-survey` (preserve exact source & version anchors) |
| Discriminating comparison protocol, controls, ablations, execution specification | `experiment-plan` |
| Codebase fit, implementation, baseline reproduction, sanity-first bridge, training debugging | `research-engineer` (+ `run-experiment` / `monitor-experiment` for host launches) |
| Scientific interpretation of raw evidence, anomaly discovery, statistics | `experiment-diagnosis` · `statistical-analysis` |
| Material claim/numeric/citation conflicts, figures, or manuscript prose | `integrity-audit` · `scientific-visualization` · `paper-write` · `paper-compile` |
| Durable cross-project synthesis & Research Taste | `research-memory` |

Within the approved search space, adapt task-owned implementations, queries and delegated choices to evidence. Propose rather than apply scientific changes outside it. Never act as the experiment’s Scientist. Persistent changes to shared skills, global prompts or cross-project defaults require separate maintenance authorization.

## Resolve The Run Contract Once

Reuse the user's request, existing project docs (`AGENTS.md`, `CURRENT.md`, `PROJECT_GUIDE.md`), and verified host resources. Resolve only missing execution-critical decisions once; do not re-ask at every candidate:

1. **Objective & deliverables**: scientific question, acceptance conditions, hard constraints.
2. **Edit & protection boundaries**: editable research surface, protected inputs/evaluators, authorized tool/data transfers.
3. **Starting point & protocol**: usable baseline (a missing empirical baseline need not block hypothesis or implementation preparation), evaluation protocol, canonical evidence paths.
4. **Finite allowance & timeouts**: max attempts, elapsed wall-clock or GPU/NPU-hour budget, per-run timeout (a per-command timeout alone does not bound a campaign). State which numbers are measured, estimated, or unknown.
5. **Stopping & escalation conditions**: success criteria, negative/unresolved stop criteria, and what requires user escalation.

If data, commands, access or allowance are missing, verify what you can and continue independent authorized work. Block only dependent actions and name the exact missing input. A pause or stop supersedes prior authority until explicitly lifted.

## Feedback-Driven Loop (Jumps Allowed)

1. **Orient**: inspect current objective, best verified baseline/candidate, evidence versions, live host capacity, and remaining allowance. Jump directly to the relevant owner if data or code already exists.
2. **Propose**: state the exact mechanism or assumption changed and the discriminating observation that separates it from competing explanations. Prefer high-information tests over trivial tweaks.
3. **Prepare**: connect hypothesis to a fair comparison (`experiment-plan`), implement/reproduce cleanly (`research-engineer`), run fast sanity checks first, and isolate candidate edits from the verified baseline.
4. **Run**: execute through the authorized local or remote route. Starting a command is not completion; a zero exit code alone does not establish a valid measurement.
5. **Interpret**: inspect raw logs and metrics (`experiment-diagnosis`). Separate **environment/infrastructure failure**, **implementation bug**, **invalid comparison**, **valid negative result**, and **inconclusive measurement**. Never refute a hypothesis from a broken implementation, and never hide a valid negative result.
6. **Select**: where delegated, choose `keep`, `discard`, `branch`, `repair`, or `stop` against the frozen comparison contract. Judge scientific value separately from baseline replacement: an informative negative result can guide the next step or serve as a valid research conclusion without beating the incumbent metric.
7. **Continue or Close**: continue while informative steps and budget remain; otherwise close cleanly with the best supported result (or validated negative/unresolved outcome), decision-changing observations, canonical artifact paths, observed costs, and remaining uncertainty.

Keep evaluation criteria stable while comparing candidates. Changing the evaluator or objective requires explicit approval and starts a new comparison contract (record why and rerun affected baselines only if authorized) — never silently compare numbers across changed conditions or reset the user's campaign allowance by creating a new directory.

## Escape Unproductive Loops (Progress Test + Stall Counter)

- **Progress Test**: every continuation must add a relevant observation, test a distinct prediction, fix a concrete execution defect, or update a justified assumption. Rephrased hypotheses, repeated critiques, or churning owners are not progress.
- **Combined Stall Signal**: where permitted, pair the Progress Test with `projects/_shared/tools/iteration_log.py` (`stale_count >= 2` → structural re-examination of assumptions/measurements/mechanisms; `>= 4` → escalate for human judgment). Treat stall counts as **diagnostic prompts**, never as automatic proof that a scientific direction has no value.
- Stop a branch that repeats the same failure without new information; do not cling to sunk cost, and do not water down an ambitious research question into a trivial claim merely to report a "win".

## Local Sequential Experiment Helper (`scripts/research_loop.py` + `scripts/campaign_budget.py`)

Prefer the project’s native mechanism. Skip both lock-based helpers entirely for projects with lock-free protocols. Use `scripts/research_loop.py` only for compatible local **foreground** commands that await all workers and benefit from bounded execution, immutable inputs, managed rollback and crash recovery. For detached or remote jobs use [`remote-resumable-runs.md`](remote-resumable-runs.md).

### Core Capabilities & Commands

- **Immutable input binding & preflight**: hashes declared `evaluator_files`, `data_files`, optional `protected_files`, and opt-in `environment` (`variables`, `packages`) before and after execution; literal dependency preflight flags undeclared local Python imports or read files.
- **Shared multi-branch budget lock (`campaign_budget.py`)**: OS-locked shared JSON record serializing attempt & second reservations across concurrent branches or corrected contracts (never resets allowance across branches).
- **Task-set identity**: `evaluation` binds a split role and ID to the bytes of the declared task files. An attached shared campaign tracks use of identical final content across its branches; renaming the same bytes does not make them new. Different bytes do **not** prove sample or group independence (for example, reordered rows). Check project-specific sample/group IDs, near-duplicates, provenance and leakage paths before claiming held-out validity.
- **Managed-file rollback & safe recovery**: `decide --action keep|discard` promotes only eligible candidates (respecting `min_delta`, optional `metric_guards`, and `tie_breaker`) or restores **only** helper-managed `editable_files` without repo-wide resets; `recover` / `recover-reservation` reconcile interrupted runs without replaying commands.
- **Targeted recall without bloating context**: `note --category <environment_error|implementation_error|invalid_comparison|negative_result|supports_prediction|inconclusive>` and `context --query "<term>"` retrieve compact evidence-anchored history from append-only `events.jsonl`.

```bash
# Optional shared campaign allowance across multiple branches/contracts:
python3 <skill>/scripts/research_loop.py campaign-init \
  --project . --record <project-campaign-dir>/campaign-budget.json \
  --id <campaign-id> --max-attempts 8 --max-seconds 600

# Single comparison contract lifecycle:
python3 <skill>/scripts/research_loop.py init --project . --workdir <run-dir> --contract <contract.json>
python3 <skill>/scripts/research_loop.py run --workdir <run-dir> --id baseline
python3 <skill>/scripts/research_loop.py run --workdir <run-dir> --id cand-1 --hypothesis "<prediction>"
python3 <skill>/scripts/research_loop.py decide --workdir <run-dir> --id cand-1 --action keep|discard --reason "<evidence>"
python3 <skill>/scripts/research_loop.py replicate --workdir <run-dir> --id baseline-rep --of best --reason "<why>"
python3 <skill>/scripts/research_loop.py note --workdir <run-dir> --id cand-1 --category negative_result --finding "<lesson>" --next-action "<what to test or stop>" --evidence attempts/cand-1/metrics.json
python3 <skill>/scripts/research_loop.py context --workdir <run-dir> --query "<mechanism>" --limit 3
python3 <skill>/scripts/research_loop.py recover --workdir <run-dir> --id <interrupted-id> --confirm-stopped --reason "<checks>"
```

Keep work directories inside the target project's established output/experiment owner (never write project artifacts into the `ResearchWorld` umbrella root).

### Recovery Discipline

After any interruption, compaction, or session handoff: inspect `status` and real host processes/artifacts before repeating work. Default local `status` checks the frozen protocol, comparison anchors and raw metrics behind reported final/replication results; `--fast` skips current verification. Never silently mark an unknown run as failed, never rerun a completed ID blindly, and never claim background continuation without real live job evidence.
