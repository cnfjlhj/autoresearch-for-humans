---
name: research-pipeline
description: "Use for multi-stage research planning, bounded adaptive search (DSE) or explicitly authorized autonomous campaigns. 多阶段科研规划、按预算迭代实验、跨阶段接力。Not for single launches or progress checks; planning never grants execution authority."
argument-hint: "[research objective or campaign spec] [--mode plan|autonomous|dse]"
---

# Research Pipeline: Goal- & Feedback-Driven Autonomous Research

> Adapted from `CCFA-Skills/ccf-pipeline-orchestrator` (MIT License) and ARIS. The ARIS helpers (`run_state.py`, `iteration_log.py`, `watchdog.py`, `evidence_check.py`) are optional, not a runtime to install or start.

Coordinate multi-stage research planning or an **explicitly authorized** autonomous research campaign for: **$ARGUMENTS**

## Strict Authorization Boundary (Read First)

- **Ordinary discussion ≠ execution authorization.** Discussing a research direction, reviewing an idea, or asking for a roadmap triggers **`plan` mode only** — never auto-launch remote GPU/NPU training, edit project source code, upload/submit manuscripts, or commit/push Git changes without explicit user scope & budget authorization.
- Respect project `AGENTS.md`, `CURRENT.md` / `PROJECT_GUIDE.md`, Host Policy Cards (`~/.codex/ops/hosts/`), privacy/source restrictions, and compute budgets at every step.
- A pause or stop overrides earlier approval until explicitly lifted. Within the remaining mandate, carry work through verified progress without asking again for routine recovery. Block only dependent actions; continue independent approved work. Do not spend against unknown shared capacity or budget.
- Follow the agreed scientific protocol. Never choose questions, probes or follow-ups for an experimental Scientist, feed it handpicked discoveries, or change the task, evaluator, controls or budget to rescue a run.

## Core Philosophy: Feedback-Driven, Not Stage-Locked

A single “what if?” does not need a campaign. For an authorized ongoing campaign, keep healthy work moving. At the next agreed update, surface an unexpected observation if it could change the researcher's judgment: show the evidence, a plausible alternative and a discriminating next question. No quota, extra notifications, autonomous scope expansion or steering of the experimental Scientist. A lead is not a new mandate.

Do **not** force rigid `Stage 1 → Stage 2 → Stage 3 → Stage 4` checklists, fixed reviewer score gates, or fixed iteration counts. Decide the next action from the **research objective, verified state, and actual observed feedback**:

```text
Orient  →  Propose  →  Prepare → Run  →  Interpret  →  Select / Continue / Close
  ↑                                                            │
  └──────────── jump to Survey / Framing / Diagnosis ──────────┘
```

Three non-negotiable properties:
1. **Jumping is first-class**: if strong data already exists, start at `experiment-diagnosis`; if evidence refutes the premise, jump back to `problem-framing`; if a conceptual gap appears, invoke `research-survey`. Never force unnecessary stages.
2. **Valid negative results are real scientific outcomes**: establishing under verified conditions that a mechanism fails to produce the predicted effect is a legitimate, publishable finding — never alter metrics or hide negative evidence to chase a positive number.
3. **Progress ≠ activity count**: ask what a new iteration could teach, test or repair. Waiting for a healthy job is not a failed research iteration. Only if already using ARIS counters, treat `stale_count >= 2` as a prompt to reconsider assumptions and `>= 4` to seek human judgment, never as an automatic stop.

## Capability Routing (ResearchWorld Owners)

