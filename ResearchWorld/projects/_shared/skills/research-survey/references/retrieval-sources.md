# Literature Retrieval Sources & Direct Lookup Guide

> Consolidates `arxiv`, `alphaxiv`, `semantic-scholar`, and `openalex` into on-demand retrieval tools and source discipline for `research-survey`.

**Direct lookup rule**: Simple single-paper lookups, PDF downloads, DOI/BibTeX resolution, or targeted keyword searches may execute these tools **directly** — do **not** force a full Research Survey workflow just to look up a paper.

**Local-only / No-browsing guard**: If the user or calling workflow specifies `local-only`, `no browsing`, or `supplied-evidence-only`, make **no** network, MCP, or API requests. Use only authorized local files and state missing coverage explicitly.

---

## Quick Source Routing

| Need | Preferred Tool / Route | Location |
|---|---|---|
| Preprint search, metadata, PDF download | `arxiv_fetch.py` | `projects/_shared/tools/arxiv_fetch.py` |
| Fast single-paper overview → markdown → LaTeX source | AlphaXiv MCP / tiered URLs (`overview` → `abs` → `arxiv.org/src`) | Below |
| Published venue papers (IEEE/ACM/Springer), citation counts, TLDR | `semantic_scholar_fetch.py` | `projects/_shared/tools/semantic_scholar_fetch.py` |
| Cross-disciplinary work metadata, OA, citation counts, available backward reference IDs | `openalex_fetch.py` (`search` / `work --json`) | `projects/_shared/tools/openalex_fetch.py` |
| Multi-channel web/academic search (Exa/Tavily/Jina/SciVerse/etc.) | `smart-search` CLI | Host CLI (`~/.codex/skills/smart-search-cli`) |
| Candidate paper identity verification (arXiv → CrossRef → S2) | `verify_papers.py` | `projects/_shared/tools/verify_papers.py` |
| DOI/BibTeX conversion, formatting, citation validation | `citation/*.py` | `projects/_shared/tools/citation/` |

---

## 1. arXiv (`projects/_shared/tools/arxiv_fetch.py`)

```bash
TOOLS="$HOME/projects/ResearchWorld/projects/_shared/tools"
python3 "$TOOLS/arxiv_fetch.py" search "QUERY" --max 10
python3 "$TOOLS/arxiv_fetch.py" search "id:2301.07041v2" --max 1
python3 "$TOOLS/arxiv_fetch.py" download 2301.07041v2 --dir papers/
```

**Hard rules (preserved local safeguards)**:
- **Preserve explicit versions**: keep both base `PAPER_ID` and original `REQUESTED_ID` (including `vN`). When downloading a search result, pass its `versioned_id`. If the returned version does not match a requested version, disclose the mismatch — never silently substitute latest.
- **PDF validation & non-overwrite**: verify downloaded PDF > 10 KB and contains `%PDF-`; never overwrite an existing file or symlink at the destination path. Wait 1s between consecutive downloads; retry once after 5s on HTTP 429.
- Handle both modern (`2301.07041`) and legacy (`cs/0601001`) IDs.

---

## 2. AlphaXiv & Tiered Single-Paper Deep Reading

Accepts bare IDs (`2401.12345`, `2401.12345v2`) or arXiv/AlphaXiv URLs. Always keep both `PAPER_ID` (base) and `REQUESTED_ID` (version-preserving).

1. **Authenticated AlphaXiv MCP (when available in active client)**: inspect live tool schemas and use read-only paper/PDF tools. A blocked MCP session does not imply public pages are unavailable; treat them as separate routes and never reconfigure credentials silently.
2. **Tier 1 — Overview (fast orientation only)**:
   ```bash
   UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
   curl -sL --max-time 15 -A "$UA" "https://alphaxiv.org/overview/{PAPER_ID}.md"
   ```
   *Caveat*: AI-generated overview — useful for triage/filtering, **never** a substitute for original passages on substantive method, result, historical, or version-sensitive claims. If no version is returned, label version unverified.
3. **Tier 2 — Full extracted markdown**:
   ```bash
   curl -sL --max-time 15 -A "$UA" "https://alphaxiv.org/abs/{PAPER_ID}.md"
   ```
   Verify coverage (extracted markdown may omit figures, tables, formulas, or appendices).
4. **Tier 3 — Primary arXiv LaTeX Source (`REQUESTED_ID` version-preserving)**:
   - URL: `https://arxiv.org/src/{REQUESTED_ID}`
   - Inspect archive format safely before extraction (reject path traversal, extract to isolated `/tmp` dir, never overwrite workspace files).
   - Read **selectively** (top-level `*.tex`, targeted `\input{}` sections/appendices/tables) rather than dumping the entire source tree.

---

## 3. Semantic Scholar (`projects/_shared/tools/semantic_scholar_fetch.py`)

Best for published journal/conference metadata, citation counts, and DOI lookup:

```bash
TOOLS="$HOME/projects/ResearchWorld/projects/_shared/tools"
# Standard relevance search:
python3 "$TOOLS/semantic_scholar_fetch.py" search "QUERY" --max 10 \
  --fields-of-study "Computer Science,Engineering" \
  --publication-types JournalArticle,Conference
# Bulk search sorted by citations or date:
python3 "$TOOLS/semantic_scholar_fetch.py" search-bulk "QUERY" --max 20 \
  --sort citationCount:desc --year "2020-"
# Single paper lookup (DOI / ARXIV:id / CorpusId:id / S2 hex):
python3 "$TOOLS/semantic_scholar_fetch.py" paper "DOI:10.1109/..."
```

- Avoid `--venue` in automated queries (requires exact venue spelling); prefer `--publication-types` + `--fields-of-study`.
- If `externalIds.ArXiv` is already present, record it without duplicating an arXiv search.

---

## 4. OpenAlex (`projects/_shared/tools/openalex_fetch.py`)

Use the helper for broad work discovery, citation counts, open-access metadata, and available backward reference IDs:

```bash
TOOLS="$HOME/projects/ResearchWorld/projects/_shared/tools"
python3 "$TOOLS/openalex_fetch.py" search "QUERY" --max 10 --year "2020-" --sort citations
python3 "$TOOLS/openalex_fetch.py" work "W123456789" --json  # replace with the verified seed work ID
```

- Only `search` and `work` are supported. Check `--help` for filters and the environment's existing `requests` dependency. API access may depend on authorized configuration; do not change credentials or install packages during a lookup.
- `referenced_works` lists the indexed **outgoing** references in the returned record (`null` means not supplied, `[]` means no IDs returned). Confirm decisive edges against the source reference list, and resolve IDs individually only as needed. `cited_by_count` is a count, not the **incoming** citing works.
- This helper does not enumerate citing works, traverse/paginate a citation graph, or return affiliation/funding records. For those tasks use a separately available and authorized index/API or the primary paper (e.g. its reference list and acknowledgments). Report the actual direction, source and gaps; do not substitute a count for citation tracing.

---

## 5. Citation & BibTeX Tools (`projects/_shared/tools/citation/`)

For DOI → BibTeX conversion, metadata extraction, BibTeX formatting, and syntax/DOI validation, use `projects/_shared/tools/citation/scripts/` directly (see `projects/_shared/tools/citation/README.md`).

---

## 6. Candidate Paper Identity Verification (`projects/_shared/tools/verify_papers.py`)

For multi-paper surveys and deep historical reading (when network access is permitted), verify candidate paper identities before synthesizing conclusions so fabricated arXiv IDs, DOIs, or titles cannot slip in:

```bash
TOOLS="$HOME/projects/ResearchWorld/projects/_shared/tools"
# Quick check by arXiv IDs (stdout JSON, no disk cache if desired):
python3 "$TOOLS/verify_papers.py" --arxiv-ids 2307.03172,2401.12345 --no-cache
# Mixed JSON candidates (arXiv ID / DOI / title) via stdin → stdout:
python3 "$TOOLS/verify_papers.py" --input - --output - --no-cache <<'JSON'
[
  {"id": "p1", "arxiv_id": "2307.03172", "doi": null, "title": "Lost in the Middle"},
  {"id": "p2", "arxiv_id": null, "doi": "10.1145/...", "title": null}
]
JSON
```

**Verification rules**:
- **Explicit status labels**: Preserve and report `verified` (matched via `arxiv`, `crossref`, or `s2`), `UNVERIFIED` (not matched across layers, or verification unavailable / local-only), and `verify_pending` (transient API/rate-limit failure — do not promote to `verified`). Never silently drop unverified entries or fabricate missing IDs.
- **Metadata verification ≠ content verification**: Confirming that a paper ID, DOI, author list, or version exists only establishes bibliographic identity. Claims about mechanisms, theorems, experimental conditions, or failure modes still require inspecting the relevant primary passages (and matching `REQUESTED_ID` when version-sensitive).
- **Local-only / offline degradation**: Under `local-only` or `no browsing`, do **not** run network verification; mark candidate identities `UNVERIFIED (local-only)` explicitly.

---

## 7. Reading Coverage Receipt & Source Transparency

- **Reading coverage (pivotal works only)**: For the key papers that actually anchor historical turning points, mechanism claims, or major conclusions, record what depth was actually inspected—without generating ceremonial tables for every search result:
  - `Abstract` — abstract only
  - `Overview` — overview or secondary summary (e.g. AlphaXiv overview)
  - `Main Text` — relevant body sections of the primary paper
  - `Methods & Experiments` — formal definitions, equations, experimental setup, tables, and ablations
  - `Appendix / Code` — appendices, proofs, supplementary material, or source code
  An `Abstract` or `Overview` reading must never be presented as primary-text verification of a mechanism or boundary condition.
- **Retrieval source transparency**: Briefly state which sources actually contributed key works, and disclose any unavailable, skipped, or failed sources that materially limit coverage—without dumping verbose command logs.

---

## Wiki Write Boundary

Reading, searching, or downloading papers never by itself authorizes writing to a project `research-wiki/`. Update wikis only when explicitly requested or authorized under `research-memory`.
