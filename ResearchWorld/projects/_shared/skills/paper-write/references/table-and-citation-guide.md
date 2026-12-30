<!-- Adapted from CCFA-Skills (MIT License, Copyright (c) 2026 Chaoyue Li) and ResearchWorld local customizations. -->

# Table Style Guide

Use this file for LaTeX result, configuration, ablation, and comparison tables. Venue requirements and the user's established layout take precedence over these defaults.

## Golden Rules

1. Prefer a clear layout without vertical rules unless the required or established style uses them.
2. Prefer `\toprule`, `\midrule`, `\bottomrule` from `booktabs` for horizontal rules when compatible with that style.
3. Align comparable quantities at a precision supported by their source values. Preserve meaningful small values, thresholds, intervals, and significant digits; appearance must not change the reported result.
4. Give each table a clear purpose; related comparisons can share grouped columns. Do not split a table solely to enforce a message count.
5. Follow the required caption placement and state the setting and any supported takeaway.

## Required Packages

```latex
\usepackage{booktabs}
\usepackage{array}
```

Optional but recommended for complex tables:

```latex
\usepackage{multirow} % for cells spanning multiple rows
\usepackage{makecell} % for multi-line header text
\usepackage{siunitx} % for number alignment on decimal point
```

## Minimal Example: Two-Column Table

```latex
\begin{table}[t]
 \centering
 \caption{Final translation quality on the test set.}
 \label{tab:example}
 \begin{tabular}{l r}
 \toprule
 Model & BLEU \\
 \midrule
 Transformer (base) &27.3 \\
 Transformer (big) &28.4 \\
 Previous best &26.0 \\
 \bottomrule
 \end{tabular}
\end{table}
```

## Three-Column Table With Mixed Content

```latex
\begin{table}[t]
 \centering
 \caption{Comparison of sequence modeling layers. $n$: sequence length; $d$: model dimension.}
 \label{tab:complexity}
 \begin{tabular}{l c c}
 \toprule
 Layer Type & Complexity & Max Path \\
 \midrule
 Self-attention & $O(n^2 \cdot d)$ & $O(1)$ \\
 Recurrent & $O(n \cdot d^2)$ & $O(n)$ \\
 Convolutional & $O(k \cdot n \cdot d^2)$ & $O(\log_k n)$ \\
 \bottomrule
 \end{tabular}
\end{table}
```

Key points:
- Second column (math) uses `c` for centering — consistent with the `l` column.
- Units or variable definitions go in the caption, not repeated in every cell.
- `\midrule` separates header from body; no extra rules between body rows.

## Table With Sub-Headers (Grouped Columns)

```latex
\begin{table}[t]
 \centering
 \caption{Transformer configurations used in experiments.}
 \label{tab:config}
 \begin{tabular}{l c c c c c}
 \toprule
 & $N$ & $d_{\text{model}}$ & $d_{\text{ff}}$ & $h$ & $P_{\text{drop}}$ \\
 \midrule
 Base &6 &512 &2048 &8 &0.1 \\
 Big &6 &1024 &4096 &16 &0.3 \\
 \bottomrule
 \end{tabular}
\end{table}
```

To add a grouped header row, insert a second header line before `\midrule`:

```latex
 \toprule
 & & \multicolumn{3}{c}{Dimensions and heads} & \\
 \cmidrule(lr){3-5}
 & $N$ & $d_{\text{model}}$ & $d_{\text{ff}}$ & $h$ & $P_{\text{drop}}$ \\
 \midrule
```

Use `\cmidrule(lr){3-5}` (with small left/right trim `(lr)`) instead of `\cline` for partial horizontal rules.

## Handling Narrow Columns

For visible overflow or poor spacing, choose an appropriate fix below. Inspect compiler warnings in the rendered table; an underfull hbox alone is not a defect.

1. **Abbreviate**: shorten headers to an abbreviation and expand in the caption or table note.
2. **Adjust widths**: give long labels enough space while retaining readable numeric columns.
3. **Allow ragged-right**: use `p{2.5cm}` with `\raggedright`:

```latex
\usepackage{array}
% In preamble:
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}}
% In table:
\begin{tabular}{l P{3.0cm} P{3.5cm}}
```

4. **Rotate wide headers**: use `\makecell` or `\rotatebox`.
5. **Handle long identifiers**: allow appropriate breaks or use an explained abbreviation. Reduce font size only when the template permits it and readability remains adequate.

