---
name: paper-write
description: "Use when drafting, outlining, revising, polishing or compressing papers, adapting to venues or learning from exemplars. 写论文、改引言、润色这段摘要、保留原意去掉 AI 味、按定稿改文并给 diff。"
---

# Paper Write

Draft, plan, revise, compress, or refine academic manuscripts for: **$ARGUMENTS**

- **先定范围和版本**：用户仅请求建议或 diff 时不落盘。改文件前以用户指定稿或项目定稿记录为准，核对主文件和实际包含的章节；不要按文件名或修改时间猜。多个版本仍有歧义时先问。
- **保原意，不盲从**：保留作者的论证、语气、限定条件和不确定性。独立判断建议是否有证据支持；会改变结论的改法单列理由和选项，不暗改。要求 diff 时给相对选定原稿的实际变动，区分拟改与已改，排除用户已有的无关修改。
- 普通润色只处理指定段落，不默认启动全篇审计、编译或投稿检查。

## Core Writing Principles

1. **Understand before writing** *(from personal AI Collab Playbook)*: Before substantial drafting or restructuring, align on the scientific motivation, mathematical/algorithmic mechanism, actual evidence, and true contribution. Once an AI misunderstands the science, fluent prose only amplifies the drift. *(Ordinary local sentence/paragraph edits do not require a full alignment pass.)*
2. **Science and reader's path first**: Prefer plain, precise, accessible language and familiar expressions; preserve necessary technical depth but never show off through rare words, forced sophistication, or over-engineered prose. Let the scientific argument determine the sentence rhythm; do not rewrite good prose just to satisfy superficial style rules.  Organize papers from scientific propositions and the reader's cognitive trajectory—never backwards from a rigid template, an internal audit checklist, or imagined reviewer nitpicks. A strong paper may be **phenomenon-driven**, **mechanism-driven**, **reformulation-driven**, **theory-driven**, **systems-driven**, or **method-driven**; do not force every paper into a generic Method Paper mold.
3. **Write thick first, then converge**: Develop scientific explanations, definitions, assumptions, and implications fully before trimming to page limits. Content completeness comes before length fitting; results-pending drafts are valid when missing measurements are marked honestly rather than invented.
4. **Support Chinese scientific thinking → natural English academic expression**: When the researcher develops logic or early drafts in Chinese, grasp the underlying scientific argument and re-express it in natural English academic prose—never translate literally sentence-by-sentence. *(Opt-in path, not mandatory.)*
5. **Preserve human agency and factual honesty**: Keep the researcher in control of core scientific claims, trade-offs, and final framing; briefly explain *why* a structural or narrative choice works when collaborating so judgment improves alongside the draft. Never fabricate results, baselines, citations, or scope claims. Follow [`../shared-references/experiment-integrity.md`](../shared-references/experiment-integrity.md) for reported comparisons.
6. **Evaluate reviewer comments scientifically**: During review-driven revision, judge each critique against the science and evidence—do not mechanically obey every reviewer suggestion.

## Task-Proportional Workflow (No Unnecessary Ceremony)

Before repeating a key result, check its source, population, denominator, units and uncertainty. For a pooled rate over disjoint groups use `(sum of events)/(sum of eligible observations)`, not a sum of fractions. Use the specified weighting for other estimands. Carry the checked calculation into each requested language, caption and section. Flag missing or conflicting evidence; do not infer what an unspecified automatic check tested. For a prose-only edit, preserve the claim without launching a new audit.

Match depth to the actual task:

