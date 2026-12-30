# Shared Citation & BibTeX Tools (`projects/_shared/tools/citation/`)

Executable citation scripts extracted from `citation-management` for shared direct use by `paper-write`, `integrity-audit`, `research-survey`, and `rebuttal`.

## Scripts (`scripts/`)

| Script | Purpose | Example |
|---|---|---|
| `doi_to_bibtex.py` | Resolve DOI(s) via CrossRef/doi.org into clean BibTeX | `python3 scripts/doi_to_bibtex.py 10.1145/...` |
| `extract_metadata.py` | Extract structured paper metadata from DOI/PMID/arXiv/URL | `python3 scripts/extract_metadata.py --doi 10.48550/...` |
| `format_bibtex.py` | Format BibTeX layout without changing field expressions | `python3 scripts/format_bibtex.py refs.bib --output refs_clean.bib` |
| `validate_citations.py` | Validate BibTeX syntax, required fields, duplicates, and DOIs | `python3 scripts/validate_citations.py refs.bib` |
| `search_pubmed.py` | Query PubMed / NCBI E-utilities for biomedical metadata | `python3 scripts/search_pubmed.py "query" --limit 10` |
| `search_google_scholar.py` | Optional Google Scholar lookup (requires optional `scholarly` package) | `python3 scripts/search_google_scholar.py "query"` |

The formatter prints the path to a **new** temporary file by default. `--output` also requires a new path. Sorting and deduplication are opt-in. `--replace-original` requires complete field/entry round-trip checks, unchanged source, and equivalent real PDFLaTeX/BibTeX builds with the stock `plain.bst` in a network-isolated Linux bubblewrap sandbox (system TeX Live required). This does not certify other styles; if verification is unavailable or fails, review a new output instead.

Use `validate_citations.py refs.bib --json` for machine-readable results. `--check-dois` explicitly opts in to network checks of resolver reachability, **not** metadata agreement or claim support.

## Supporting Files

- `references/`: `bibtex_formatting.md`, `citation_validation.md`, `metadata_extraction.md`, `google_scholar_search.md`, `pubmed_search.md`
- `assets/`: `bibtex_template.bib`, `citation_checklist.md`

For claim-level semantic citation support auditing ("does the cited paper actually support this sentence?"), use `integrity-audit` (`citation` mode).
