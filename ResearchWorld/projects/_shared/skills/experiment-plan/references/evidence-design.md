# Evidence Design

Adapted from CCFA-Skills (`ccf-experiment-designer/references/evidence-design.md`, MIT License, Copyright (c) 2026 Chaoyue Li) for ResearchWorld.

Use this reference to design scientifically discriminating evidence packages, baselines, ablations, benchmarks, and controlled autonomous-research protocols without fabricating results.

## Evidence Principle

Start from the scientific question and competing explanations, then choose the observation that can separate them. Keep the intended capability distinct from its convenient metric: a score can improve through a shortcut while the target failure persists. A diagnostic, counterexample, scaling relation, or controlled comparison may be more informative than another module ablation. Keep observed results strictly separate from planned discriminators.

Each experiment should resolve a meaningful question, such as:

- Does the mechanism or method address the stated scientific problem?
- Why does the mechanism work (or fail)?
- Is the comparison fair, current, and matched in relevant resources?
- Does the behavior generalize across conditions, scales, or environments?
- What fails, when, and why (when grounded in observations or a plausible mechanism)?
- Can the observation be reproduced and audited from primary artifacts?

## Domain Evidence Reference (On-Demand, Never Compulsory)

These are candidate evidence forms for mature studies—select only what the actual contribution, scientific claim, or verified venue rule calls for. A venue label alone never justifies padding an experiment list.

- **AI / ML**: Strong close baselines, simple sanity baselines, mechanism isolations, stochasticity/uncertainty matched to actual variance (not an arbitrary seed count), compute/rollout budget accounting, hyperparameters, robustness, scaling, and behavioral diagnostics.
- **CV / Multimodal / Graphics**: Visual comparisons, qualitative failure cases, per-category or hard-case analysis, fair image/video settings, and perceptual/human evaluation when relevant.
- **NLP**: Data quality, annotation agreement, leakage checks, automatic vs human evaluation validity, error taxonomy, and task assumptions.
- **Systems / Networks / Architecture / Storage**: Real bottleneck identification, end-to-end results, microbenchmarks, sensitivity, overhead, workload variation, and operational boundaries.
- **SE / PL / Formal Methods**: Tool benchmarks, real programs/theorems, formal statements, soundness/completeness/certification tradeoffs, threats to validity, and verification budgets.
- **Security / Crypto**: Threat model, attacker capabilities, adaptive attacks, bypass tests, formal/empirical guarantees, false positives/negatives, and disclosure boundaries.
- **Theory**: Formal model, theorem statement, proof roadmap, illuminating examples/counterexamples, tightness/lower-upper bound relationships, and assumptions vs barriers.

## Baseline Matrix

Use the relevant fields for comparative studies (non-comparative or purely exploratory studies do not require a baseline matrix):

```text
Baseline:
Why included:
Source / citation needed:
Implementation source & version:
Fairness constraints (budget, data, evaluator, tuning):
Expected measurement:
Executable now? yes / no / unknown
If missing, reason & scope impact:
```

Candidate baseline roles:

- Closest prior method addressing the same mechanism or bottleneck.
- Current strong method under matched resource conditions.
- Simple sanity baseline (random, heuristic, unmodified base, or classical method).
- Ablated or simplified variant of the proposed mechanism.
- Oracle or upper-bound reference when it clarifies headroom.

## Mechanism-Centered Ablation Logic

Each ablation or controlled intervention should test a specific mechanism or rule out a concrete confound (for deep multi-component interaction or sensitivity plans, consult `references/ablation-design.md`):

```text
Component, assumption, or confound:
Why it matters:
Removal, replacement, or controlled variation:
Observation or measurement:
How competing outcomes change the explanation or next decision:
```

Useful interventions:

- Remove a hypothesized component.
- Replace a specialized component with a simpler fixed, random, or generic alternative.
- Match compute, rollouts, parameter count, or search breadth to rule out resource confounds.
- Vary a key condition, data scale, horizon, or environment structure when it separates competing predictions.
- Test specific hard or failure regimes grounded in observations or a plausible mechanism.
- Analyze compute, memory, latency, or evaluation tax when efficiency or feasibility is material.

## Benchmark or Dataset Design

When the research constructs a new benchmark, task suite, or evaluation protocol:

```text
Task & capability definition:
Data / problem source:
Annotation, synthesis, or verification process:
Splits & independence boundaries:
Metrics & what shortcuts they could hide:
Baseline suite:
Leakage & contamination checks:
Difficulty, diversity, and coverage:
Human or expert validation:
License, privacy, and ethics:
Maintenance & versioning plan:
```

Evaluate benchmark contributions as measurement instruments, not merely as method papers. Do not penalize a benchmark study for lacking a novel training method, and do not invent adoption claims.

## Minimum Sufficient Evidence vs Information Value

- **For exploratory studies**: prioritize **scientific information value per unit cost**—what is the smallest controlled observation or reanalysis of existing trajectories that teaches us something genuinely new?
- **For confirmatory or paper-facing claims**: select the smallest sufficient package that genuinely establishes the stated claim:
  1. Fair comparison against credible close and strong baselines (when making comparative claims).
  2. Mechanism evidence (ablation, controlled intervention, diagnostic, or proof) when the claim depends on why the effect occurs.
  3. Generalization, robustness, or failure boundary analysis when material to the claimed scope.
  4. Reproducibility details (exact versions, budgets, splits, and seeds/randomization).

State what question or decision each proposed test resolves, why existing data cannot answer it, and how materially different outcomes change the interpretation or next action. Keep proposed mechanisms, planned comparisons, and completed findings strictly distinct; never substitute an unexecuted full-method comparison with a simplified dev smoke check (while recognizing that a rigorously defined small-scale controlled study can answer its own scoped scientific question).

## Scientific Protocols for Autonomous Research Loops

When designing the next comparison inside an explicitly authorized autonomous research loop (coordinated by `research-pipeline` or an equivalent project controller), specify only what the next run actually requires:

| Item | Required meaning |
| --- | --- |
| **Scientific question** | Competing explanations and the observation that separates them (a candidate is a hypothesis, not an expected victory). |
| **Comparison** | Baseline and candidate versions, controlled inputs/resources, metric meaning and direction, material constraints, and uncertainty/repeats when they affect the decision. |
| **Executable specification** | Scientific conditions paired with verified commands/args, working directory, environment, split, randomization, output paths, and resource estimate (from existing evidence or engineering inspection). Missing commands/data are explicit dependencies, never excuses to invent results. |
| **Evidence location** | Exact paths where raw measurements, resolved configs, logs, and failures will be recorded. |
| **Budget and stop rules** | Per-run allowance, stopping criteria, and cumulative consumption including failed runs, retries, and evaluation cost. |

Keep evaluation definitions separate from editable candidate methods and search strategies. Use development feedback for candidate selection and preserve independent evaluation material when available—once final evaluation feedback informs optimization, it is no longer an unseen check. If an evaluator or split is demonstrably flawed, fix and version it, then re-run affected baselines and candidates under the same version; never weaken a criterion because a candidate failed it.

Substantive interpretation of completed results and unexpected phenomena belongs to `experiment-diagnosis`; implementation and training-path debugging belong to research engineering.
