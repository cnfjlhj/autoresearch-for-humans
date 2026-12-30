# Citation Existence, Metadata & Context Audit (`mode: citation`)

<!-- Combines CCFA-Skills ccf-integrity-auditor principles (MIT License, Copyright (c) 2026 Chaoyue Li) with ResearchWorld three-axis citation verification. -->

Verify every `\cite{...}` in a manuscript against primary bibliographic sources across **three independent layers**, always separating **metadata issues** from **citation-context support issues**:

1. **Existence**: Does the cited work actually exist at the claimed DOI / arXiv ID / proceedings / journal?
2. **Metadata accuracy**: Do authors, title, venue, year, and canonical version match authoritative sources (DBLP, arXiv, ACL Anthology, OpenReview, Crossref, Semantic Scholar, OpenAlex)? Watch for anonymous placeholders, arXiv-vs-published venue drift, year drift, and duplicate BibTeX keys.
3. **Context support**: Does the cited paper actually establish the specific claim made in the citing sentence? Metadata existence alone never proves claim support.

## 1. Extract `(cite-key, file, line, surrounding_sentence)` Pairs

- Locate all `.bib` and `*.tex` files containing `\cite{...}` (or markdown citations).
- Build the unique set `cited_keys` and the inverse map (every citing location + ≥1 full surrounding sentence per key).
- When `--uncited` is explicitly passed, also compute `bib_keys \ cited_keys` (detect-only; does not change top-level verdict; suggest `prune` or `check` if a local `% TODO` comment exists).
- If staging extracted contexts for a fresh auditor, save under paper-relative `.aris/citation-audit/contexts.txt` (never `/tmp`) so hashes remain verifiable.

## 2. Primary-Source Verification Rules

- Perform real lookups via available web/academic tools (`arxiv_fetch.py`, `semantic_scholar_fetch.py`, `openalex_fetch.py`, `smart-search`, web search) rather than guessing from memory.
- Batch identifier lookups for metadata first, then inspect the actual abstract/method/result passages needed for context support.
- If online verification is unavailable or inconclusive, mark **Unverified (`UNCERTAIN`)** honestly—never guess or fabricate a verification pass.
- Do **not** expand into broad new literature discovery unless requested (that belongs to `research-survey`).

## 3. Per-Entry Verdicts & `--soft-only` Mode (Frozen `.bib`)

Standard per-entry verdict:
- `KEEP`: exists, metadata accurate, all citing contexts supported.
- `FIX`: real paper and appropriate context, but BibTeX metadata needs correction (year/venue/authors/title).
- `REPLACE`: real paper, but cited out of context (**Contradicted by Evidence** or **Unsupported / Overstated**)—either rewrite the citing sentence to match what the paper actually shows, or replace with a verified supporting work.
- `REMOVE`: hallucinated/nonexistent entry (**Confirmed Integrity Issue** when verified nonexistent across authoritative indexes) or unsupportable placeholder.

**`--soft-only` mode** (required by `rebuttal` (`resubmission` mode) when `.bib` is frozen):
- Run all three verification layers normally, **forbid any `.bib` mutation**, and translate `FIX`/`REPLACE`/`REMOVE` findings into per-occurrence sentence-rewrite / claim-softening proposals against the citing `*.tex` files.

## 4. Enclosing Pipeline Artifact Schema (`CITATION_AUDIT.md` + `CITATION_AUDIT.json`)

When requested or invoked by submission workflows (`research-pipeline`, `paper-write`, `rebuttal` resubmission mode, `academic-presentation`, `overleaf-sync`), emit:
- `<paper-dir>/CITATION_AUDIT.md`: Summary table (`KEEP`/`FIX`/`REPLACE`/`REMOVE`/`UNCERTAIN`), priority fixes separated by metadata vs context, all-clean keys, and optional `## Uncited Entries (opt-in)`.
- `<paper-dir>/CITATION_AUDIT.json` matching `../../shared-references/assurance-contract.md` and `projects/_shared/tools/verify_paper_audits.sh`:

```json
{
  "audit_skill": "integrity-audit",
  "audit_mode": "citation",
  "verdict": "PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR",
  "reason_code": "<e.g., all_citations_clean | metadata_fixes_only | wrong_context_or_unverified | fabricated_citation>",
  "summary": "<one-line summary>",
  "audited_input_hashes": {
    "references.bib": "sha256:<...>"
  },
  "trace_path": ".aris/traces/citation-audit/<date>_run<NN>/",
  "agent_id": "<auditor id>",
  "executor_model": "<actual executor model>",
  "executor_family": "<family>",
  "reviewer_model": "<actual reviewer model>",
  "reviewer_family": "<family>",
  "review_independence": "cross-family | same-family | deterministic",
  "acceptance_status": "accepted | provisional",
  "reviewer_reasoning": "<actual effort>",
  "generated_at": "<UTC ISO-8601>",
  "details": {
    "soft_only": false,
    "total_entries": 0,
    "counts": { "KEEP": 0, "FIX": 0, "REPLACE": 0, "REMOVE": 0, "UNCERTAIN": 0 },
    "per_entry": []
  }
}
```

Do not mutate `.bib` or `.tex` files without explicit user authorization; if edits are authorized, recompile via `paper-compile` and verify zero undefined citations.