| Task | How to Act | References & Tools (Load On Demand) |
|---|---|---|
| **Local paragraph / passage edit** | Edit directly in source format; preserve labels, equations, `\cite{...}`, and claims. Do **not** generate outlines or gap reports. | Load `references/prose-quality-guardrails.md` only if expression/logic issues arise; optional `scripts/check_prose_quality.py` |
| **Rewrite a section (e.g., Intro / Method)** | Understand the paper's core story, then draft directly. | `references/section-modules.md`, `references/prose-quality-guardrails.md`, plus matching exemplar from `projects/_library/writing-exemplars/` |
| **Storyline & full-paper planning (`plan`)** | Extract the real contribution narrative from notes/code/results and map claims to evidence. Emit `PAPER_PLAN.md` / `GAP_REPORT.md` only when building a full campaign or requested by enclosing pipelines. | `references/storyline-blueprint.md`, `references/materials-to-manuscript.md` |
| **Draft complete manuscript (`draft`)** | Write thick first with honest placeholders for pending results (`<!-- DATA_NEEDED -->` or `% TODO: pending result`). Verify citations via real sources (DBLP/CrossRef/arXiv). | `references/materials-to-manuscript.md`, `references/section-modules.md`, `references/table-and-citation-guide.md`, `references/output-style-policy.md`, `templates/` |
| **Domain / lane specifics** | Apply field-appropriate structure without creating separate writer skills. | Systems (OSDI/SOSP/ASPLOS/NSDI): `references/systems-paper-blueprint.md` · Survey/Review (arXiv/IEEEtran): `references/survey-paper.md` + `scripts/{arxiv_registry,bootstrap_ieee_review_paper,validate_paper_issues}.py` · IEEE polish/check: `references/ieee-style.md` + `scripts/check_ieee_structure.py` |
| **Compress or fit target venue** | Align content first, then tighten while preserving numbers, assumptions, and scientific relations. Verify exact current-year CFP rules before submission. | `references/compression-and-budget.md`, `references/venue-guides/index.md` + matched venue guide |
| **Review-driven revision** | Triage reviewer comments by scientific merit, apply scoped safe edits, and record rationale. | `references/review-driven-revision.md`, optional `scripts/manuscript_patch.py` |
| **Learn from / manage writing exemplars** | Retrieve exemplars by **writing difficulty & contribution type** (not keyword dump). Keep **Research Quality** and **Writing Quality** independent. Persist cards only when genuinely reusable and requested. | `references/exemplar-learning.md`, `projects/_library/writing-exemplars/`, `scripts/{convert_exemplar,exemplar_library}.py`, optional `projects/_shared/tools/extract_paper_style.py` (`--style-ref`) |

## Writing Exemplar Discipline

- **Dual-axis separation**: Recording a paper in `projects/_library/writing-exemplars/` evaluates its **writing craft** (problem redefinition, unified abstraction, motivation arc, mechanism explanation)—never an endorsement of its research novelty or claims.
- **Problem-driven retrieval**: Select 1–3 relevant exemplars matching the specific writing challenge (e.g., *ordinary Intro → problem-redefinition exemplar*; *module pileup → unified-mechanism exemplar*; *metric dump → phenomenon/mechanism exemplar*) rather than loading the entire library.
- **Zero copying & clean review boundary**: Transfer narrative moves, argument structure, and cadence—never copy distinctive prose or unverified scientific claims. Never pass `--style-ref` caches or exemplar notes into independent review/audit contexts (`../shared-references/reviewer-independence.md`).

## Quality Checks & Clean Handoffs

- Preserve existing LaTeX templates, `\label`/`\ref`, `\cite{...}`, equations, and figure includes; keep edits in place rather than spawning `v2`/`final2` copies unless requested.
- For substantial sections or full drafts, run `scripts/check_prose_quality.py` (non-mutating) to catch defensive padding or mechanical phrasing, judging every flag in context.
- For formal submission versions, ensure no unresolved `<!-- DATA_NEEDED -->` / `TODO` placeholders remain.
- **Handoffs**: Independent scientific or writing critique → `research-review` (see `research-review/references/writing-review/*` for anti-AI/rhythm/rhetorical audits); numerical/citation/code verification → `integrity-audit`; DOI/BibTeX resolution & formatting → `projects/_shared/tools/citation/`; LaTeX compilation & submission check → `paper-compile`; post-review responses & resubmission → `rebuttal`.


## Portable distribution note

Some external venue styles, examples, figure corpora or reference assets are not bundled in this candidate. Use verified official or authorized upstream originals when required. If unavailable, report the gap; never manufacture a substitute or claim verification.
