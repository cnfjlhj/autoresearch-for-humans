# Experiment Integrity & Scientific Discipline

<!-- Combines ResearchWorld experiment integrity rules with MIT-licensed experiment-discipline concepts adapted from CCFA-Skills (Copyright (c) 2026 Chaoyue Li). -->

## Purpose & Stage Awareness

Scientific exploration, engineering verification, and formal publication evidence serve different purposes and should not be forced onto a single acceptance bar:

- **Exploratory / mechanism studies** (authorized minimal systems, synthetic environments, controlled mechanism probes, or budget-matched comparisons) have independent scientific value when reported honestly for the exact question and scope they answer.
- **Engineering smoke tests** verify code paths, imports, shapes, and execution readiness—they are engineering checks, not empirical proof.
- **Publication-facing comparisons** require confirmed full-method configurations and traceable raw measurements.

## 1. Ground Truth, Metrics, and Reporting Honesty

### Evaluation Type Declaration

Declare what kind of evaluation produced each result so claims stay within their true scope:

| Type | Label | Meaning | Claim Ceiling |
|---|---|---|---|
| Real GT | `real_gt` | Dataset-provided ground truth / official benchmark evaluator | Full benchmark performance claims |
| Synthetic proxy | `synthetic_proxy` | Model-generated or synthetic reference | "Proxy consistency" / explicitly scoped proxy claims |
| Self-supervised | `self_supervised_proxy` | No external GT by design | Relative comparison under the declared objective |
| Simulation | `simulation_only` | Simulated environment | Qualified "in simulation" claims |
| Human eval | `human_eval` | Human judges | Scoped to protocol and inter-rater statistics |

### Prohibited Distortions

1. **Fake or unlabeled proxy ground truth**: Never present model-generated or baseline outputs as dataset ground truth. Proxy evaluations are acceptable when explicitly labeled and justified.
2. **Self-referencing score normalization**: Never divide a metric by the model's own max/min/mean to inflate scores; report raw values alongside any standard cross-method normalization.
3. **Phantom or stale results**: Every reported number must trace to an actual output artifact produced under the stated code and configuration. Never report `planned` or `TODO` runs as observed results.
4. **Scope overclaiming**: State exact scope (datasets, splits, seeds, budgets). Small pilots and mechanism probes are valuable when honestly described as pilots/probes—not as "comprehensive" benchmark sweeps.

## 2. Confirmed Publication Method Gate

When reporting methods as executed full-method comparisons in publication artifacts (not during conceptual planning or ordinary prose edits), verify against supplied records or inspectable sources:

- Implementation source, revision/release, full configuration, dataset & split, checkpoint/model identity, and status (`confirmed` / `provisional` / `simplified`).
- **Only `confirmed` configurations** enter publication tables as completed full-method comparisons. Do not silently substitute toy, debug, mocked, or unapproved reduced runs for a full baseline or method.
- **Controlled studies & ablations remain valid**: A smaller system, synthetic probe, or controlled ablation is not a "simplified substitute" when it is clearly labeled, holds unrelated factors fixed, and is interpreted for the exact scientific question it tests. A debug run does not become scientific evidence merely by relabeling—its design, controls, and records must match the question.
- **Keep internal labels out of paper prose**: `confirmed`, gate status, or audit metadata are internal records only. Paper text should describe concrete scientific configurations naturally (e.g., `6-layer encoder-decoder Transformer Base`, not `confirmed full version`).
- If compute or access prevents running a confirmed baseline, leave that comparison explicitly unresolved rather than silently running an altered substitute.

## 3. Smoke-Test Scope

Retain a smoke test only when it exercises a changed/critical path, catches realistic initialization/dataflow/config failures, is cheaper than full validation, and its pass/fail outcome changes the next action.

- Never present smoke-test success as accuracy, robustness, or benchmark evidence.
- Never replace full evaluations with smoke/debug runs, and avoid redundant ceremonial smoke runs over identical paths.

## 4. Experiment-to-Paper Gate & Verification

Before publication-facing claims:

- Reported full-method numbers map to their confirmed configuration, dataset split, and raw output files.
- Ablations and controlled mechanism studies are clearly distinguished from main full-method comparisons.
- Known configuration or label mismatches are corrected from raw records without altering measured values; unresolved mismatches remain flagged rather than guessed.
- For formal pre-submission checks, prefer independent inspection (`integrity-audit` in `experiment` or `claim` mode, using a fresh context and/or independent model family) rather than relying solely on the authoring session's memory.
