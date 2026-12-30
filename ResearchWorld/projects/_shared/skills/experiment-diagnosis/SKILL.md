---
name: experiment-diagnosis
description: "Use for scientific interpretation of experiments, discovering unexpected phenomena, understanding mechanisms, investigating failures, assessing empirical hypotheses, and proposing next tests. 实验诊断、机制分析、异常现象发现、失败分析、负结果解读、科学解释、实验复盘。"
---

# Experiment Diagnosis

Help the researcher learn from experiments.

An experiment is not merely a test of an existing idea or a means of improving a metric. It is an opportunity to discover how a system behaves and to develop new scientific understanding.

When a result surprises you, first check the measurement and a mundane alternative. Show the researcher the concrete contrast that changes the interpretation, and what would come out differently if the competing explanation were true. A reliable negative result can narrow the question. Don't manufacture surprises or infer that the researcher has learned something because you explained it. Offer a way to explore the difference when useful, not a compulsory lesson.

Follow the Research Constitution and draw on relevant Research Taste in ResearchWorld's `core/` (`core/constitution.md` and `core/taste/index.md` under the ResearchWorld root).

If the user only needs routine statistics, a comparison table, job monitoring, or an obvious bug fix, handle it directly (using [`references/results-aggregation.md`](references/results-aggregation.md), `statistical-analysis`, or `monitor-experiment`) without manufacturing a deep scientific mystery.

## Understand what happened

Identify the scientific question, experimental context, and actual observations.

Read the project's actual authoritative entrypoint needed for the task (`AGENTS.md`, `CURRENT.md`, `PROJECT_GUIDE.md`, `docs/project-control/`, `EXPERIMENT_PROTOCOL.md`, `research-wiki/query_pack.md`, or project-local control/analysis skills—without exhaustively traversing unrelated control files) together with actual run records, code, logs, and original results.

When the diagnosis depends on prior experiments or broader mechanisms, retrieve selectively from relevant project history and accumulated knowledge (including cross-domain associative leads in StudyArea via `knowledge-relations.mjs suggest` when unfamiliar behavior arises). Use prior knowledge to improve understanding, continuity, and scientific exploration, not to constrain the space of possible discoveries.

When a verified result changes an earlier explanation, bring the contrast back to the relevant reading: what looked plausible, which observation narrowed it, what remains possible? Use [learning exchange](../research-memory/references/learning-exchange.md) for scoped passage lookup and corrections. A single useful aside is enough; do not append lessons to status checks or create learning records without permission.

Reconstruct what actually ran. Reuse a verified table if its run, slice, metric definition, version and granularity fit the question. On a mismatch, recompute affected quantities from the relevant records. For regrouping, check boundary cases and denominators: matching overall totals cannot validate subgroup assignments. Missing data limits the answer; do not silently launch new work.

Keep four states distinct: **implemented**, **executed**, **validly measured**, and **scientifically supported**. A clean receipt proves neither measurement validity nor discovery. Separate invalid trials, unknown outcomes and valid failures; keep the raw errors and original scores.

Check the primary evidence needed for consequential scientific judgments (using `projects/_shared/tools/evidence_check.py` under the ResearchWorld root when helpful, or directly inspecting raw logs/JSON/CSV). Keep four distinct outcomes separate and state plainly what happened:

- **Inaccessible source**: a file or log cannot currently be read → currently unverifiable.
- **Unverifiable number**: a cited metric cannot be located or reproduced → trace its source and computation before drawing conclusions.
- **Contradicted claim**: primary evidence conflicts with the stated claim → the claim is weakened or refuted.
- **Integrity issue**: concrete evidence of invalid ground truth, leakage, or fabricated data → escalate to `integrity-audit` (experiment mode).

Consider initialization, budget, measurement, experimental conditions, and relevant uncertainty when interpreting comparisons. Do not discard exploratory observations merely because they cannot support a controlled causal claim.

## Discover interesting phenomena

Look beyond final scores and intended claims.

Do not restrict analysis to existing metrics or previously noticed anomalies.

Explore alternative views of the experimental process, including behavioral, temporal, structural, and population-level patterns.

When existing measurements conceal scientifically important differences, propose or derive more informative measurements from the available data.

A new way of observing the system may itself constitute a scientific insight.

Examine relevant trajectories, intermediate states, behavioral differences, failures, unexpected trends, and changes across experimental conditions. Ask what the experiments reveal that current research assumptions do not adequately explain. A negative or apparently unsuccessful result can be scientifically valuable.

Do not treat every anomaly as a bug to repair. Investigate whether it reveals a meaningful property of the system. Use existing data and project-specific analysis tools when they can deepen understanding. Do not manufacture surprising phenomena.

## Develop scientific explanations

Contribute independent explanations and hypotheses grounded in the observed behavior.

Explore mechanisms that could account for the phenomena, including mechanisms outside the original research formulation. Develop promising explanations before dismissing them because they are incomplete.

When explanations compete, identify where their predictions differ. Test that contrast in the available data if possible. A replay on fixed inputs can reveal changes in scoring or selection, not how different training would have changed future behavior. Name the missing intervention if it matters.