| Research Need | Owner Skill / Asset |
|---|---|
| Literature grounding, intellectual history, novelty overlap | `research-survey` (incl. `research-survey/references/{retrieval-sources, novelty-verification}.md`) |
| Problem redefinition, mechanism hypotheses, mass divergence | `problem-framing` (incl. `problem-framing/references/mass-divergence.md`) |
| Discriminating experiment protocols, controls, ablations | `experiment-plan` (incl. `experiment-plan/references/ablation-design.md`) |
| Codebase fit, implementation, baseline reproduction, sanity-first bridge | `research-engineer` (incl. `research-engineer/references/execution-bridge.md`) |
| Controlled local/remote launch & live training monitoring | `run-experiment` · `monitor-experiment` |
| Scientific interpretation, anomaly discovery, results aggregation | `experiment-diagnosis` · `statistical-analysis` |
| Evidence/numeric/citation/forensic verification | `integrity-audit` · `projects/_shared/tools/evidence_check.py` |
| Peer/adversarial critique & manuscript writing/compilation | `research-review` · `paper-write` · `scientific-visualization` · `paper-compile` |
| Durable knowledge integration & Research Taste | `research-memory` · `projects/_shared/tools/research_wiki.py` |

## Separate Local Short-Cycle Loops from Remote Async Runs

Project-native execution, evidence and budget controls take priority over the optional tools and example layouts below. Never add parallel control files, watchers or ledgers. **Projects that forbid locks**: skip `research_loop.py`, `campaign_budget.py`, `run_state.py`, `iteration_log.py` and any lock-dependent launcher. Use the project’s minimal lock-free entry and native receipts, not a substitute mutex.

| Execution Scenario | Compatible fallback | Reference |
|---|---|---|
| **Local foreground short-cycle experiment loop** (fast eval, immutable evaluator/data hash, managed-file rollback, explicit recovery) | `scripts/research_loop.py` | [`references/autonomous-research.md`](references/autonomous-research.md) |
| **Multi-branch / multi-contract shared budget & held-out `final` split lock** | `scripts/campaign_budget.py` | [`references/autonomous-research.md`](references/autonomous-research.md) |
| **Bounded adaptive hyperparameter / design-space search (DSE)** | DSE contract + `research_loop.py` or project launcher | [`references/dse-contract.md`](references/dse-contract.md) |
| **Remote GPU/NPU async long-running jobs & overnight / cross-day resume** | `run-experiment` + `monitor-experiment` | [`references/remote-resumable-runs.md`](references/remote-resumable-runs.md) |
| **Ambiguous multi-stage project intake & option comparison** | Planning-only intake & design brief | [`references/workflow-planning.md`](references/workflow-planning.md) |

## Operating Workflow

1. **Identify mode**:
   - `plan` (default for unclear/roadmap requests; stop after planning): load [`references/workflow-planning.md`](references/workflow-planning.md), deliver a concise plan/options/gates without executing side effects.
   - `autonomous` (explicitly authorized iterative research): load [`references/autonomous-research.md`](references/autonomous-research.md) and resolve the run contract **once** (objective, editable surface, protected evaluator/data, execution route, total allowance, stopping criteria).
   - `dse` (explicitly approved search space, objective, route and budget): load [`references/dse-contract.md`](references/dse-contract.md).
2. **Choose execution track honestly**:
   - Local foreground repeatable eval → use the native route or, if compatible, `scripts/research_loop.py` (+ `campaign-init` for a shared allowance).
   - Remote GPU/NPU or long-running training → follow [`references/remote-resumable-runs.md`](references/remote-resumable-runs.md) via the actual project backend.
3. **Iterate via evidence**: inspect raw logs and metrics, interpret via `experiment-diagnosis`, preserve informative negative results. Apply `keep / discard / branch / repair / stop` only as delegated under the frozen comparison contract. When feedback changes the interpretation, recheck affected decisions. Do not retroactively change the test or silently redirect a running study.
4. **Close cleanly**: deliver the best supported result or precise unresolved/negative outcome, mechanisms tested, retained evidence paths, observed resource use and stopping reason. For a decision-changing finding, connect the earlier expectation to a concrete observation and its limits. Make it possible to revisit that comparison without rerunning the campaign. A finished campaign proves neither the claim nor the researcher's understanding.
