# Paper Scientific Review Workflow

<!-- Adapted from CCFA-Skills ccf-paper-reviewer/references/review-workflow.md (MIT License, Copyright (c) 2026 Chaoyue Li) integrated with ResearchWorld local review discipline. -->

Use this workflow for scientific review of complete or near-complete manuscripts.

## 1. Intake & Scope

Inspect local source files before asking questions. Record scope cleanly:
- Venue / year / track (if specified), contribution type (theory / empirical / systems / benchmark / survey / qualitative), manuscript phase (`draft` / `results-pending` / `submission`), and exact files read vs missing.
- Privacy & search boundary: never paste private manuscript text into public web queries without authorization.

## 2. Four Reading Purposes (Reuse Extracted Evidence)

Cover these four lenses without redundant full rereads:
1. **Desk pass** (`desk-checks.md`): title, abstract, venue fit, anonymity/policy risks, obvious incompleteness.
2. **Contribution pass**: problem, gap, method, core claims, contribution type, stated limitations.
3. **Evidence pass**: experiments, benchmarks, proofs, datasets, metrics, ablations, baselines, statistical rigor, reproducibility, appendix support.
4. **Adversarial pass**: novelty collapse, closest missing work, unsupported central claims, invalid assumptions, decisive missing comparisons, likely reviewer disagreement.

When novelty or positioning is material and public-safe search is allowed, query public keywords only and label missing-related-work items as `searched`, `user-provided`, or `unverified`.

## 3. Core Verification Rules (Mandatory Before Reporting Major / P0 / P1 Issues)

1. **Countercheck the manuscript before criticizing**: Before reporting any major/P0/P1 issue, inspect the relevant manuscript passage, table, figure, appendix, and nearby qualifications. Distinguish an **absent discussion** from an **existing but insufficient explanation**. Withdraw or narrow any criticism refuted by the source.
2. **Separate observed facts, inferences, and missing evidence**: Preserve the exact comparator, budget axis, and reported scope. An uncontrolled comparison or inconclusive result does **not** establish an exclusive alternative cause or prove that a mechanism does not exist.
3. **Verify external reviewers' factual premises**: When consolidating multiple external reviews, verify each adopted P0/P1 factual premise directly against the manuscript—reviewer agreement alone is not evidence.
4. **Evidence-Gathering Lenses**: Check contribution & novelty, significance & venue fit, technical soundness, evidence & experiments, related-work positioning, reproducibility, ethics & limitations, and clarity as it affects reviewability. Do not double-penalize the same underlying issue across multiple dimensions.

## 4. Output Organization

Adapt detail to the user's request. For full pre-submission reviews, provide both views cleanly:

1. **Section-by-Section Review** (see `p0-p2-and-sections.md`): what works, missing/unclear points, and concrete fixes per section.
2. **Prioritized P0 / P1 / P2 Issue List** (see `p0-p2-and-sections.md`):
   - Every **P0 / P1** item must include:
     - **Manuscript location** (section / paragraph / table / figure / line)
     - **Observed fact** (what the text/table/figure actually states)
     - **Inference / uncertainty** (why it matters and what remains uncertain)
     - **Smallest evidence or revision needed** to resolve the issue
3. **Ratings & Verdict** (when requested or in mock-venue review): apply `rubric-and-calibration.md` and `venue-styles.md` (if a venue is specified), keeping score, stance, and scholarly confidence distinct, plus concrete score-change conditions.
4. **Minimal Revision Plan** (3–8 prioritized actions with clear resolution criteria).

Deliver directly in chat by default; save to the user's requested path (or project `reviews/<paper-slug>-<venue>-review.md`, or `RESEARCH_REVIEW.md` / `— composed: <path>` when invoked by enclosing workflows) when file persistence is requested. Optional structural check: `python3 /path/to/research-review/scripts/validate_version_comparison.py --report <path>`. It checks recognizable fields when supplied, not a fixed outline or scientific quality.
