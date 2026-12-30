<!-- Adapted from CCFA-Skills (MIT License, Copyright (c) 2026 Chaoyue Li) and ResearchWorld local customizations. -->

# Paper Writing Review Rubric

Use this rubric when reviewing a manuscript from the perspective of writing quality, reviewer readability, format discipline, and idea presentation. This file is not a replacement for scientific validation; it diagnoses how the paper communicates its scientific value.

## Review Dimensions

Assess relevant dimensions qualitatively by default. Use optional individual 1-5 ratings when useful to resolve a judgment or requested by the user. Carry the manuscript phase and assigned scope into the criteria; an internal alignment check does not become a submission assessment.

| Dimension | What To Inspect |
| --- | --- |
| Storyline and motivation | Whether the reader can understand the scientific question, its importance, and how the contribution addresses it, in an order suited to the work. |
| Contribution display | Whether contributions are specific, non-overlapping, evidence-backed, and visible in abstract/introduction/conclusion. |
| Paragraph logic | Whether each paragraph develops a clear point through the actual relation between sentences, with intelligible transitions to adjacent paragraphs. |
| Claim-evidence alignment | Whether claims have the appropriate experiment, proof, citation, or analysis, with wording calibrated to that support. A qualifier alone is not evidence. |
| Method readability | Whether notation, modules, algorithm steps, assumptions, and design choices are introduced in the right order. |
| Experiment narration | Whether tables/figures are introduced before interpretation and the text explains what the observations support, without conflating association and causation. |
| Related-work positioning | Whether the organization explains relevant relationships to closest work; a historical sequence is useful when the development itself matters. |
| Terminology and notation consistency | Whether key terms, symbols, dataset names, model names, and claims stay stable across sections. |
| Prose discipline and voice | Whether scientific objects, actions, and relations carry the explanation; diagnose empty self-defense, unsupported hype, or structure that obscures meaning in context. Preserve informative negation, calibrated uncertainty, useful labels, and necessary mathematics. |
| LaTeX and format discipline | Whether the manuscript follows venue style, references, captions, labels, equations, algorithms, and page/line constraints. |
| Reviewer-facing risk | Whether the writing creates avoidable rejection risks: hidden contribution, exaggerated claim, missing limitation, unclear baseline, or inconsistent story. |

The dimensions describe different aspects of writing, not a fixed weighted objective. Do not assign weights, compute a composite writing score, or determine a risk band from a numerical total. Identify material readability problems and their consequences directly. Mark inapplicable criteria `N/A` and unavailable text `not assessed`. Preserve frozen numerical contracts only for existing requested historical comparisons. Writing evaluation is not an acceptance probability or a judgment of scientific validity.

## Optional Structured Writing Feedback

Use a criterion table only when it helps resolve a difficult judgment or is requested. A bounded edit does not require a scorecard.

| Dimension | Judgment / optional score (1-5) | Confidence (1-5, optional) | Evidence basis | Concrete repair |
| --- | --- | --- | --- | --- |

When a material problem is identified, name its location, the confusion it creates, and the smallest edit that resolves it. Optional score changes summarize evidence; they are not targets for repeated rewriting.

## Optional Individual Score Anchors

### 5

The section or paper reads like a strong venue submission: the story is precise, claims are supported, transitions are natural, figures/tables carry evidence, and formatting does not distract.

### 4

Readable and coherent, with one or two local issues in emphasis, evidence alignment, or consistency.

### 3

Understandable but not review-ready. A strict reviewer can follow the work, yet the presentation leaves avoidable doubts about contribution, motivation, evidence, or scope.

### 2

Hard to review fairly. The writing hides the actual contribution, mixes claims, breaks logical order, or leaves major claims unsupported.

### 1

Submission-risk level. The manuscript is incoherent, format-noncompliant, internally inconsistent, or impossible to evaluate from the provided text.

## No-Filler Deduction Format

Use the scoped finding/evidence conventions in [the review entrypoint](../../SKILL.md) for material issues. The following questions help explain actual findings; they do not require a removed fixed-format report or a second mandatory finding format:

```text
Location:
Problem:
Why a reviewer deducts:
Concrete edit:
Expected effect:
```

