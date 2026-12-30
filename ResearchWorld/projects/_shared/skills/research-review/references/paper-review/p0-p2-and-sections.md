# P0 / P1 / P2 Taxonomy (Paper Review)

Use this taxonomy to ensure review output is consistent and actionable.

## P0 — Blocking (likely rejection / not review-ready)

Typical P0s:
- **Claim-evidence mismatch**: core claims not supported by experiments/theory/citations.
- **Missing key baselines** for the stated problem (or unfair comparisons).
- **Experimental protocol unclear**: data splits, metrics, training details, compute not specified.
- **Statistical reporting missing** when variance matters (no seeds, no error bars, cherry-picked best run).
- **Citation integrity risk**: unverified citations, fabricated BibTeX, references do not support claims.
- **Paper cannot be followed**: definitions missing, method ambiguous, notation inconsistent.
- **Blind review violations** (if applicable): identity leaks, de-anonymization via links/self-cites.

Rule of thumb: if a reviewer can write “I cannot assess X because Y is missing/unclear”, it is probably P0.

## P1 — Important (moves acceptance probability)

Typical P1s:
- **Stronger framing**: sharper gap statement; contributions rewritten into verifiable claims.
- **Ablations** to validate key design choices.
- **Broader evaluation**: additional datasets, robustness tests, sensitivity analysis.
- **Better analysis**: error analysis, qualitative examples, failure modes.
- **Reproducibility upgrades**: hyperparameters, full training recipes, compute budget, code release plan.
- **Related work positioning**: clarify what is new vs prior art; cite the most relevant 5–10 works.
- **Writing clarity**: reduce cognitive load, improve transitions, define terms earlier.

Rule of thumb: if fixing it would improve reviewer confidence but the paper is still “evaluable” today, it is probably P1.

## P2 — Nice-to-have (polish)

Typical P2s:
- Typos, minor grammar, minor rewording.
- Small figure/table layout improvements.
- Extra citations that improve completeness but do not change claims.
- Optional appendix restructuring.

Rule of thumb: if reviewers would not mention it unless the rest is already strong, it is probably P2.

---

# Section Review Checklist (ICML / ICLR / NeurIPS / AAAI)

This is a *review checklist*, not a rigid template. Use it to detect gaps fast.

## Abstract

- Problem: is the task concrete and recognizable to the community?
- Method: is the core idea named and described (not “a novel framework”)?
- Results: are the *main numbers* stated with context (dataset/metric)?
- Contribution: are claims specific and falsifiable?
- Avoid: generic opening sentence that could fit any ML paper.

## Introduction

- Motivation: why should the ICML/ICLR/NeurIPS/AAAI reviewer care?
- Gap: what exactly is missing in prior work (1–2 sentences)?
- Contribution bullets: 2–4 bullets, each tied to evidence later (table/figure).
- Reader contract: what the paper will show, and how the sections map.
- Avoid: “We propose a novel method” without stating what is novel and why it matters.

## Related Work

- Positioning: what is the closest line of work, and how do you differ?
- Coverage: cite the *most relevant* works; do not turn into a bibliography dump.
- Narrative: group by theme; compare assumptions, not only outcomes.
- Avoid: listing papers with one sentence each and no synthesis.

## Method

- Problem setup: inputs/outputs/objective clearly defined; notation introduced once.
- Design rationale: why these components; what alternatives were rejected and why.
- Reproducibility: enough detail that an implementer can reproduce core method.
- Complexity/efficiency: mention compute/memory implications if relevant.
- Avoid: hiding key details in appendices when they are necessary to understand the method.

## Experiments / Results

- Setup completeness: datasets, splits, preprocessing, augmentation, metrics.
- Baselines: strongest and fairest; clarify if you used re-implementations.
- Training details: epochs, batch size, optimizer, LR schedule, early stopping.
- Reporting: multiple seeds; mean ± std/CI; significance tests when appropriate.
- Fairness: compare under similar compute budgets; report parameter counts when relevant.
- Avoid: only reporting the best run, or leaving the evaluation protocol implicit.

## Analysis / Ablations

- Claim-driven: each ablation ties to a specific design claim.
- Failure modes: where does it break; what patterns appear?
- Sensitivity: key hyperparameters; robustness to distribution shift if relevant.
- Avoid: “many plots” without a clear point that connects back to the paper’s thesis.

## Limitations / Broader Impact / Ethics (venue-dependent)

- Limitations: honest constraints; what settings are not covered.
- Risks: misuse, bias, privacy; not generic boilerplate.
- Avoid: exaggerated impact claims or vague “future work” filler.

## Figures / Tables (cross-cutting)

- Captions stand alone (a reviewer should understand without scanning the text).
- Axes/units labeled; legends readable; consistent notation across the paper.
- Tables include relevant context: dataset/metric/higher-is-better.
- Avoid: tiny text, unclear color palettes, missing error bars where variance matters.

## Citations (cross-cutting)

- Each major claim has either evidence (result/theorem) or a credible citation.
- Citation keys resolve; formatting consistent; no suspicious placeholders left.
- Avoid: citing papers you have not verified exist.