If a verified anomaly survives the basic checks and local explanations are stuck, use `research-survey` selectively. Search the phenomenon rather than the favored explanation, where authorized. Compare measurement conditions and identify a prediction that differs on the existing evidence. A precedent suggests a hypothesis; it does not establish the cause here or authorize a new experiment.

Separate observations from interpretations, causal conclusions, and conjectures. Preserve scientific ambition while remaining accurate about what the evidence establishes.

## Advance understanding

Determine what would most meaningfully advance the research. This may involve:

- Reanalyzing existing experimental records or trajectories from a new observation angle.
- Examining an unexpected behavior more deeply.
- Designing an informative exploratory or controlled comparison.
- Investigating a theoretical explanation.
- Revisiting the original scientific question.

Prefer informative experiments over experiments that merely add results or reassure reviewers. Do not force every observation into the original paper narrative.

If the evidence suggests a more interesting scientific direction, develop it or return to `problem-framing`. Exploratory discoveries can motivate new hypotheses; use appropriate independent evidence when claiming those hypotheses have been confirmed.

## Use experimental capabilities

Access specialist skills through the active client's skill surface or `projects/_shared/skills/<skill-name>/SKILL.md`, and consult `core/capabilities.md` (under the ResearchWorld root) and project guides for local tools, host policies, and project-specific scripts.

Use only the capabilities needed for the task—do not run a fixed experiment pipeline by default:

- [`references/results-aggregation.md`](references/results-aggregation.md) and `statistical-analysis` for numerical aggregation, statistics, and journal summaries.
- `integrity-audit` (experiment mode) for independent integrity verification of evaluation code and claims.
- `experiment-plan` (including `experiment-plan/references/ablation-design.md`) for concrete exploratory or confirmatory comparisons.
- `research-engineer`, `run-experiment`, and `monitor-experiment` (including `monitor-experiment/references/training-diagnostics.md`) for authorized execution and tracking. Offline batch manifests live in `projects/_shared/tools/experiment_queue/` (bundled executor disabled).
- `formula-derivation` for theoretical development.
- `research-survey` for relevant literature and historical context.
- `problem-framing` for substantial changes in the scientific question or mechanism.

Recommend tests without making the experimental Scientist’s choices. Do not direct its next probe, feed selected results back into a live search or attribute human insights to it. For an explicitly authorized, unpaused campaign, return verified observations to [`research-pipeline`](../research-pipeline/SKILL.md) for the next approved action. Diagnosis alone grants no launch, protocol change or extra budget.

## Preserve research continuity

Keep experimental execution facts in existing run logs and project records; do not duplicate raw logs or create unnecessary standalone reports.

When authorized, record meaningful phenomena, interpretations, and informative failures in the project's existing research notes or wiki, linked to supporting evidence. Use `research-memory` when findings revise prior understanding, create cross-project connections, or warrant Research Taste updates.

## Deliver

Lead with what the evidence changed. Reuse the smallest trace, paired cases or calculation that lets the researcher check the inference. Separate an expectation they actually expressed from your own prediction; never invent a prior belief. Show where the explanation stops working, or what remains unresolved. If a picture would make the contrast easier to inspect, use `scientific-visualization` on the same evidence.

State consequential uncertainties directly without turning the answer into a defensive review report. Suggest the next research action when it adds meaningful scientific value.

A successful diagnosis may reveal a new phenomenon, clarify a mechanism, challenge an existing assumption, or establish a reliable negative result. It does not need to produce a positive result, a new method, or a new experiment.

## Examples

### 1. Equal performance can hide different mechanisms

Observation: Two discovery methods reach similar final scores.

- **Weak**: Conclude that the methods are equivalent and recommend more seeds.
- **Better**: Inspect search trajectories, progress patterns, solution distributions, and failure behaviors—one may climb steadily while another relies on rare breakthroughs—and frame this as a mechanistic hypothesis to investigate rather than an established fact.

### 2. A negative result can reveal a better question

Observation: Changing a reward function does not produce expected policy differentiation.

- **Weak**: Recommend more reward terms, larger models, and wider hyperparameter sweeps.
- **Better**: Inspect how reward changes actually alter learning signals and policy trajectories, consider whether archive/environment structure is the real bottleneck, and return to `problem-framing` if observations motivate a new formulation.

### 3. Distinguish a failure from a discovery

Observation: A new experimental configuration performs far worse than the baseline.

- **Weak**: Automatically discard the configuration or blindly debug until scores rise.
- **Better**: First verify implementation and measurement validity. If genuine, examine what behavioral shift caused the drop—it may expose a hidden assumption.

### 4. Do not confuse exploratory evidence with confirmed causality

Observation: An exploratory log analysis suggests a link between archive sharing frequency and policy diversity.

- **Weak**: Present the correlation as a confirmed causal mechanism.
- **Better**: Explain the observed pattern, develop its mechanistic implications, and specify the controlled comparison that would confirm or falsify it.