## Number and Precision Rules

| Situation | Rule |
| --- | --- |
| Metrics (BLEU, accuracy, F1) | Use a consistent precision for comparable measurements when supported by their sources |
| Standard deviations | `$\pm$` notation: `27.3 $\pm$0.2` |
| Percentages | Use `\%` and align: `87.3\%` |
| Large integers | Use commas or scientific notation consistently |
| Zero and small values | Distinguish an exact zero from a rounded value or reporting threshold; use scientific notation when needed |
| Mixed quantities | Format each quantity according to its units and supported precision; never round the entire table by majority convention |

## Bold Best Results

Use `\textbf{}` to highlight the best result in each column:

```latex
\textbf{28.4} % best BLEU
```

Alternatively, underline second-best with `\underline{}`. Do not bold AND underline — pick one convention and apply it consistently.

## Column-Width Awareness

Read the actual template and enclosing environment. Use the available `\linewidth`, `\columnwidth`, or `\textwidth` as appropriate, not a fixed width inferred from the conference name. Inspect the rendered table before changing font size or layout.

## Tables Too Wide for the Column

Choose among these options according to the actual layout:

1. **Shorten or wrap headers** while keeping terminology understandable.
2. **Adjust column widths and spacing** without crowding the values.
3. **Use `table*` in a two-column layout** when a full-width float is appropriate.

```latex
\begin{table*}[t]
 \centering
 \caption{Full comparison across all benchmarks.}
 \label{tab:wide}
 \small
 \begin{tabular}{l c c c c c}
 \toprule
 ...
 \end{tabular}
\end{table*}
```

4. **Reduce font size** only if permitted and still readable.

## Captions

Follow the venue and established user style for caption placement. State the content and necessary setting; include a takeaway only when results support it. The following is a functional example, not a required three-sentence pattern:

```latex
\caption{What is shown. Condition or setting. Main takeaway or notable finding.}
```

Examples:

- **Weak**: `\caption{Results.}` — says nothing.
- **Good**: `\caption{Translation quality (BLEU) on WMT2014 English-German newstest2014. The Transformer big model outperforms the previous best single-model result by2.4 BLEU.}`
- **Concise**: `\caption{Translation quality (BLEU) on WMT2014 English-German.}` — states what and where.

## Table Notes

Use `\multicolumn` to add notes below the table body:

```latex
\bottomrule
\multicolumn{2}{p{0.9\columnwidth}}{\small \textit{Note:} All values are single-model results without ensembling. Bold indicates best in column.}
\end{tabular}
```

## Table Placement

- Use `[t]` (top) for most tables — places the table at the top of a page.
- Use `[h]` only for very small inline tables; LaTeX will convert it to `[ht]`.
- Use forced placement only when compatible with the template and inspected layout.
- Inspect float order and its relationship to the discussion; correct distant or misleading placement without overriding venue constraints.

## Quick Checklist Before Submitting

- [ ] Table rules match the required or established style; use `booktabs` defaults where appropriate.
- [ ] Comparable numbers align without hiding meaningful differences or implying unsupported precision.
- [ ] Caption placement is correct; its scope and any conclusion match the available evidence.
- [ ] Each table has a clear scientific purpose.
- [ ] Any best-result emphasis uses actual comparable measurements and a consistent convention; unknown cells are not ranked or highlighted.
- [ ] Column alignment is logical: `l` for text, `c` for equal-width symbols/math, `r` for numbers.
- [ ] No visible overflow, overlap, or distracting spacing remains; warnings have been inspected in context.
- [ ] Table width and font size are readable in the actual layout.

---

# Citation Workflow

Use this reference when a draft needs literature support or citation changes. A verified existing bibliography and inspected sources are reusable evidence; a new paragraph does not require a new search for the same paper.

## Evidence Before Citation Counts

Every substantive claim about prior work needs an appropriate source. Cite the closest work, borrowed mechanisms, external datasets, benchmarks, metrics, and relevant foundations. Define the current work's own task, resource, or metric directly and cite its actual predecessors when applicable; it does not need a fictitious external source. Judge coverage by the argument, not reference quotas. An abstract or conclusion needs citations only when its content or venue convention calls for them.

## Workflow

