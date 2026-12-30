# Survey & Review Paper Workflow (arXiv / IEEEtran Lane)

Use when writing or repairing a survey, review, or literature-overview paper in LaTeX with verified citations.

## Bundled Scripts (`scripts/`)
- `scripts/bootstrap_ieee_review_paper.py` — scaffold an IEEEtran review paper project
- `scripts/arxiv_registry.py` — maintain verified arXiv citation metadata
- `scripts/validate_paper_issues.py` — validate per-section issues CSV before prose writing

---

# Research Workflow (Concise)

Purpose: build a verified, scoped literature base without over-collecting or drifting off-topic.

## Scope definition
- Clarify topic, intended contribution (survey/benchmark/application), and constraints
- Define the time window (default: 70%+ from the last 3 years relative to the plan as-of date)
- Identify the evaluation focus (metrics, datasets, baselines) only if relevant

## Phases

### Phase 0: Research snapshot (before outline)
**Target: 10-20 key papers**
- Identify core sub-areas and representative approaches
- Build a small “spine” set (foundational + recent flagships)
- Use this snapshot to propose outline, visuals, and clarification questions
- Do not expand to a large pool until scope is approved

### Phase 1: Initial discovery (before writing)
**Target: ~60-120 candidates; expect to cite ~60-80**
- Start from recent surveys and highly cited anchors
- Expand using keywords from the approved outline
- Verify and add to `ref.bib` immediately
- For arXiv candidates, use `arxiv_registry.py` to cache searches/BibTeX and avoid duplicates
- Avoid bulk dumps; prefer incremental, section-driven additions

### Phase 2: Per-section discovery (during writing)
**Target: 8-12 additional papers per section**
- Identify gaps or unsupported claims in the section
- Search, verify, and integrate immediately
- Repeat if gaps remain after drafting

## Keyword expansion (lightweight)
- Start from outline terms, then expand with synonyms and adjacent terms
- Prefer query refinement over broad, low-signal harvesting

## Relevance filter
**Keep** papers that directly support scope, provide essential context, or enable meaningful comparison.
**Reject** papers that are unrelated, unverifiable, redundant, or from low-quality venues.

## Verification protocol (mandatory)
- Search by exact title + first author + year
- Open the source page (venue/arXiv/DOI); confirm title, authors, year, venue
- Only then add to `ref.bib`

## Evidence discipline
- Never fabricate citations or results
- Mark uncertainty as TODO and ask the user
- Use citations for all non-trivial claims

## Quality targets
- 100% verification rate
- 70%+ from the last 3 years
- Zero duplicates or hallucinated citations
- High relevance: every paper supports specific claims

---

# Citation Workflow (Concise)

Purpose: ensure every claim is supported and every BibTeX entry is real, accurate, and verified.

## During writing (iterative)
Trigger additional citations when:
- Starting a new section
- Introducing or comparing concepts
- Making quantitative or factual claims
- Noticing a paragraph with no citations
- Adding/adapting a figure/table/plot that includes externally sourced content (nodes/labels/data/results)

Visual citation rule of thumb:
- Prefer citing sources in the figure/table caption (keeps diagrams readable) or in the immediately surrounding text.
- Put `\cite{}` inside TikZ/node labels only when necessary (e.g., many distinct sourced items and caption would be ambiguous).

Protocol:
1. Identify the exact claim needing support
2. Search by title/author/year
3. Open the source page (venue/arXiv/DOI) and confirm metadata
4. Add to `ref.bib` only after verification
5. Cite immediately in text
   - For arXiv entries, use `arxiv_registry.py export-bibtex` to populate `ref.bib` (stable keys, dedup)

Citation density:
- Never 3 consecutive sentences without citations
- Meet per-section targets in the issues CSV

## Standalone validation (existing project)
1. Extract all `\cite{}` keys from the LaTeX source
2. Compare against `ref.bib` to find missing/orphaned entries
3. Verify every BibTeX entry online and correct metadata
4. Fix or remove invalid entries; summarize changes in chat if requested

## BibTeX hygiene
- Required fields present for entry type
- Special characters escaped; accented names use LaTeX commands
- No duplicates; consistent key format

---

# Writing Style (Concise)

## Clarity and rhythm
- Vary paragraph length (short / medium / long); avoid monotone blocks
- Prefer active voice and concrete verbs
- Keep transitions minimal; let structure carry flow

## Citation density
- Never 3 consecutive sentences without citations
- Use citations for every non-trivial claim or comparison
- Meet per-section targets in the issues CSV

## Tone
- Expert, precise, and evidence-first
- Separate facts from open questions
- Avoid overclaiming; qualify uncertainty

## Avoid
- Wordy fillers ("in order to", "it is worth noting", "due to the fact that")
- Vague claims without evidence
- Repetitive sentence openings

---

# Internal QA (Agent Only)

Purpose: ensure coherence and consistency before delivery. Do NOT create a separate report file unless the user explicitly asks. Record pass/fail notes in the issues CSV.

## Coherence checks
- Outline alignment: each section matches the approved outline and stays in-scope
- Claims supported: every non-trivial claim has a citation
- No new claims in the conclusion
- Terminology consistent across sections

## Citation checks
- 100% of citations verified online before inclusion
- Citation density meets section targets
- BibTeX entries are clean (correct fields, escaped special characters)

## Writing-style checks
- No 3 consecutive sentences without citations (abstracts exempted)
- Rhythm refinement completed in Phase 2.5 (before QA)

## Visual checks
- All figures/tables referenced in text
- Two-column sizing respected; no overflow
- Use double-column spans only when necessary
- Externally sourced figure content includes in-text citations

## Structure checks
- Abstract, keywords, and section order consistent with the template
- Acronyms defined on first use
- Symbols and variables defined before use

## Delivery checks
- Page count within target (main text only): from this skill folder, run `python3 scripts/compile_paper.py --project-dir <paper_dir> --report-page-counts` (requires a bibliography-start label; default `ReferencesStart`) and use "Main text pages (exclude ref-start page)".
- No untracked work: any newly discovered non-trivial task exists as an issue row and is `DONE`/`SKIP` (with a short note if `SKIP`).
- No compilation errors (or LaTeX syntax validated if no compiler)
