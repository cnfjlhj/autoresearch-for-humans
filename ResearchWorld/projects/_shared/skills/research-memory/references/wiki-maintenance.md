# Project Wiki Maintenance & Paper Enrichment (`research_wiki.py`)

> Consolidates `research-wiki` and `wiki-enrich` into an on-demand operational reference under `research-memory`. Canonical executable tool: `projects/_shared/tools/research_wiki.py` (plus `verify_wiki_coverage.sh`, `capture_filter.py`, `threat_scan.py`).

**Write authorization boundary**: Never create or mutate `research-wiki/` merely because the directory exists. Update only when the user explicitly requests wiki maintenance or an active workflow authorizes it. Respect each project's established truth source (`CURRENT.md`, `PROJECT_GUIDE.md`, `docs/project-control/`, or `research-wiki/`).

---

## 1. Canonical Helper Resolution

```bash
TOOLS="$HOME/projects/ResearchWorld/projects/_shared/tools"
WIKI_SCRIPT="$TOOLS/research_wiki.py"
THREAT_SCAN="$TOOLS/threat_scan.py"
```

*(If a project has a local override under `.aris/tools/research_wiki.py` or `tools/research_wiki.py`, verify and use that first.)*

---

## 2. Wiki Directory Layout & Typed Edges

```text
research-wiki/
├── index.md              # Auto-generated overview (check for hand edits before overwriting!)
├── query_pack.md         # Compact read-only context pack (ALWAYS threat-scan before reading!)
├── log.md                # Append-only activity log
├── graph/edges.jsonl     # Typed knowledge graph
├── papers/<slug>.md      # Paper pages
├── ideas/<slug>.md       # Idea pages
├── experiments/<slug>.md # Experiment pages
└── claims/<slug>.md      # Claim pages
```

Accepted relations (`add_edge --type`): `extends`, `contradicts`, `addresses_gap`, `inspired_by`, `tested_by`, `supports`, `invalidates`, `supersedes`, `depends_on`, `refutes`, `uses`. Unknown types are rejected (not silently stored).
Direction is **new evidence/view → older target** for `invalidates`, `supersedes`, and `refutes`; `tested_by` is **idea → experiment**.
- `invalidates`: new evidence disproves an earlier claim under its stated conditions.
- `supersedes`: newer understanding replaces an older view while keeping history.
- `contradicts`: unresolved conflict under differing conditions — record both sides honestly.

---

## 3. Common `research_wiki.py` Subcommands

```bash
# WIKI is the wiki directory itself, NOT the project root.
WIKI="/path/to/project/research-wiki"
python3 "$WIKI_SCRIPT" init "$WIKI"  # explicit authorization; new empty directory only
python3 "$WIKI_SCRIPT" stats "$WIKI"
python3 "$WIKI_SCRIPT" ingest_paper "$WIKI" --arxiv-id "2501.12345"
python3 "$WIKI_SCRIPT" add_claim "$WIKI" --slug example --name "..." --statement "..."
python3 "$WIKI_SCRIPT" upsert_idea "$WIKI" --slug example --title "..."
python3 "$WIKI_SCRIPT" add_experiment "$WIKI" --slug pending  # unknown/unknown, not a failed experiment
python3 "$WIKI_SCRIPT" add_experiment "$WIKI" --slug control --verdict no --confidence high \
  --metrics "..." --reasoning "..." --provenance "runs/control/results.json"
python3 "$WIKI_SCRIPT" add_edge "$WIKI" --from exp:control --to claim:example \
  --type invalidates --evidence "Source path, measured counterexample and scope"
python3 "$WIKI_SCRIPT" rebuild_index "$WIKI"
python3 "$WIKI_SCRIPT" rebuild_query_pack "$WIKI" --max-chars 8000
python3 "$WIKI_SCRIPT" sync "$WIKI" --arxiv-ids 2501.12345,2502.12345
```

Run `python3 "$WIKI_SCRIPT" <subcommand> --help` for exact flags. Existing callers already passing a wiki-root must keep doing so. Passing a project-root is rejected with an explicit wiki-root hint; `stats` never initializes a missing store or reports an unrecognized directory as an empty wiki. `init` refuses a nonempty unrecognized directory instead of creating wiki files beside project documents.