1. Locate citation needs in the changed passage or planned section. Inspect the existing bibliography and current source notes first; preserve citation keys. Group unresolved needs by source identity or technical question rather than searching separately for each sentence.
2. Reuse previously verified entries and inspected supporting passages when their source version and claim remain applicable. New claims, changed paper versions, or final current-policy decisions require the relevant recheck. Bibliographic existence alone does not establish support for a statement.
3. For an unresolved known work, retrieve its official/proceedings page or metadata from DBLP, Crossref, Semantic Scholar, or arXiv as appropriate. For an unresolved topic, request targeted retrieval from `research-survey` with the exact support needed. Batch independent public-safe searches and deduplicate by stable paper identity before deeper reading.
4. Inspect the primary source passage that supports the intended claim. Record source identity/version and page/section location in the existing evidence notes only when persistence is useful. Do not paste entire abstracts or extracted papers into every writing handoff. Supplied-evidence-only and no-browsing requests retain unresolved references explicitly; never invent titles, authors, entries, or measurements.
5. Obtain accurate metadata: authors, title, year, publication/source, and DOI or stable URL as available. Prefer the verified publication version when appropriate. Preserve complete author lists rather than manufacturing an `et al.` author field. An unresolved field remains unresolved.
6. Update the existing bibliography in a batch after validating candidate entries. For new keys, use the project's convention or `<firstauthor><year><first-title-word>`. Keep a single canonical bibliography for a new project unless its template needs another arrangement; preserve established multi-file projects. Reuse an existing key for the same paper and do not delete unrelated uncited entries during ordinary drafting.
7. Insert citations naturally, usually making the scientific finding, method, or dataset the subject. Author-name subjects are appropriate when attribution itself matters; avoid a paper-by-paper catalogue, not author names categorically. Group works by a real shared idea. Repeat citations where needed for unambiguous attribution; do not merge unrelated claims merely to suppress a repeated key.
8. Check changed citation keys against the bibliography and verify support for the changed claims. For a full manuscript, check overall relevant coverage. Run the existing bibliography build when compiling the paper or diagnosing a bibliographic error, not after every inserted reference.

## Missing Support And Handoffs

Keep unresolved source needs in the delivery note or an existing authorized evidence record, naming the affected passage and support needed. Do not put `TBD` in manuscript prose, create fake citation keys, or turn a missing citation into generic caution. If the user explicitly requests visible citation placeholders in an internal draft, use a clear descriptive marker, not a fabricated bibliography entry. Without support, do not present a prior-art assertion as verified; continue independently supported writing.

For requested broad discovery use `research-survey`; for citation-context or existing metadata audits use `integrity-audit`; for final package builds use `paper-compile` / venue CFP verification. Necessary steps inside an authorized combined workflow continue under shared handoff rules. A routine paragraph edit does not automatically trigger a separate full bibliography audit.

## Acceptance

The requested claims have verified support or explicit unresolved status; every inserted key resolves; source versions and attribution remain accurate; no unrelated entries or manuscript structure were changed. Deliver the revised prose and bibliography changes, with concise evidence gaps only when material. Do not include an extra citation-density report unless requested.

---

# Writing Checklists

Use this file to prevent omissions during planning, drafting, revision, score-risk auditing, and final readiness checks. Choose the depth of the checks from the requested scope and risks. For writing tasks, this checklist is usually internal. Show checklist status only when the user asks for audit/rationale, when the output feeds another CCFA skill, or when an unresolved risk affects reliability.

## Quick Mode Checklist

Use this for one paragraph, one small subsection, or single-pass polish:

- Venue or style assumption is clear enough for the local edit.
- Paragraph or subsection role is identified.
- Technical meaning, results, datasets, baselines, and conclusion direction are preserved.
- Local claims accurately express supplied evidence; retain justified uncertainty without reflexively softening every result.
- No citation, result, experiment, or reviewer impact is invented.
- Prose follows `prose-quality-guardrails.md`: no empty defensive framing or structure that obscures meaning; useful labels, mathematics, numerical findings, and author voice remain.
- Short edited prose follows Humanization's selected punctuation and rhythm preferences; remove empty throat-clearing, forced triads, synonym cycling, or needless repeated templates.
- Full paper storyline, full score-risk loop, and final-readiness checks are skipped unless the user requests standard mode.

