---
name: research-review
description: "Unified scientific review covering research ideas, paper scientific review, writing and presentation critique, version comparison, adversarial stress-testing, and authorized external review services. Use when evaluating research ideas, reviewing manuscripts, checking writing quality, comparing revisions, running kill-argument stress tests, or invoking external review tools."
---

# Research Review

Provide evidence-grounded scientific judgment appropriate to the object and purpose of review: **$ARGUMENTS**

## Core Posture

- **Match criteria and tone to the object of review**:
  - **Idea / Concept Review**: Focus on the **scientific value of the idea**, **most promising core worth developing**, **development potential**, **genuine scientific obstacles or open assumptions**, and **judgment confidence**. Separate *current concept quality* from *development potential*. **Do NOT default to P0/P1/P2 defect triage** or force a quota of criticisms—an insightful concept deserves a constructive, generative assessment. **Never penalize a concept-stage idea for missing experiments, results, or code** unless the user explicitly asks for an empirical/feasibility extension.
  - **Paper / Mature Evidence Review**: Rigorously examine contribution, novelty, soundness, baselines, controls, budget axes, and scope using section-by-section review and prioritized **P0 / P1 / P2** triage.
- **Verify against the source before criticizing**: Before reporting any major or P0/P1 issue, inspect the relevant manuscript passage, table, figure, appendix, and nearby qualifications. Distinguish an *absent discussion* from an *existing but insufficient explanation*.
- **Separate facts, inferences, and missing evidence**: Preserve the comparator, budget axis, and reported scope. An uncontrolled comparison or inconclusive result does not prove an exclusive alternative cause or the absence of a mechanism. When consolidating external reviews, verify each adopted P0/P1 factual premise against the reviewed manuscript—reviewer agreement alone is not evidence.
- **Judgment before scoring**: Use review criteria as qualitative lenses, not a fixed weighted objective. Do not assign predetermined weights, compute composite scores, or derive verdicts from score thresholds for new reviews. Use a criterion table when uncertainty makes it useful or the user requests it; preserve explicitly requested venue forms and frozen historical scoring contracts without reusing their weights as defaults.
- **No rigid boilerplate**: Tailor structure to the user's actual decision. Do **not** force 12-section templates, scorecards, or mandatory multi-stage pipelines when the task does not call for them.
- **Rhetorical polish serves scientific clarity**: Any writing or rhetorical refinement must hold scientific claims, uncertainty, and limitations fixed—never aim to manipulate reviewer scores or mask real weaknesses.

## Capabilities & On-Demand References

Load **only** the reference(s) needed for the current review task:

| Review Need | Reference(s) & Tools |
|---|---|
| **Idea / Concept Review**（思路靠谱吗、创新够不够、多思路比较与改判） | `references/idea-review/protocol.md`, `references/idea-review/rubric-and-calibration.md` |
| **Paper Scientific Review**（审稿、模拟顶会、逐节评审 + P0/P1/P2） | `references/paper-review/workflow.md`, `references/paper-review/rubric-and-calibration.md`, `references/paper-review/p0-p2-and-sections.md`, `references/paper-review/venue-styles.md` *(when venue specified)*, `references/paper-review/desk-checks.md` |
| **Writing & LaTeX Audit**（写作评审、段落诊断、去 AI 味、LaTeX 节奏、等价修辞优化） | `references/writing-review/rubric-and-protocol.md`, `references/writing-review/revision-and-latex.md`, `references/writing-review/anti-ai-and-rhythm.md`, `references/writing-review/rhetorical-defense.md` |
| **Version Comparison / Re-Review**（修改前后对比、复审验证） | `references/version-comparison.md` + `scripts/validate_version_comparison.py` |
| **Adversarial Stress-Test**（最强拒稿论证 / kill-argument 双线程攻防） | `references/adversarial-review.md` *(supports `KILL_ARGUMENT.md/.json` contract)* |
| **Independent Fresh-Context Review**（防污染独立专家复读） | `references/independent-expert.md` + `scripts/prepare_expert_review.py` + `../shared-references/reviewer-independence.md` |
| **External Review Services**（本地 ARD-Review 盲审 / `paperreview.ai` 外部上传） | `references/external-review.md` + `scripts/{submit_http.py, watch_review.py}` + `patches/ard-review-chat-completions.patch` |
| **Multi-Track Full-Parallel Review**（仅用户显式要求全量多轨独立并审） | `references/paper-review/full-parallel-protocol.md` |

## Independence, Privacy & External Boundaries

- **Independent review is opt-in / task-driven, not mandatory on every discussion**: Ordinary researcher–agent discussions do not require spawning an external reviewer. When an independent second opinion *is* requested or required by an enclosing pipeline, invoke the host's supported fresh-context route (or prepare a clean request via `scripts/prepare_expert_review.py`).
- **Distinguish two separate dimensions of independence**:
  1. **Context isolation** (fresh context with zero prior conclusions, draft scores, or trigger rationales—prevents contamination even within the same model family).
  2. **Model-family diversity** (cross-family vs same-family; a cross-family model that reads the lead reviewer's conclusions is **not** a blind independent read).
  Always report both accurately (`cross-family` / `same-family` / `self-check`, plus whether fresh context was used). Never silently substitute an unavailable requested model.
- **Privacy & external upload gate**: Never upload an unpublished manuscript to `paperreview.ai` or paste private manuscript text into public web queries without explicit user authorization. Keep access tokens and personal emails out of reports, logs, and commits.

## Workflow & Pipeline Interfaces

- **Default interactive delivery**: Deliver clear, decision-oriented judgment directly in chat (for P0/P1 paper issues, include location, observed fact, inference/uncertainty, and smallest fix/evidence needed).
- When a verdict is contested, give the strongest defensible reading of the claim and the specific evidence that would change your judgment. Identify whether the disagreement is about a fact, an inference or a value judgment. Revise the affected finding if warranted, not the verdict just to match a preference. Do this in the delivered review, never by priming an independent reviewer.
- **Enclosing workflow compatibility**:
  - When invoked with `— composed: <canonical-report-path>` (e.g., from `research-pipeline`), fold unique findings into that report instead of scattering duplicate files (`— standalone` overrides). See `../shared-references/output-composition.md`.
  - When `RESEARCH_REVIEW.md` is requested, write the structured review summary to the designated project path.
  - When adversarial stress-testing is invoked by submission workflows (`research-pipeline`, `rebuttal` resubmission mode, `academic-presentation`), follow `references/adversarial-review.md` to emit `KILL_ARGUMENT.md` and `KILL_ARGUMENT.json` matching `../shared-references/assurance-contract.md` and `projects/_shared/tools/verify_paper_audits.sh`.
  - When external/delegated reviewer calls run inside traceable pipelines, save traces per `../shared-references/review-tracing.md`.
- **Clean handoffs**: Route factual/numerical/code/citation/forensic verification to `integrity-audit`; full manuscript drafting to `paper-write`; formal reviewer responses to `rebuttal`.