**Experiment honesty**: omitted verdict/confidence default to `unknown`/`unknown`; unknown is not a negative result. Explicit `yes`/`partial`/`no` retain their legacy meanings and parsing (including existing records). Writing a measured verdict requires at least metrics, reasoning or a provenance pointer; the helper does not verify that evidence scientifically. Use actual observations and conditions for informative negatives, never absence of data. `unknown` always has unknown confidence.

**Query-pack scope**: corrections from the entire graph are prioritized before ordinary recent edges, with bounded counts/excerpts. Claim status, statement, scope, evidence and experiment verdict, metrics, reasoning and provenance are source assertions, not independently verified truth. `contradicts` is unresolved conflict, not refutation. Historical paper theses are labeled as such; graph edges alone do not rewrite pages or establish validity. Read the original pages and complete `graph/edges.jsonl` for relevant targets, especially when coverage counts or truncation indicate omissions. Changed edge evidence is appended, preserving old receipts. Adding an edge does **not** rebuild the pack: explicitly rebuild after corrections. `--max-chars` includes notices and digest; values below 400 are rejected.

Mixed idea outcomes have a separate section from negative outcomes. Record the conditions under `## Conditions` or `## Scope` on the original idea page when maintaining it with permission. A summarized row is not a ban on retesting under changed conditions. For a returning idea, inspect both endpoints of the relevant corrections in `graph/edges.jsonl`, including older entries omitted by the display budget.

Use `python3 -B "$WIKI_SCRIPT" show_corrections "$WIKI" 'claim:old'` with the actual node ID for a read-only lookup across the full graph. Follow relevant IDs to later changes, check `malformed_rows` and verify the source. A missing link is not proof that a view is current. The command does not rebuild files.

The separate diagnostic coverage helper takes a **project-root**, unlike `research_wiki.py`: `bash "$TOOLS/verify_wiki_coverage.sh" <project-root>`. It writes a diagnostic report by default; run only within authorized maintenance, not as a read-only preflight.

**Hand-edit protection**: `ingest_paper` / `add_claim` / `upsert_idea` / `add_experiment` rebuild `index.md` and `query_pack.md`. Fresh generated files carry an in-file content digest; edits (even beneath a generated header) block rebuilding before entity writes. There is no force-overwrite flag. A digest detects changes, not authorship/authenticity. Legacy generated files without a verified digest are also refused: review and back them up, then only with authorization remove the derived destination to permit regeneration; never delete source pages or overwrite curated notes. Initial empty scaffolds remain accepted exactly. No production-store migration is automatic. Always scan `query_pack.md` with `threat_scan.py <path> --scope strict` immediately before reading it.

---

## 4. Paper Page Enrichment (Absorbed from `wiki-enrich`)

Batch ingestion leaves bare TODO scaffolds in `research-wiki/papers/<slug>.md`. When enriching them:

1. **Locate unfinished pages**: scan `research-wiki/papers/*.md` for `TODO` placeholders; respect any `--limit N` or targeted slug list.
2. **Ground strictly in real source text**: fetch or read the actual paper (local PDF, `projects/_shared/tools/arxiv_fetch.py`, or AlphaXiv/LaTeX source via `research-survey/references/retrieval-sources.md`). Never fabricate summaries from titles alone; never treat an AI overview as verified proof of exact numbers/assumptions.
3. **Fill structured sections concisely** (preserving YAML frontmatter & any existing hand-written notes):
   - **One-line thesis**
   - **Problem / Gap**
   - **Method** (core mechanism, not marketing adjectives)
   - **Key Results** (exact benchmark/metric anchors or mark unverified)
   - **Assumptions**
   - **Limitations / Failure Modes**
   - **Reusable Ingredients** (what transfers to our research questions)
4. **Preserve integrity**: run `capture_filter.py` only when screening transient session notes (not scientific negative results), never overwrite human annotations, and rebuild index/query_pack only when authorized.