Visible output default: put the revised text first and preserve the user's original Markdown/LaTeX/citation format. Use this compact status only when useful:

```text
Mode: quick
Local checks:
Skipped standard checks:
Unresolved:
```

## Standard Mode Checklist

Use applicable remaining sections for substantial writing, score-risk work, or final readiness. Passing a bounded contribution to another CCFA skill does not by itself require the whole checklist; retain the actual scope and relevant dependencies.

## Intake Checklist

- Draft phase is explicit: content-first, alignment, or requested submission fit. A named venue has not silently imposed an initial page quota.
- Supplied research documents have been read by their actual roles; proposed designs, confirmed procedures, examples, target statistics, and observed results are distinguished.
- Results-pending scope is honored: complete the supplied experimental scaffold unless the user explicitly requests an empty experimental section.
- Target venue, track, and paper type are known when relevant. Preserve a supplied format; for a new LaTeX paper without a venue use the disclosed NeurIPS format fallback. Apply the custom format only when requested or established.
- Deadline pressure and desired output granularity are known: plan, rewrite, line edit, review, or final check.
- Available materials are listed: manuscript, appendix, figures, tables, reviews, code, experiments, references, style exemplars.
- Missing materials that affect confidence are named.
- Claims that cannot be verified from provided materials are not treated as facts.

## Venue And Style Checklist

- When a CCF-A target is named, verify the venue and applicable edition with the current authoritative list.
- Venue expectations are selected from `venue-adapters.md`.
- Preserve non-LaTeX prose, supplied templates, and requested custom formats. Activate `custom-format/default-user-format.md` only when requested or established; non-LaTeX output alone does not select it.
- For a new LaTeX manuscript without a usable target template, use the disclosed NeurIPS format fallback. A missing local venue guide does not override a supplied template; route final rule verification to `paper-compile` / venue CFP verification when compliance is requested.
- Exemplar cards are used only for writing moves, not wording or technical content.
- Venue-specific evidence package is visible: baselines, ablations, proof, user study, systems evaluation, security threat model, visual evidence, or theory proof as appropriate.

## Global Story Checklist

For a substantial manuscript, check the scientific relationships relevant to its contribution. The following chain is a useful method-paper pattern, not a mandatory sequence for every section, benchmark, proof, or empirical study:

```text
task -> gap -> root challenge -> insight -> method mechanism -> evidence -> supported implication
```

Check:

- The problem is concrete enough for the venue's audience.
- The gap explains why prior work is insufficient.
- The root challenge is technical, scientific, empirical, or human-centered, not just "existing methods fail."
- The insight explains why the proposed method should work.
- The method mechanism connects to the insight.
- The evidence package tests the central claim.
- Material assumptions and observed limitations are retained at the relevant location; no generic caveat is required.
- Related motivations and observations form a coherent theme without being collapsed into one module or mechanically forced into one insight.

## Section Revision Checklist

- The section role is named before revision.
- Each paragraph has one main message.
- The paragraph makes its message recoverable in a natural order; a useful transition or definition may precede its main claim.
- Terminology is stable across sections.
- Previously defined concepts are not repeated without adding new logic.
- Transitions show cause, contrast, consequence, refinement, or example.
- Sentence structure makes the relationships and emphasis clear; length variation is not a target.
- Figures and tables are introduced before interpretation.
- Captions explain the depicted quantities or relationships and the scientific point of the comparison.
- The section ends with the intended next-step logic when appropriate.

## Prose Quality Checklist

Use with `prose-quality-guardrails.md` before calling a draft polished:

- The manuscript develops the authors' scientific argument. Conventional manuscript voice is acceptable; commentary about imagined reviewers does not replace the explanation.
- The abstract contains task, gap, insight or method, evidence, and scope; it is not a column of numbers in sentence form.
- Question or claim labels support navigation when useful and defined; they do not replace the explanation with shorthand.
- Equations, theorems, and symbols are introduced with their scientific purpose and do not appear as dense blocks without narration.
- Quotation marks, colons, dashes, slashes, arrows, and bracketed labels are not used as substitutes for logical transitions.
- Authored prose follows the punctuation and rhythm priority in `../../research-review/references/writing-review/anti-ai-and-rhythm.md`; its restrained em-dash preference has no default numeric quota.
- Throat-clearing openers are removed when the following clause can stand directly.
- Contributions and arguments use their natural number of parts instead of forced three-item lists.
- Canonical technical terms remain stable; near-synonyms are not rotated for surface variety.
- Repeated wording is changed only when it adds no information or obscures the argument; retain useful procedural or comparative parallelism.
- Split sentences when unrelated thoughts or ambiguous modifier scope impede reading; preserve a connected claim and its reason or qualification.
- Canonical terms are used consistently across abstract, introduction, method, experiments, and conclusion.
- Strong claims avoid hype and are scoped to available evidence.
- Each paragraph progresses by cause, contrast, refinement, example, or consequence.
- Literal sentence and paragraph links are readable; nouns, variables, references, and comparators do not appear without introduction.
- Manuscript narration expresses actual relationships, preserves useful procedure numbering, and avoids uncommon synonym substitutions, empty execution narration, and ambiguous technical promises.

## Claim-Evidence Checklist

For every major Abstract, Introduction, and Conclusion claim:

```text
Claim:
Location:
Evidence:
Evidence type:
Support level: strong / adequate / weak / absent
Required action:
```

Rules:

- Supported claims may be sharpened.
- Weakly supported claims must be narrowed or tied to stronger evidence.
- Unsupported claims must be removed, weakened, or marked as requiring new evidence.
- Evidence hidden only in the appendix must be signposted in the main text.

## Reviewer-Risk Checklist

Use only for requested review-related revision or concrete evidence gaps, not as a source of hypothetical objections for ordinary writing. Scan applicable issues:

- unclear contribution,
- weak novelty positioning,
- missing or stale related work,
- significance unclear for the venue,
- unsupported central claim,
- weak baseline,
- missing ablation, proof, user study, or system evaluation,
- unfair protocol or metric,
- reproducibility gap,
- figure/table readability issue,
- overclaim,
- generic limitation,
- ethics or responsible-research issue,
- venue mismatch.

## Review-Driven Revision Checklist

Use [review-driven-revision.md](review-driven-revision.md) for supplied review findings. Use `research-review` for scientific or writing review when requested or needed within the authorized task, with the shared handoff boundaries. Use the relevant owner when a material blocker is missing prior art, evidence design or requested page fitting.

- Supplied findings are mapped to actual passages and their scientific basis; a speculative objection does not become a revision requirement.
- Each necessary action has its relevant owner; writing fixes remain distinct from new evidence, research decisions and requested page fitting.
- Existing reviewer scores are used only when relevant to the request. The writer does not invent a likely score, require a target score or promise score movement.
- Affected findings and dependencies are checked after revision. A concern closes when its defect is resolved, without a fresh full review of unchanged content.

## Final Readiness Checklist

For a content-first draft, use `materials-to-manuscript.md` to check substantive completeness and alignment. Intentionally absent results do not block drafting, but must not be represented as evidence. Inspect summaries, contributions, captions, and conclusion for dependent claims; use `\emptycell` values without fabricated trends, ranks, or analysis. The deliberate `results_pending_draft=on` mode may complete marked conditional analysis under the results-pending contract; its whole-draft alignment pass remains mandatory. Keep specific missing inputs in the delivery note. Do not invoke page fitting or submission scores for this check.

For a final submission-readiness request, do not call the paper ready until:

- The target venue/custom format is clear.
- The global story is internally consistent.
- Contextual prose checks leave no unresolved material obstruction to the scientific explanation.
- `scripts/check_prose_quality.py` candidate locations have been reviewed in context. Correct defensive prose and punctuation violations; keep justified scientific language. A warning-free `--strict` run is not required for publication readiness.
- Central claims have visible support.
- Closest prior work and strongest baselines are handled.
- Venue-specific evidence is visible in the main paper.
- Limitations are honest and bounded.
- Reproducibility and ethics details are present where relevant.
- No high-severity issue remains unlabeled.
- Return the requested prose or files first. Mention only material unresolved evidence or requested validation; omit routine process reports.

## Minimal Checklist Status

Use this compact status only when the user requests checklist or review status. Ordinary writing returns the requested prose, without a status block. Omit inapplicable fields:

```text
Checklist status:
- Venue/style:
- Storyline:
- Section roles:
- Prose quality:
- Claim-evidence:
- Reviewer risks:
- Score-risk:
- Final readiness:
- Unresolved:
```
