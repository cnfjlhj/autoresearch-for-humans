<!-- Adapted from CCFA-Skills (MIT License, Copyright (c) 2026 Chaoyue Li) and ResearchWorld local customizations. -->

# Idea Review Rubric

Use this rubric for concept-level assessment, with or without requested numeric scores. Judge the problem, novelty, insight, and mechanism. Experimental results, baselines, ablations, benchmark coverage, reproducibility packages, and submission completeness are outside the default scope. Their absence must not lower an idea score or trigger a request for experiments.

## Default Dimensions

| Dimension | Question |
| --- | --- |
| Problem importance and specificity | Is there a concrete unmet need, unexplained phenomenon, missing capability, or knowledge barrier with meaningful consequences? |
| Novelty against closest work | What remains new after accounting for verified prior work? |
| Conceptual insight | Is there a non-obvious explanation, formulation, or connection? |
| Mechanism and logical soundness | Do the assumptions and proposed mechanism coherently address the problem? |
| Elegance and component necessity | Does each component contribute to the central idea? |
| Audience and contribution fit | Would the intended community value this contribution if realized? |

These dimensions are lenses, not a weighted objective. Method soundness here means conceptual coherence, not demonstrated empirical effectiveness. Distinguish a mechanism that contradicts its own assumptions from a mechanism that has simply not been tested. Conceptual testability means the claim has a discernible meaning and could in principle be wrong; it does not require designing experiments or demanding a completed proof.

## Scoring And Coverage

Default to a qualitative, evidence-grounded scientific judgment. Consult the six dimensions when a decision is difficult or a structured assessment is requested; do not turn them into a mandatory table. If ratings are useful or requested, rate dimensions individually using the optional anchors below.

| Dimension | Judgment / optional rating (1-5) | Basis / concern ID | Change condition |
| --- | --- | --- | --- |

Use `not assessed` or `N/A` when appropriate; neither is zero. Do not assign fixed or ad hoc weights, compute a weighted or unweighted composite, or map a numeric total to a research recommendation. Report overall confidence separately. Compare ideas by their substantive differences rather than numerical totals.

Unsearched novelty stays unassessed or provisional when credible supplied prior-art evidence exists. Do not impose an arbitrary low novelty score merely because retrieval is unavailable. A known overlap can lower novelty; missing knowledge lowers confidence. Standard novelty judgments use [the idea review protocol](protocol.md#prior-art-grounding) for grounding.

## Optional Individual Criterion Anchors

- **5:** A compelling concept with a specific problem, substantive differentiation, and a coherent mechanism on this dimension.
- **4:** A strong concept with one localized, repairable gap.
- **3:** A plausible concept with a material ambiguity or modest differentiation that needs a concrete refinement.
- **2:** A demonstrated conceptual weakness, close-work overlap, or contradictory assumption.
- **1:** The current formulation fails on this dimension for an identified reason.

Every deduction cites the relevant idea statement, assumption, or verified source and explains what would change the judgment. Missing experimental work is not a conceptual defect.

Do not reward novelty in wording, a distant citation, or a random combination by itself. Inspect the changed assumptions, operation, and consequence. Familiar components may support a new interaction, while a different name may leave the mechanism unchanged. For basic research, judge what would be learned without requiring an immediate application; for an application claim, inspect the actual unmet requirement. These distinctions guide the judgment without adding scoring dimensions.

## Requested Extensions And Historical Comparisons

Assess experiment design, empirical evidence, or execution resources only when the user requests that extension. Place it in a separate optional block; do not conflate execution feasibility with scientific concept quality. Full experiment design belongs to `experiment-plan`; assessment of manuscript results belongs to `research-review`.

Preserve existing historical reports and their frozen numeric contracts for explicitly requested historical comparisons; do not use their old weights for new idea judgments. Compare both concepts under the same scope, identifying changes in the individual criteria. Do not equate idea quality with publication readiness.

---

# Idea Calibration

Use after the concept assessment above. Keep concept quality, development potential, and confidence separate. An idea recommendation concerns further research, not conference acceptance or submission readiness.

## Research Direction Judgment

Choose a recommendation from the reasoning, not predetermined numerical cutoffs:

- `accept-to-develop`: a promising scientific question or insight merits further development.
- `revise`: a material conceptual gap has a plausible repair.
- `pivot-with-rescue-route`: the useful ingredient warrants a different formulation or mechanism.
- `abandon`: no meaningful central claim or plausible rescue remains after considering the actual evidence.
- `needs-literature-search`: novelty is decisive and insufficiently grounded.

Do not force a definitive decision or cross-idea ranking when evidence is insufficient. Missing experiments, results, benchmarks, or an implementation do not by themselves justify rejection.

## Decision Conditions

- Verified prior work covers the same problem and mechanism: identify the remaining difference; pivot if no substantive difference remains.
- Contradictory assumptions or a mechanism that cannot produce the claimed effect even in principle: name the contradiction and the smallest repair.
- A vague claim: seek the missing definition or relation; do not substitute an experiment checklist.
- Audience mismatch: separate contribution value from the choice of venue.
- Explicit fixed resource constraints: assess feasibility in the requested extension, keeping it separate from intrinsic concept quality.

## Development Potential And Confidence

Development potential is high when a specific conceptual repair preserves the central problem, medium when the best ingredient survives a substantial reframing, and low when little remains after considering the strongest rescue route. State the decisive reason.

Confidence reflects inspected prior work and how well the supplied concept specifies its assumptions and mechanism. It is not a second quality score. Do not lower a concept score solely because experiments have not been performed or information is unavailable.

## Multiple Ideas And Re-Review

Normalize candidates before comparing them. Use the same dimensions, source standard, and experimental scope. Rank from substantiated differences, then identify the preferred route and any consequential unresolved distinction. Do not force a winner from incomparable coverage.

On revision, preserve concern IDs and mark resolved, partly resolved, unresolved, or newly discovered. Recheck changed assumptions and unresolved conceptual issues; do not introduce experimental criteria halfway through a concept comparison. Retain the previous rubric for an existing comparison contract or explicitly establish a new common baseline.

---

# Idea Review Perspectives

Use perspectives to inspect different conceptual weaknesses. Consolidate their findings in the one review described in [the idea review protocol](protocol.md); separate full reports per role are unnecessary. Separate calls count as independent reviews only when actually performed and permitted by the host.

## Default Lenses

- **Problem / field:** Is the bottleneck specific and important? Does the claimed gap exist in the closest work?
- **Novelty / prior art:** Which problem, assumption, formulation, or mechanism is new? Could unfamiliar terminology be hiding an existing idea?
- **Method / logic:** Do the assumptions, components, and proposed causal or algorithmic explanation fit together? Identify a concrete contradiction rather than demanding results.
- **Contribution / audience:** What would the community learn from this idea? Is its value substantive for the intended audience?

An experiment reviewer is not a default role. Add experiment, resource, implementation, or empirical-evidence perspectives only for an explicitly requested extension. Supplying a paper that contains experiments does not itself authorize expanding a concept-only review.

## Synthesis

First establish the best-supported assessment, then check the strongest favorable interpretation and the strongest substantiated objection. These interpretations may agree. Do not assign a score first and invent reasons to defend it, force a reject case, or describe single-agent perspectives as a consensus of independent reviewers.

Use concise rows when a visible panel is useful:

| Perspective | Decisive finding / concern ID | Basis | Judgment-change condition |
| --- | --- | --- | --- |

State development recommendation and confidence once in the report. Every objection must concern the supplied problem, assumption, mechanism, or verified prior art. An incomplete experiment package is outside default idea review.
