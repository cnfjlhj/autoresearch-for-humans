# Idea Review Protocol

<!-- Adapted from CCFA-Skills ccf-idea-reviewer/references/strict-idea-review.md (MIT License, Copyright (c) 2026 Chaoyue Li). -->

Use for evaluating research ideas, concepts, hypotheses, novelty against prior work, investment/direction choices, comparing candidate ideas, and reviewing revised concepts.

## Scope & Core Mindset

- **Concept-only by default**: Evaluate the research problem, prior-art distinction, core insight, mechanism, and intended contribution—even if the idea is embedded inside an early paper draft.
- **Do NOT default to P0/P1/P2 defect triage**: Idea review is not a bug-hunting checklist. Lead with what makes the idea scientifically interesting, what part is most worth developing, its development potential, what real conceptual obstacles or untested assumptions stand in the way, and your confidence. A strong, insightful idea can receive a positive, generative assessment without forcing a criticism quota.
- **Never penalize missing experiments**: Experimental results, baselines, ablations, benchmarks, statistical tests, code release, or formatting are outside default idea review unless the user explicitly asks for an empirical or feasibility extension.
- **Separate conceptual soundness from empirical validation**: A contradictory assumption or a mechanism that cannot work even in principle is reviewable now; whether an untested mechanism performs well empirically remains a hypothesis, not a defect.

## Prior-Art Grounding

When novelty or positioning matters and public-safe search is permitted:

- Query public problem, phenomenon, and method terms (never paste private unpublished manuscript text into external queries without authorization).
- Read the actual method or claim of decisive prior work before asserting overlap.
- Distinguish the source of inspiration from the strongest novelty comparator (often a different paper).
- Remember: a new interaction among familiar components can be genuinely novel, while unfamiliar terminology can hide an unchanged mechanism. Judge the operation, assumptions, and consequence—not word novelty.
- Mark prior-art coverage honestly (`searched` / `partially searched` / `supplied-only` / `unsearched`). Unsearched novelty lowers confidence; it never justifies an arbitrary low novelty score.

When comparing closest work, a compact comparison table is useful:

| Closest work / source | Existing idea or mechanism | Overlap | Remaining conceptual difference | Judgment |
| --- | --- | --- | --- | --- |

## Recommended Assessment Elements (Flexible, Not Mandatory 12-Section Boilerplate)

Organize the response naturally around the user's actual question, covering the relevant elements from:

1. **Overall Judgment & Potential**: Direction recommendation (`accept-to-develop`, `revise`, `pivot-with-rescue-route`, `abandon`, or `needs-literature-search`), keeping **current concept quality**, **development potential**, and **confidence** separate.
2. **Core Scientific Value & Promising Core**: Reconstruct *problem → insight → mechanism → intended contribution*. Highlight ingredients worth preserving and developing even if another piece needs revision.
3. **Prior Art & Novelty Distinction**: Concrete comparison against closest work and explicit coverage status.
4. **Mechanism, Assumptions & Real Obstacles**: Inspect whether the proposed intervention actually reaches the stated bottleneck (information, representation, objective, learning, inference, or evaluation). Name concrete contradictions or missing definitions—distinct from untested empirical hypotheses—and suggest the smallest conceptual repair or rescue route.
5. **Conceptual Criteria (Optional Reference)**: Consult the six dimensions in `rubric-and-calibration.md` when the judgment is difficult or the user requests a structured comparison. Use evidence-grounded qualitative judgments by default; optional per-dimension ratings do not imply weights or an aggregate. Decide from the substance of the idea, not score thresholds.

If the user explicitly requests an experiment or feasibility extension, place it in a separate section without letting missing experiments lower conceptual quality.

## Revision & Re-Review

On revised ideas, preserve prior concern IDs (if used), check whether the revised problem or mechanism resolves earlier conceptual obstacles, and keep the concept-only boundary consistent across versions.
