<!-- Adapted from CCFA-Skills (MIT License, Copyright (c) 2026 Chaoyue Li) and ResearchWorld local customizations. -->

# Length Budget Policy

Load for explicit compression, fixed-length drafting, or submission preparation. A new content-first draft follows `materials-to-manuscript.md` and has no page quota.

## Phase Before Budget

Complete the substantive scientific explanation and check alignment before reducing length. A named venue provides an audience and template, not an instruction to shorten the initial draft. An explicit request for a submission-ready or fixed-length paper authorizes fitting after the content check in the same task. A local word-count reduction stays local.

During content-first drafting, fix overflow, broken references, and unreadable formatting, but treat page count as informational. Do not expand or cut text to reach a percentage of a venue limit. Results-pending drafts can be content-complete within their requested scope without being evidence-complete.

## Establish The Actual Constraint

For the fitting phase, determine the target venue, year, track, template, counted sections, main-body limit, and any user exclusions. Verify current official rules through `paper-compile` / venue CFP verification when asserting compliance. A stale local guide can support provisional formatting, not a final page-limit claim.

Record only useful fields in the existing context or project state:

```text
Phase:
Requested length:
Venue / year / track:
Official counted sections:
Protected sections and figures:
Current length and build status:
```

References, appendices, disclosures, acknowledgements, and limitations have venue-specific counting rules. Do not assume universal exclusions or impose a nine-page limit across papers.

## Allocate By Contribution

Assign space to scientific importance and explanatory dependencies, not a fixed section ratio. A benchmark paper needs room for task definition, construction, and evaluation meaning; a method paper needs core computation and learning/inference; theory needs statements and proof ideas; empirical or human-subject work needs its study design and analysis.

Keep these in the main text:

- The scientific question and contribution.
- The observation and mechanism needed to understand the work.
- Definitions and conditions needed to interpret the primary evidence.
- The main empirical result or theoretical statement, when available.
- Material comparison conditions and necessary pointers to supplementary details.

Supporting derivations, full protocols, hyperparameters, extended tables, and secondary analyses can move to a referenced appendix. Delete repetition and irrelevant execution records rather than storing them in an appendix.

## Fit Without Losing Explanation

Use `compression-rules.md`. Remove repeated motivation, generic background, nominal padding, duplicate definitions, and number-by-number narration before cutting mechanisms or evidence interpretation. Preserve the source format and the user's protected sections/figures. Larger cuts need a section-level plan internally; do not repeatedly request approval already given.

If a short paper has a real explanatory gap, add the supported missing explanation. Do not lengthen an adequate paper merely to occupy every page. Do not invent modules, assumptions, citations, experiments, or favorable interpretations. If results are missing, retain the authorized experiment scaffold with `\emptycell` values and no predicted findings.

After cuts, recheck newly adjacent sentences and paragraphs. A removed definition, missing antecedent, unintroduced symbol, or broken connection is a compression regression even if the page count improves. Reconcile abstract, contributions, captions, appendix references, and conclusion where meaning changed.

## Compile And Inspect

When LaTeX tools are available:

1. Compile with the existing build configuration and normal bibliography passes.
2. Inspect counted pages, reference resolution, equation/table overflow, float order, caption readability, and appendix boundaries.
3. Correct actual content/layout problems within the authorized scope.
4. Recompile after relevant changes and inspect affected pages.
5. Stop when the requested content and applicable formatting checks pass, or report the concrete remaining issue.

Do not shrink template fonts or margins to evade limits, add filler to fix float whitespace, or loop without progress. If compilation is unavailable, say `not compiled`; an estimate is not verified compliance.

## Delivery

For a fitting task, report the canonical file, checked length, substantive moves/cuts, and remaining material issues. For a content-first task, report content completion and missing evidence without classifying the draft as underfilled or overfilled against an inactive budget.

---

# Compression Rules

Use this file to reduce length while preserving the paper's story, evidence, and venue fit.

