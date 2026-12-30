# Independent Fresh-Context Domain-Expert Review

<!-- Adapted from CCFA-Skills ccf-paper-reviewer/references/plain-expert-review.md (MIT License, Copyright (c) 2026 Chaoyue Li). -->

Use one independent domain-expert reading when an unbiased second look can materially change a decision (e.g., pre-submission check or an unresolved critical disagreement). It is **opt-in / task-driven**, not required for ordinary researcher–agent discussions.

## Two Separate Dimensions of Independence

Always report both clearly—never conflate them:
1. **Context isolation (`fresh_context`)**: Starting a fresh agent/session without parent conversation history, draft verdicts, scores, or trigger rationales prevents contamination even within the same model family.
2. **Model-family diversity (`cross-family` vs `same-family`)**: A different model family adds perspective diversity, but a cross-family model that reads the lead reviewer's conclusions is **not** an uncontaminated blind read.

## When It Runs

| Setting | Behavior |
|---|---|
| `off` (default) | Do not spawn automatically; an explicit user request still runs for the current task. |
| `auto` | Run only for a consequential unresolved judgment or requested pre-submission check with a concrete trigger reason. |
| `on` | Prefer one complete fresh-context reading for substantial `scientific` or `full` manuscript reviews. |

Concept-only idea reviews remain under `references/idea-review/protocol.md` and do not inherit manuscript experiment requirements. Writing-only reviews do not automatically spawn a scientific pass.

## Prepare, Verify Reuse, Then Execute in Host

`scripts/prepare_expert_review.py` deterministically prepares a contamination-free request JSON and selects one language prompt block below. It **never** calls an API, starts an agent, changes preferences, or silently substitutes an unavailable model.

- Supply the manuscript (`--manuscript`), optional `--supplement` / `--criteria`, the host's real available models (`--available-model`, ordered by preference, preferring cross-family when available), an optional explicit `--model`, and `--context-isolation` only when the host genuinely supports a fresh context.
- If an explicit `--model` is not in `--available-model`, or if `--context-isolation` is false, the helper returns `status: "unavailable"`—never silently substitute another model or fake context isolation.
- Withhold the lead review's conclusions, draft scores, concern IDs, and `--reason` from the prepared expert payload (`--reason` stays local to the trigger check and never enters the expert input or fingerprint).
- Use `--review-question`, `--scope`, `--constraint`, `--exclude`, and `--focus-locations` only for neutral task boundaries.
- Pass `--runtime`, `--effort`, `--options-json`, and optional `--policy` files (e.g., `core/constitution.md`) so the request fingerprint binds exact execution provenance. Compare prior completed responses with `--reuse-record` / `assess_review_reuse()` to avoid redundant reruns when inputs and settings are unchanged.

## Short Prompts (Read by `scripts/prepare_expert_review.py`)

Select exactly one language block; never concatenate translations.

<!-- prompt:zh-CN -->
请作为该领域的独立论文评审，阅读稿件与必要补充，结合审查范围、任务阶段和给定标准判断其贡献与论证。说明核心工作、主要优点、影响结论的问题、作者需回答的问题，以及总体判断和把握程度。理由要对应文中内容，按实际问题提出改进，不必凑齐栏目或为每项问题增加实验。
<!-- /prompt:zh-CN -->

<!-- prompt:zh-TW -->
請作為該領域的獨立論文評審，閱讀稿件與必要補充，結合審查範圍、任務階段和給定標準判斷其貢獻與論證。說明核心工作、主要優點、影響結論的問題、作者需回答的問題，以及總體判斷和把握程度。理由要對應文中內容，按實際問題提出改進，不必湊齊欄目或為每項問題增加實驗。
<!-- /prompt:zh-TW -->

<!-- prompt:en -->
Review the supplied manuscript as an independent specialist in its research field. Consider its current stage, the requested scope, and any supplied venue criteria. Explain the central contribution, the strengths that matter, the main concerns affecting your judgment, and any questions for the authors. Give an overall assessment and your confidence in it, grounding reasons in specific parts of the paper. Organize the response naturally. Omit empty categories, and suggest changes that address the actual issue; a concern does not automatically call for another experiment.
<!-- /prompt:en -->

## Integrate Once

Preserve the specialist's raw response before sharing other assessments. Verify every material returned concern against the cited manuscript passage and strongest counter-evidence. Withdraw or narrow unsupported criticisms, record actual executed model ID + context isolation + inspected coverage, and resolve disagreements from the manuscript—not majority vote or score averaging.
