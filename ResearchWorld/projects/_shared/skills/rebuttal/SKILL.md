---
name: rebuttal
description: "Unified post-review response, revision tracking, and venue resubmission skill. Supports four modes: rebuttal (reviewer/AC responses under character/word limits), revision-ledger (comment-to-edit tracking), response-letter (camera-ready/revision summary), and resubmission (physically isolated venue porting with 5-layer anonymity scan and edit-whitelist). Use for 审稿意见回复, rebuttal, OpenReview response, revision ledger, response letter, or 重投迁移."
argument-hint: "[paper-path-or-review-bundle] [--mode rebuttal|revision-ledger|response-letter|resubmission]"
---

# Rebuttal, Revision Tracking & Resubmission

> Consolidates ResearchWorld rebuttal safety gates, `CCFA-Skills/ccf-rebuttal-writer` (MIT License) response strategies/TeX templates, and local resubmission physical-isolation safeguards.

Handle post-review communication, revision accountability, or venue resubmission for: **$ARGUMENTS**

## Rebuttal stance: change the scientific judgment

A rebuttal is an academic argument, not an apology or a revision report. The goal is to give the reviewer or AC a substantive reason to reconsider an unfavorable judgment. Defend the strongest scientifically defensible version of the contribution. Do not accept a reviewer's premises merely because they are asserted authoritatively: directly challenge mistaken characterizations, explain the scientific distinction from the closest alternative, and use decisive evidence. When warranted, explicitly ask for reconsideration. Be assertive about the argument, not aggressive toward the reviewer. A genuine concern merits a precise repair or concession, not surrender of an otherwise supported contribution. Write plainly, without ritual apologies, gratuitous gratitude, or unsupported certainty.

Choose tactics by judgment, not as mandatory steps. A short clarification may suffice; response letters and revision summaries need not seek a score change.

## Choose Mode First (Keep Ordinary Rebuttals Lightweight)

| Mode | When to Use | Relevant References (as needed, except resubmission protocol) |
|---|---|---|
| **`rebuttal`** *(default)* | OpenReview/CMT/HotCRP reviewer & AC responses (text-only or follow-up rounds) under character/word limits | `references/response-strategy.md`, `references/response-checklists.md` (+ `references/tex-templates.md` & `assets/templates/*.tex` if LaTeX response requested) |
| **`revision-ledger`** | Map every reviewer comment → action → manuscript location → owner → status in one canonical ledger | `references/revision-ledger.md` |
| **`response-letter`** | Journal/camera-ready revision summary or point-by-point response letter | `references/response-strategy.md`, `references/revision-ledger.md`, `references/tex-templates.md` |
| **`resubmission`** | Port an already-polished manuscript to a new venue absorbing prior reviews under strict never-overwrite / anonymity / edit-whitelist protection | [`references/resubmission-protocol.md`](references/resubmission-protocol.md) (**activated ONLY in `resubmission` mode**) |

Ordinary `rebuttal` / `revision-ledger` / `response-letter` tasks must **not** trigger full resubmission isolation pipelines.

## Hard Safety Gates (Apply Across All Modes)

1. **Provenance gate**: every factual claim maps to `paper`, `review`, `user_confirmed_result`, `user_confirmed_derivation`, or `future_work`. Never fabricate experiments, numbers, proofs, or citations.
2. **Commitment gate**: promise only edits that are `already_done`, `approved_for_rebuttal`, or explicitly `future_work_only`. Every paper-edit promise must appear in the revision ledger/checklist, and every claimed completed edit must be verified in the actual manuscript.
3. **Coverage gate**: every atomic reviewer concern ends in `answered`, `deferred_intentionally`, or `needs_user_input` — never silently drop an issue.
4. **No unauthorized actions**: drafting a rebuttal or resubmission plan never authorizes posting to OpenReview/CMT, launching new GPU experiments, or pushing to Overleaf without explicit user approval.

---

## Modes 1–3: `rebuttal` / `revision-ledger` / `response-letter`