Do not write "improve clarity", "strengthen motivation", "add details", or "polish language" without naming the exact sentence/paragraph role, missing information, and edit action.

## Prose Anti-Pattern Deductions

Apply [the current prose guardrails](../../../paper-write/references/prose-quality-guardrails.md). Inspect the following signals in context and retain a deduction only when an actual consequence for meaning, support, or readability is established. A phrase match does not establish a scientific or writing defect:

- Empty self-defense or promotional framing that replaces the actual contribution; an accurately described incremental contribution must remain accurately described.
- `Q1`/`C1`/`RQ1`-style labels that displace explanation or leave the reader decoding undefined references; useful study identifiers can remain.
- Abstracts dominated by numbers before the task, gap, insight, and method are clear.
- Dense theorem, formula, or notation blocks with no explanation of why they matter.
- Excessive quotation marks, colons, dashes, slash stacks, arrows, or custom symbols replacing natural transitions.
- Manuscript narration that displaces the scientific object and operation; conventional attribution alone is not a defect.
- Repeated concepts or inconsistent terms that make the argument feel mechanically generated.
- Mechanically repeated sentence structures that obstruct emphasis or reading; useful procedural or comparative parallelism can remain.
- Abstract ability labels with no described operation, repeated contrasts without a real comparator, or added qualifiers with no relevant condition. Preserve genuine technical terms, comparisons, and evidence boundaries.

## Writing Review Panel

Use the relevant perspectives below within the standard report. Call them independent only when separate reviewer calls were actually performed:

- **Storyline reviewer:** checks whether the actual question, contribution, and findings form a coherent argument without imposing a fixed progression.
- **Skeptical reviewer-reader:** checks where the prose makes the work look weaker, more incremental, or less supported than it is.
- **Claim-evidence reviewer:** checks unsupported, over-broad, or misplaced claims.
- **Paragraph-logic reviewer:** checks topic sentences, paragraph jobs, transitions, and redundancy.
- **Venue-style reviewer:** checks target-venue expectations, contribution display, and figure/table narration.
- **LaTeX/format reviewer:** checks captions, labels, equations, algorithms, references, anonymity markers, and page-risk signals.

Consolidate useful role observations inside the fixed writing profile. The following fields are available when they add distinct evidence; no per-role score, repair, or predicted movement is required:

```text
Role:
Writing score tendency:
Confidence:
Main readability gain:
Main reviewer-confusion risk:
Evidence basis:
Concrete edit:
Resolution condition, if a concern remains:
```

Do not force praise or criticism. If a role finds the section acceptable on its axis, state why and move to the next role.

## Writing-Only Boundaries

- Do not invent results, citations, baselines, or theorem claims.
- Do not silently rewrite the idea. When a scientific claim is too strong for the evidence, recommend weakening, qualifying, moving, or requesting evidence.
- Do not reward extra caution by itself. Identify the missing support or misleading implication before recommending a qualification; equally flag unnecessary qualifiers that obscure an adequately supported contribution. Preserve sentence-final synthesis, emphasis, and broader significance; do not penalize a rhetorical ending just because it adds no new measurement or uses a familiar phrase. Judge whether it follows from the paragraph and preserves the distinction between a prospective implication and an observed result.
- Do not give acceptance probabilities. Report writing risk and likely reviewer confusion.
- If the user asks for actual rewriting, follow CCFA handoff mode before using `paper-write`.

---

# Paragraph Review Protocol

Use this file to inspect paragraphs during full-paper or section-level writing review, and for explicit "逐段审稿" requests. Follow the user's requested scope and the adaptive output conventions in [the review entrypoint](../../SKILL.md); paragraph inspection does not require a second report or complete paragraph ledger.

## Segmentation

Assign stable IDs before reviewing:

```text
Abstract-P1
Intro-P1
Intro-P2
Related-P1
Method-P1
Experiments-P1
Conclusion-P1
Appendix-P1
```

If line numbers are available, include them. If the user provides TeX source, use section commands and blank lines to identify paragraphs. If the user provides pasted text, segment by headings and paragraph breaks.

## Per-Paragraph Review

For each paragraph, inspect:

1. Role: hook, problem, gap, claim, method overview, evidence, limitation, transition, related-work contrast, result interpretation, or summary.
2. Main message: what one sentence should the reviewer retain?
3. Fit: whether the paragraph belongs in this section and whether its position is correct.
4. Logic: whether sentences follow a cause-effect, general-to-specific, claim-to-evidence, or contrast structure.
5. Evidence: whether claims are supported or need citation/result/qualification.
6. Redundancy: whether content repeats earlier material or belongs in appendix.
7. Prose discipline: whether empty defensive framing, unexplained labels, notation, punctuation, or unsupported hype obscures the meaning. Conventional author voice, connected compound sentences, and regular rhythm are not defects by themselves.
8. Edit action: keep, reorder, split, merge, cut, move, qualify, expand, or rewrite.

## Explicit Paragraph Review Table

When the user explicitly requests paragraph-by-paragraph output, include a table like:

```text
ID:
Current role:
Reviewer takeaway:
Main problem:
Concrete edit:
Severity: critical / major / minor, or no issue
```

For that explicit request, do not replace the table with a generic section summary. Otherwise, place consequential located findings in the fixed writing profile and do not append an extra per-paragraph table.

## Severity By Consequence

Use the same `critical / major / minor` scale as the fixed finding record. `critical` means an established problem defeats the central argument or makes its essential meaning unreliable; `major` means it materially obstructs understanding or support for an important claim; `minor` means a local clarity or presentation issue. A sound paragraph has no issue, not a compulsory minor finding. In writing-only review, do not infer a scientific defect from wording alone; state the observed communication problem and keep scientific judgments within the requested scope.

Inspect these signals in context and assign severity only after establishing their actual consequence:

- the paragraph claims the central contribution but does not specify the novelty;
- the paragraph makes a strong empirical claim without a result/table/figure reference;
- terminology changes in a way that changes the meaning of the contribution;
- the paragraph breaks the paper's story line or contradicts another section;
- labels, dense formulas, or punctuation chains obscure the actual logic; useful defined labels and necessary mathematics are not defects;
- third-person manuscript narration or defensive phrasing displaces a concrete argument; conventional voice or an evidence-backed qualification is not automatically a problem;
- a related-work paragraph omits the closest comparison axis;
- a method paragraph introduces notation after using it;
- an experiment paragraph reports numbers without explaining what they support;
- a limitation or assumption is hidden after a broad claim.

Do not promote a phrase match or material outside the supplied reading scope into a major or critical concern. A verified unsupported claim in the inspected manuscript can still be consequential; missing inputs alone establish a coverage limit. For consequential findings, inspect relevant supplied appendices and use the fixed finding record's evidence and countercheck requirements before retaining the concern.

## Output Discipline

When the manuscript is long, prioritize all abstract/introduction/conclusion paragraphs, all contribution paragraphs, all method-definition paragraphs, and all experiment-result paragraphs. For explicit paragraph reviews, lower-risk paragraphs may receive compact grouped comments with IDs. For default reviews, report the consequential findings once in the fixed profile and keep routine checklist completion internal. State the actual reading scope when coverage is incomplete.

---

# Writing Review Checklists

Use this file to prevent omissions during manuscript writing review, paragraph-by-paragraph writing review, LaTeX/format audit, and writing revision planning.

## Intake Checklist

- Target venue, year, track, and paper type are stated, or generic CS conference writing review is explicitly assumed.
- Manuscript scope is stated: abstract only, section, main paper, full paper, appendix, TeX source, reviews, or revised draft.
- Requested mode is selected: quick writing scan, standard writing review, paragraph-by-paragraph review, LaTeX/format audit, consistency audit, or revision planning.
- Missing materials that affect confidence are named.
- Current-year official rules are checked when the user asks for latest policy, page limits, templates, anonymization, or compliance.

## Full Writing Review Checklist

