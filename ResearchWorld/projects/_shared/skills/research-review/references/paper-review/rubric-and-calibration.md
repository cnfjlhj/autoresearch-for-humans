<!-- Adapted from CCFA-Skills (MIT License, Copyright (c) 2026 Chaoyue Li) and ResearchWorld local customizations. -->

# Universal Review Rubric

Use this file for generic computer-science conference paper review when the venue is unknown or when a venue-specific guide does not define a dimension.

## Reading Protocol

Cover these three reading purposes, reusing the locations and evidence collected through [the paper review workflow](workflow.md); they do not require three additional full rereads:

1. First pass: establish category, context, correctness, contributions, and clarity from title, abstract, introduction, headings, conclusion, and references.
2. Second pass: inspect the core argument, figures, tables, experiments, proofs, related work, limitations, and appendix pointers.
3. Third pass: stress-test the central contribution as a reviewer would: assumptions, novelty, evidence, baselines, reproducibility, and failure modes.

## Canonical Rubric And Contribution Type

Use the [canonical criteria below](#canonical-scientific-criteria) for `generic-7` dimensions, labels, and score anchors. Related-work positioning is evidence for Novelty; overall Quality is the synthesis, not another dimension. Do not create duplicate deductions for aliases or for the same finding in several report sections. Verified venue forms and inherited version-comparison rubrics retain their own contracts.

Establish the contribution type before judging support. Check assumptions and proof arguments for theory; claim-relevant comparisons and protocols for empirical work; realistic workloads for systems; and appropriate study design and analysis for human-subject or qualitative work. Request a baseline, ablation, robustness test, or new experiment only when it could resolve a specific central claim. No universal checklist of experiment counts or SOTA wins applies. This manuscript rubric never expands a concept-only idea review.

## Fatal-Risk Triage

Treat the following as prompts for investigation, not automatic rejection triggers. Mark a risk as critical only when verified evidence shows that it independently undermines a central claim or violates an applicable requirement. Check the strongest answer in the manuscript and supplied appendix before retaining the finding:

- The central contribution is unclear.
- The novelty claim collapses under close prior work.
- A main claim lacks evidence.
- A decisive claim requires a comparison that the inspected evidence does not provide.
- The method, proof, threat model, study design, or evaluation protocol is invalid.
- The paper is not reproducible enough for the claim type.
- The venue fit is wrong.
- A policy, anonymity, ethics, data, or responsible-research issue is serious.

## Claim-Evidence Audit

Map each distinct central claim from Abstract, Introduction, and Conclusion to support, reusing repeated claims and anchors. Keep this audit inside the report rather than producing a second full report:

```text
Claim:
Where stated:
Evidence provided:
Evidence type:
Strength: strong / adequate / weak / absent
Reviewer deduction:
Required fix:
```

Hard rule: unsupported claims must be weakened, removed, or backed by evidence. Do not recommend rhetorical strengthening for an unsupported claim.

## Review Tone

Be specific, evidence-grounded, and decision-relevant. Name the exact missing artifact or logic gap. Avoid vague statements such as "needs more experiments" unless paired with the experiment, baseline, metric, dataset, or analysis that would change the score.

---

# Calibration And Rank

Use this file for scores, calibrated stance, confidence, and cohort-relative interpretation.

## Default Overall Scale

Use 1-10 when the venue does not specify a scale:

- 10: award-level or clear top-tier accept.
- 9: strong accept.
- 8: accept.
- 7: weak accept.
- 6: borderline positive.
- 5: borderline negative.
- 4: weak reject.
- 3: reject.
- 2: strong reject.
- 1: desk-reject-level or unreviewable.

## Canonical Scientific Criteria

This is the single definition of the `generic-7` scientific rubric, including its order and display names. Use integer criterion scores of 1-5 when scoring. Structured JSON readiness validation uses these keys; do not maintain another dimension list or weight these dimensions by default.

| Key | English label | 中文名称 | Evidence for a strong assessment | Evidence for a weak assessment |
| --- | --- | --- | --- | --- |
| novelty | Novelty | 新颖性 | A nontrivial new contribution or insight, with a verified difference from the closest work. | Demonstrated overlap, an overstated novelty claim, or an unclear contribution. |
| soundness | Soundness | 正确性 | Valid assumptions, derivations, algorithms, implementation, or study design for the stated claim. | An identified logical contradiction, invalid assumption, proof gap, or flawed evaluation protocol. |
| evidence | Evidence | 证据 | Adequate, inspectable support matched to the claims and contribution type: proofs, experiments, analysis, studies, or workloads. | A central asserted claim is unsupported or contradicted by the inspected material. |
| significance | Significance | 意义 | Meaningful new knowledge, capability, framing, data, or practical value for the target community. | A substantiated mismatch between the claimed importance and the actual contribution. |
| clarity | Clarity | 清晰度 | The contribution, mechanism, evidence, and boundaries are recoverable from the manuscript. | Specific organization, notation, or explanation defects obstruct understanding. |
| reproducibility | Reproducibility | 可复核性 | Enough definitions, proof steps, protocols, data/artifact details, or study documentation to check the claims. | Identified omissions prevent a relevant claim from being independently assessed. |
| ethics_limitations | Ethics / Limitations | 伦理与局限 | Relevant risks and material limitations are handled in the work and its disclosure. | An observed material risk or limitation is unaddressed; a policy concern cites an applicable verified rule. |

`Originality` is an alias for `Novelty`, not an extra score. `Positioning / Related work` supplies evidence for Novelty; do not deduct twice for the same overlap. `Quality` is a synthesis in the overall judgment, not an eighth generic criterion. A verified venue form may use these names or different scales; preserve that form, label its venue/year/track, and do not silently convert it into generic scores. Historical frozen comparison rubrics remain unchanged.

## Criterion Scale

Anchors:

- 5: clear strength,
- 4: good,
- 3: mixed,
- 2: weak,
- 1: fatal or near-fatal.

## Stance Bands

- Clear accept: no fatal risk; most criteria 4-5; overall usually 8-10.
- Lean accept: no fatal risk; one or two moderate concerns; overall usually 7.
- Borderline: merits and risks balanced; overall usually 5-6.
- Lean reject: one major concern or multiple moderate concerns; overall usually 4.
- Clear reject: fatal technical, novelty, evidence, policy, or venue issue; overall usually 1-3.

## Cohort-Relative Interpretation

When the user asks for rank or cohort-relative quality, require an inspectable comparable set, common rubric, and declared cohort. Report only the rank supported by those inputs. Without them, use the absolute stance anchors above and omit relative bands, percentiles, outperformed counts, and distribution plots. Scores from different cohorts or calibration methods are not interchangeable.

## Confidence

Use integer confidence scores of 1-5 for the judgment actually made:

- 5: decisive evidence and counterarguments were checked; relevant domain knowledge supports the assessment and little material uncertainty remains.
- 4: the main judgment is well checked; minor uncertainty is unlikely to change it.
- 3: a material assumption, source, or interpretation remains unresolved and could change the judgment.
- 2: substantial uncertainty remains about a decisive point or the reviewer's relevant expertise.
- 1: the available basis is too weak for more than a tentative assessment.

State materials inspected and unavailable separately in report scope. A complete PDF does not establish high confidence by itself; a short excerpt can support a high-confidence local finding without supporting a whole-paper verdict. Identify which judgment a missing appendix, source, or artifact prevents. Low confidence changes certainty, not automatically the quality score. Use `not assessed` when no judgment was made.

## Cross-Version Calibration

For re-review or manuscript-version comparison, load `version-comparison.md`. Freeze shared criteria, anchors, reviewer roles and evidence standard before comparing versions. Keep weights and numerical thresholds only for a requested existing or supplied external scoring contract. Report relative progress, current absolute readiness, and comparison confidence separately. Every decrease must be traceable to a current-version regression or newly revealed evidence. Previously undetected issues apply consistently to both versions rather than silently lowering only the current score.

## Consistency Check

Before finalizing scores:

1. Does the overall score match the strongest unresolved weakness?
2. Would a skeptical reviewer repeat a fatal concern?
3. Are strength claims backed by exact manuscript evidence?
4. Are score-change conditions concrete and feasible?
5. Is the score calibrated to the named venue rather than generic positivity?
6. For version comparison, did both versions use the same frozen contract and did every decrease pass the provenance rule?

## Mandatory Scorecard Output

Use this scorecard when generic ratings are requested or useful for a full scientific review; use a verified venue form when applicable. A scoped excerpt can discuss only the assessable criteria and distinguish unassessed from inapplicable areas. Writing-only assessment uses the separate writing rubric. Honor no-score requests with qualitative judgments. If the material cannot support an overall numerical judgment, keep the evidence-limited stance and coverage explicit. A verified central contradiction can support a negative stance even when other dimensions remain unassessed.

```markdown
### Scorecard

| Dimension | Score (1-5) | Confidence (1-5) | Evidence basis | Deduction / score-change condition |
|:---|:---:|:---:|:---|:---|
| [canonical dimension] | [1-5 or status] | [1-5 or status] | [section/paragraph/line ref] | [deduction and repair condition] |

**Overall:** [1-10]  | **Scholarly Confidence:** [1-5]

**Recommendation:** [accept/weak-accept/borderline/weak-reject/reject]
**Verdict:** [What evidence would change the judgment, and why?]
```

For a full scorecard use the seven canonical criteria. If an assessed field is inapplicable, use `N/A` with a reason; when unassessed, use `not assessed` with a reason; never use 0. A no-score report can use qualitative judgments instead. Keep any overall quality score and scholarly confidence distinct. For partial reviews, report applicable judgments and omitted coverage without padding the report. For structured version comparison, follow [its separate contract](../version-comparison.md).

## Scoring Rules

1. Assess each applicable dimension. Use `N/A` for an inapplicable criterion and `not assessed` when necessary material was not supplied; neither is zero. Do not invent a substitute score for a criterion outside scope. Missing support for an actual manuscript claim can justify a low Evidence score; unavailable excerpts do not establish a whole-paper defect.
2. Each score must be backed by at least one verifiable manuscript reference. Do not write "The paper is not well organized." Write "Section 3.1 (para 2) introduces a method without naming or motivating the insight and fails to separate the differential contribution from the components. 3/5 clarity."
3. Evidence means inspected support, not a promise. A high score requires support sufficient for the central claims and contribution type. A theory paper may earn it through rigorous proofs; a qualitative study through appropriate analysis; an empirical mechanism claim may need a decisive ablation. Do not impose ablations, robustness tests, dataset counts, or SOTA wins on every contribution. Unavailable input alone is not evidence of a missing result.
4. Confidence reflects how well the relevant claims could be checked and familiarity with the closest work. Identify which decisive judgment an unavailable appendix or code prevents; its absence alone does not force confidence to 1/5. Separate confidence from quality and scientific stance.
5. Select one anchored integer for generic criterion, overall, and confidence scores; do not round an average of reviewer votes. If the paper is between 6 and 7, explain the decisive tie-breaker. A venue's verified scale takes precedence. Weighted progress deltas and writing composites may be fractional; they are not generic overall ratings.

## Score-Change Conditions

After the scorecard, include a compact condition table:

| Change | Condition | Likely affected dimensions | Expected movement |
| --- | --- | --- | --- |
| Raise score | [concrete evidence/edit] | [dimensions] | [could move to the next stated anchor; not guaranteed] |
| Lower score | [failure revealed by closer inspection] | [dimensions] | [could move to a lower stated anchor or change the stance] |
| No quick change | [issue requiring new result or new method] | [dimensions] | [unlikely before submission] |

---

# Manuscript Review Perspectives

Use perspectives to test the conclusion against distinct evidence. Synthesize them into the report where they affect a finding; do not create one mandatory full report or numeric score per role.

## Evidence Lenses

Select those relevant to the paper and requested scope:

- **Novelty / positioning:** inspect the closest-work difference and strongest overlap claim.
- **Method / soundness:** inspect assumptions, derivations, algorithms, causal reasoning, or system guarantees.
- **Evidence / evaluation:** check whether supplied experiments, proofs, workloads, or studies support the central claims. Match evidence expectations to paper type.
- **Clarity / reader:** reconstruct the contribution, definitions, argument, and figure/table references from the manuscript.
- **Reproducibility / ethics:** examine material protocol details, observed ethical issues, and applicable venue requirements.
- **Domain / application:** assess the importance and realism of the stated problem and contribution.

Writing-only review selects reader, argument, terminology, and presentation lenses; it does not escalate to a scientific acceptance panel.

## Three-View Synthesis

After establishing anchored findings, present a compact synthesis of:

| View | Decisive basis / concern IDs | Stance | What would change it |
| --- | --- | --- | --- |
| Best-supported assessment | Inspectable merits and defects | Evidence-led judgment | Decisive unresolved condition |
| Strongest favorable reading | The best defensible contribution and support | Favorable interpretation if justified | Assumption it depends on |
| Strongest critical reading | A substantiated decision-relevant objection | Critical interpretation if justified | Repair or answer that resolves it |

The views can agree. If no separate favorable or critical case is supported, say so briefly rather than inventing one. Do not assign hypothetical scores first and force reviewers to defend them. Keep one final scorecard in the report; multiple full scorecards are reserved for an explicitly requested reviewer panel or the existing version-comparison contract.

Use actual independent calls only when permitted and useful. Use `../independent-expert.md` for procedure and honor the applicable `independent_review` preference when set: `off` disables an unrequested additional independent pass; `auto` needs a consequential unresolved judgment or a requested pre-submission check; `on` favors one complete domain-expert reading for a relevant substantial scientific/full review when it adds value. Current instructions and host limits take precedence. An explicit request enables that pass for the task without changing saved preferences. The primary review, evidence verification, and strongest-counterevidence checks remain mandatory within the requested scope in every mode.

For manuscript scientific/full review, use [independent-expert.md](../independent-expert.md): one available GPT-6 instance receives the manuscript and necessary context in an independent host session. This is a concrete implementation of the same optional pass, not another layer. Choose an entire coherent expert reading rather than splitting its scientific judgment into paragraph, method, and score agents. Writing-only review does not automatically invoke it; concept-only judgment still belongs to the idea reviewer.

The first reader receives scope, phase, source materials/version, and applicable criteria without the lead reviewer's verdict, score, generation history, or other candidates. Reuse source extraction, not upstream judgments. Use the short prompt without importing the full report template into its first assessment. Preserve that response before comparison, then check its evidence and map supported concerns into the canonical report; do not request a duplicate fourteen-section report. Label actual model and execution provenance honestly. A single-agent three-view review is not three independent reviewers or empirical consensus. Missing GPT-6 or fresh-context support limits only this extra pass, not the primary review.

Synthesize using the strongest unresolved finding and actual support, not majority vote or a mean that erases a decisive flaw. Refer to the canonical concern IDs; avoid repeating full criticisms in each view. Preserve frozen reviewer roles for an existing version-comparison contract.