Compression applies when the user requests it, specifies a word/page limit, or requests a submission-ready deliverable. For a new manuscript, complete the content and alignment check in `materials-to-manuscript.md` before fitting. Exceeding an eventual venue limit does not trigger compression during an unconstrained first draft. Use [Establish The Actual Constraint](#establish-the-actual-constraint) above for the active fitting constraint; expand only real explanatory gaps, not empty page area.

## Mode Selection

Quick mode:

- One paragraph, one subsection, local polish, or a simple word-count reduction.
- Do not require a full checklist.
- Preserve facts and numbers exactly.
- Return the compressed text; keep routine risk status internal.

Standard mode:

- Full section, multi-section, full manuscript, page-limit, or camera-ready compression.
- Use an internal content inventory or cut plan when substantive changes need coordination; show it only when requested or needed for an unresolved choice.
- Check claim-evidence preservation.
- Remove redundant wording within the existing compression authorization. Ask only when moving or deleting important scientific content leaves a strategic choice that the user's instructions do not resolve.

If a draft is only slightly over budget (<= 10%), first compress wording, repeated motivation, and low-value background. If it is substantially over budget (> 10%), create a section-level cut plan before rewriting.

## Compression Hierarchy

Cut in this order:

1. Repeated motivation.
2. Generic field background.
3. Unnecessary adjectives and promotional phrasing.
4. Duplicate definitions.
5. Overlong transitions.
6. Implementation details that can move to appendix.
7. Secondary experiments or extended analyses that can move to appendix.
8. Low-impact related work sentences after the closest work is covered.
9. Optional caveats that duplicate the Limitations section.

Protect:

- Central problem and root challenge.
- Core insight and method mechanism.
- Claims tied to contributions.
- Numbers, metrics, datasets, and baseline names.
- Limitations that bound overclaiming.
- Reproducibility details required by the venue.
- Ethics, threat model, or user-study details when required.

## Appendix/Delete Decision

Move to appendix when:

- The material is important for audit but not needed for first-pass understanding.
- It is extended derivation, proof detail, extra tables, hyperparameters, implementation detail, or secondary analysis.
- The main text already states the takeaway.

Delete when:

- The material repeats an earlier point.
- The claim is unsupported and not essential.
- The wording is generic venue boilerplate.
- The citation is background-only and not needed for positioning.
- It asserts unsupported certainty or repeats an empty assurance; retain synthesis, emphasis and broader significance that follows from the paragraph.

Ask once for a material unresolved choice after completing unaffected compression, for example:

```text
The two main comparisons cannot both fit at readable size. Which should remain in the main text, [comparison A] or [comparison B], with the other preserved in the appendix?
```

Reuse any applicable prior choice or authorization, including aggressive deletion, appendix-only compression, or camera-ready condensation. Removing repeated wording needs no new permission; preserve essential science and required disclosures.

## Venue Style

AI/ML/CV/NLP:

- Keep the problem, insight, method mechanism, and evidence summary visible.
- Compress background and low-impact related work first.
- Keep ablation and baseline rationale clear enough to interpret the comparisons.

DB/systems/networks:

- Keep workload, deployment assumptions, architecture, bottleneck, and end-to-end results.
- Move lower-level implementation and extra sensitivity studies to appendix if needed.

Security:

- Keep threat model, assumptions, guarantees, and ethics/disclosure scope.
- Do not compress away boundary conditions.

HCI:

- Keep research questions, participant/procedure essentials, analysis method, and claim scope.
- Move instrument details or long coding examples to appendix.

Theory/PL/FM:

- Keep theorem statement, assumptions, proof idea, and relation to prior bounds.
- Move proof details but not proof roadmap.

## Sentence-Level Moves

- Replace broad openings with specific problem statements.
- Merge citations that support the same contrast.
- Convert repeated clauses into one scoped claim.
- Use one term consistently rather than alternating synonyms.
- Prefer "because" and "therefore" relations over long rhetorical bridges.
- Replace verbose contribution bullets with claim + evidence pairs.
- Remove empty defensive padding and repair unexplained labels or punctuation-heavy chains before cutting substantive content. Preserve meaningful hedges, conventional author voice, and qualifications attached to a claim.
- Preserve sentence rhythm; do not compress every sentence into the same short template.

## Risk Labels

Use these labels internally to check preservation; expose only a material unresolved consequence or a requested change record:

- `preserved`: claim/evidence still intact.
- `weakened`: claim was narrowed to match evidence.
- `moved-to-appendix`: detail removed from main flow but still available.
- `deleted`: removed because redundant or unsupported.
- `risk`: compression may harm clarity or auditability.