- The paper's intended story is summarized in one sentence.
- Abstract, introduction, contribution list, headings, figures/tables, and conclusion are read before local paragraph comments.
- Contributions are stated as the paper claims them and checked for specificity, overlap, and evidence support.
- High-impact paragraphs receive IDs and local diagnoses.
- Paragraph issues are tied to role, takeaway, logic, evidence, redundancy, and concrete edit action.
- Global motivation and problem-gap-root-challenge chain are checked.
- Claim-evidence alignment is included for major claims.
- Apply the relevant writing criteria and actual evidence coverage using [the review entrypoint](../../SKILL.md); no-score requests receive qualitative judgments, not a forced fixed profile.
- Reader perspectives are consolidated inside the writing profile; label them independent only when separate calls were permitted and actually performed.
- Terminology, notation, datasets, models, and contribution wording are checked across sections.
- Prose quality guardrails are checked in context: defensive/incremental framing, label-heavy shorthand, number-only abstracts, formula dumping, third-person manuscript voice, punctuation-driven structure, unsupported hype, or overlong compound sentences are diagnostic signals only when they harm the argument or its clarity. Preserve necessary qualifications, standard notation, and useful structure.
- Related work is checked for closest-work positioning, not citation-list volume.
- Figures/tables/captions/equations/algorithms are checked when present.
- LaTeX/source/template issues are checked when source or snippets are available.
- Weaknesses use the fixed finding record's `critical / major / minor` severity based on actual consequences and are converted into concrete revision actions; a word or style pattern alone cannot determine severity.
- Routine checklist completion stays internal. Use the fixed writing profile without appending a separate checklist-status report or paragraph table unless the user requests one.

## Paragraph-By-Paragraph Checklist

- Paragraph IDs are assigned by section.
- Each high-impact paragraph has a current role and desired reviewer takeaway.
- A paragraph is flagged when its combined roles obscure its main message or logical progression; a coherent paragraph may serve related roles.
- Unsupported claims are tied to the exact missing citation/result/proof/example/qualification.
- Repeated material is marked as cut, merge, move, or appendix candidate.
- Transitions between paragraphs are checked for causal order.
- Sentence rhythm and syntax are checked so paragraphs do not become mechanically uniform.
- Edit actions are concrete: keep, reorder, split, merge, cut, move, qualify, expand, or rewrite.

## LaTeX / Format Checklist

- Template/class/style and anonymity/camera-ready mode match the stated venue when known.
- Sectioning, abstract, appendix, acknowledgments, bibliography, and supplemental material follow the expected structure.
- Labels, refs, citations, and bibliography commands are checked for missing, duplicate, or stale items.
- Figures and tables have readable sizing, self-contained captions, and text references.
- Equations and notation are introduced before use and remain consistent.
- Algorithms use variables that match the method text.
- Manual spacing hacks, excessive resizing, and style-breaking overrides are flagged.
- Compilation status is stated as compiled / inspected only / not available.

## Quick Writing Scan

When the user requests a quick diagnosis, give a brief scoped answer using [the review entrypoint](../../SKILL.md). State material coverage limits and locate actual confusion, risks and useful edits without imposing five numbered sections or a competing quick-scan report.

## Revision Planning Checklist

- Every material writing weakness has a revision action.
- Each action has a fix class: writing-fixable, structure-fixable, claim-qualification, citation/positioning, figure/table, LaTeX/format, compression, requires-new-result, accepted-limitation, or venue-mismatch.
- Actions requiring new experiments, proofs, baselines, or studies are separated from writing-only fixes.
- Required edits identify where to revise.
- Claims to weaken, move, support, or remove are listed.
- Risk-reduction condition is tied to reviewer confusion or format compliance.

## Scientific Review Redirect

Select scientific/full mode in this same skill only when scientific assessment is requested. Writing scores, reader perspectives, or writing-risk assessment alone do not expand writing-only scope. Concept-only judgment remains with `research-review` (idea review).

## Optional Checklist Status

Use the following only when the user requests an audit checklist or completion ledger. In the default writing profile, place material coverage limits in its scope field and unresolved findings in the relevant concern/action fields; do not add a status section.

```text
Checklist status:
- Venue/assumptions:
- Reading scope:
- Quantitative scorecard:
- Writing-review panel:
- Paragraph IDs:
- Storyline:
- Prose quality:
- Claim-evidence:
- Consistency:
- LaTeX/format:
- Revision actions:
- Unresolved:
```
