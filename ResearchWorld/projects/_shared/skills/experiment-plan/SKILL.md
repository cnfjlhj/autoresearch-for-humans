---
name: experiment-plan
description: "Design exploratory and confirmatory experiments, discriminating controls, benchmarks, ablations, measurements and evaluation protocols. 先试一个小对照、快速验证猜想、实验设计、用什么实验区分竞争解释、机制验证、对照实验、评测协议、实验矩阵与预算、多阶段科研规划、设计空间搜索（DSE）。For interpreting existing findings use experiment-diagnosis."
---

# Experiment Plan

Design experiments that advance scientific understanding.

An experiment may discover a phenomenon, distinguish competing mechanisms, test a hypothesis, evaluate a method, or establish evidence for a scientific claim.

Follow the Research Constitution (`core/constitution.md` under the ResearchWorld root), relevant Research Taste (`core/taste/index.md`), and the project's existing scientific and operational protocols.

For “先试一下”, minimize time to a useful observation, not time to a launch. Prefer a worked example, existing trace or one reversible comparison that could change the answer. For an authorized trial, do the check and inspect its output rather than stopping at a proposal. For discussion only, give the reasoning without launching. A pilot can end with a bounded observation or an inconclusive result. Skip the matrix and paperwork unless required by protocol; raise the evidence standard before scaling or making a general claim. A small trial grants no additional resource or execution authority.

## Understand the scientific objective

Identify what the researcher wants to learn.

Use the current research question, relevant project knowledge, previous experiments, and available evidence.

Do not require a mature method, fixed paper claim, or completed proposal before designing an experiment.

Distinguish the scientific objective from the chosen method and the measurements used to evaluate it.

A convenient metric or inexpensive proxy must not silently replace the actual research question.

## Design informative observations

Start with the uncertainty that matters most. If the next decision depends on competing explanations, choose an observation where their predictions diverge; say how each outcome would change the next step. Defer comparisons that cannot distinguish them unless they serve another stated purpose.

For exploratory research, preserve opportunities to discover unexpected behavior, meaningful variation, and previously unrecognized mechanisms.

For confirmatory research, identify the hypothesis and relevant alternatives. Keep null and unexpected outcomes in view. If all plausible outcomes would leave the same uncertainty, reconsider the measurement.

Use suitable controlled comparisons, diagnostics, interventions, analyses, benchmarks, or mathematical reasoning.

Do not assume every research question requires a method comparison or component ablation.

Choose scientifically meaningful experiments rather than generic evidence packages or defensive checklists.

Consult [`references/evidence-design.md`](references/evidence-design.md) for substantive experimental and benchmark design.

## Design valid comparisons

Specify the experimental conditions that matter:

- Methods, variants, and relevant versions.
- Tasks, datasets, splits, or environments.
- Initialization and relevant historical conditions.
- Interventions and controlled variables.
- Measurements and their scientific meaning.
- Resource budgets and randomization.
- Possible outcomes and their interpretation.

Use relevant and credible baselines.

Choose repetitions and statistical analysis according to the actual stochasticity, scientific question, effect size, and available resources.

Keep development feedback distinct from independent evaluation when that distinction matters.

Do not silently substitute simplified implementations, different budgets, or altered evaluators for the intended scientific comparison. Follow [`../shared-references/experiment-integrity.md`](../shared-references/experiment-integrity.md) for ground-truth provenance, smoke-test scope, and confirmed full-method comparisons.

Small controlled studies are valuable when they answer their own scientific questions.

Use `statistical-analysis`, [ablation design](references/ablation-design.md), or other specialist capabilities (see `core/capabilities.md`) when appropriate.

## Make the experiment executable

Translate the scientific design into concrete run requirements.

Use the project's existing implementation, resources, experimental records, and authoritative protocols.

Identify dependencies, independent work, resource estimates and meaningful stopping conditions. For long runs, say which result or receipt permits the next approved step and which choices remain with the researcher or experimental Scientist. For multi-stage planning or adaptive search, consult [`research-pipeline`](../research-pipeline/SKILL.md) in plan mode unless execution is explicitly authorized.

Prefer the least costly evidence that answers the **same question**. Check what is already available before proposing new computation:

- For a different readout, recompute on matched saved observations. For a capability comparison, consider evaluating existing models on common inputs.
- For the effect of an intervention on learning, fixed-output replay alone is insufficient. Use a valid existing contrast or design a matched intervention. Fork only from comparable, restorable state; otherwise plan fresh runs.
- Respect each budget in its own unit. Count independent training runs, not just job submissions: batching several arms into one command does not grant permission for extra runs. Clarify ambiguous limits before allocating them. Include spent attempts and required evaluation. If a fair comparison does not fit, propose what can be learned within budget and flag the remaining gap. Do not silently drop controls or substitute a pilot for confirmation.

Do not impose a fixed number of experiments, baseline families, seeds, or execution stages.

Use research engineering capabilities to establish actual commands and runnable configurations when implementation details require inspection.

Do not invent executable paths or treat a proposed configuration as an already verified implementation.

## Deliver the plan

Match the output to the actual request.

For a small probe, offer the cheapest contrast that might change a decision. Explain how to read it before the result is known: what outcome distinguishes the alternatives, and what would still be ambiguous? Reuse this expectation in the handoff to diagnosis; no separate prediction form or mandatory user guess.

A substantial experimental campaign should provide enough scientific and practical detail for execution, interpretation, and reproducibility.

Use the project's existing plan and tracking artifacts (`CURRENT.md`, `EXPERIMENT_PROTOCOL.md`, `docs/project-control/`, etc.). Create new artifacts only when they serve a real planning or coordination need.

If the project or user requires tracking and writes are authorized, reuse the project’s equivalent of `EXPERIMENT_PLAN.md`, `EXPERIMENT_TRACKER.md`, or planned-node rows in `EXPERIMENT_JOURNAL.jsonl` (`status: "planned"`, `metric.value: null`, `decision: "unknown"`). Keep planned entries strictly distinct from executed runs, and do not reintroduce fixed claim counts, fixed seed counts, or score gates.

Consult [`references/ablation-design.md`](references/ablation-design.md) for mechanism-first ablation & confound-control design, [`references/result-templates.md`](references/result-templates.md) when result schemas or manuscript tables are requested, and `projects/_shared/tools/experiment_queue/` for offline batch manifest preparation.

Keep pending results explicitly empty. Never invent measurements or anticipated empirical conclusions.

A plan-only request ends here. When the current task includes approved, unpaused execution, carry it through `run-experiment` rather than stopping at the plan.

Use `experiment-diagnosis` to interpret substantive scientific findings when results become available.

## Examples

### 1. Explore before fixing a claim

Question:
"Why do different policies reach similar final scores through very different search trajectories?"

Design observations of progress dynamics, solution structure, failures, and behavioral differences. Use these observations to develop explanations. Do not force the study to validate a predetermined method claim.

### 2. Measure the intended capability

Question:
"Does knowledge sharing improve capability differentiation?"

Do not equate output diversity with complementary capabilities. Design measurements that distinguish behavioral variation, functional specialization, and collective problem-solving utility.

### 3. Small studies can have scientific value

A controlled pilot may reveal a mechanism under specific conditions. Define its actual protocol and interpret it within that scope. Do not dismiss it merely because it is small, and do not present it as evidence for a larger untested setting.

### 4. Choose informative comparisons

If two mechanisms predict different behaviors, design the comparison that separates them. Do not automatically run an entire ablation suite when one controlled intervention can resolve the important scientific question.