### Required Inputs
1. Paper source (PDF, LaTeX dir, or narrative summary)
2. Raw reviews (verbatim, with reviewer IDs)
3. Venue rules (venue/year, character or word limit, text-only vs revised-PDF allowed, initial vs follow-up round)

If venue rules or limits are missing for a real submission draft, ask before finalizing.

### Working Guidance (not a mandatory sequence)

- Understand the negative judgment, its premises, and what would change it. Use [response strategy](references/response-strategy.md) and [response checklists](references/response-checklists.md) as needed. Prioritize decisive novelty, soundness and evidence concerns over formalities. Group shared concerns without losing attribution.
- Lead with the substantive answer or disagreement, support it with precise reasoning and evidence, and explain why the assessment should change when warranted. Reuse the natural-language guidance in `../paper-write/references/prose-quality-guardrails.md`; non-defensiveness is not deference. Surface `needs_experiment` or `needs_user_input` blockers rather than guessing or launching unapproved runs.
- For substantial multi-reviewer work, preserve raw reviews (`rebuttal/REVIEWS_RAW.md` when persisting); use `ISSUE_BOARD.md` when useful with atomic IDs (`R1-C1` etc.), `severity`, `issue_type`, `reviewer_stance`, `response_mode`, and `status`. Existing response modes include `direct_clarification | grounded_evidence | nearest_work_delta | assumption_hierarchy | narrow_concession | future_work_boundary`; they are not mandatory classifications. A short reply needs no new board.
- Maintain one canonical revision ledger/checklist for promised edits or requested tracking (`REVISION_PLAN.md` / [revision ledger](references/revision-ledger.md)); link promises to issue, manuscript location, owner and status. For requested LaTeX responses, use [TeX templates](references/tex-templates.md) and `assets/templates/{default-general-common-reviewer, reviewer-specific-response, ac-focused-response, compact-response}.tex`.
- Verify coverage, provenance, commitment parity, cross-reviewer consistency and applicable length limits. Check whether a skeptical reader has a reason to revise the judgment or whether a material concern remains. For high stakes, optionally stress-test via `research-review` (`../shared-references/reviewer-routing.md` for actual configured routes; never pin obsolete models).
- Deliver the requested artifact first (e.g. `PASTE_READY.txt` exact-budget text, optional `REBUTTAL_DRAFT_rich.md` and revision ledger, or requested TeX). In follow-up rounds, draft delta replies addressing the remaining disagreement; update an existing ledger in place when needed. A concise AC synthesis or timely invitation to reconsider may help within venue rules. Optional `render-html` preview applies only to the rich draft, never `PASTE_READY.txt`, and is non-blocking.

---

## Mode 4: `resubmission` (Venue Porting & Isolated Microedits)

Activate **only** when porting a completed/rejected manuscript to a new venue:
1. Read [`references/resubmission-protocol.md`](references/resubmission-protocol.md) in full.
2. Enforce **atomic sibling directory creation (never overwrite prior venues)**, **5-layer anonymity scan**, **frozen-bib `--soft-only` citation audit**, **binding `edit_whitelist.yaml` (blocking `new_cite`, `delete_existing_cite`, `new_theorem_env`, unverified numbers)**, **per-round `rsync` snapshot diff gate**, and **ordered page-shrink heuristic**.
3. Coordinate specialist owners cleanly: `paper-write` (microedits/compression), `paper-compile` (`compile` + `submission-check`), `integrity-audit` (`claim` + `citation --soft-only`), `proof-checker` (if theorems touched), `research-review` (adversarial residual-risk triage), and `overleaf-sync` (only if explicitly requested).

## Key Rules

- Intellectual confidence over deference; evidence and precise reasoning over unsupported rhetoric. Correct mistaken premises, defend the actual contribution, and concede only what the evidence establishes.
- Any newly added reference (when bibliography edits are authorized) must be verified via `projects/_shared/tools/citation/` or authoritative metadata — never invented.
- Follow `../shared-references/review-tracing.md` when invoking external reviewer stress tests.
