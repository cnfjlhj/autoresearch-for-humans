> Migrated from standalone `novelty-check` into `research-survey/references/novelty-verification.md`. Also usable directly from `problem-framing` or `research-review`.

# Novelty Check

Investigate substantive overlap between a proposed research idea/claim and prior work: **$ARGUMENTS**

## Core Principle

Determine substantive overlap with prior work at the level of questions, assumptions, mechanisms, and established claims.

Distinguish the novelty of the current contribution from the scientific value of the broader direction.

Use prior work to clarify what remains worth understanding or discovering.

Do not inflate minor differences into novelty. Do not treat a crowded research area as evidence that no important research remains possible.

## Constants

- **OUTPUT_DIR = `idea-stage/`** — Default directory for persistent novelty artifacts when file persistence is requested or part of an enclosing workflow (otherwise deliver inline).
- **NOVELTY_LEDGER = `idea-stage/NOVELTY_LEDGER.jsonl`** — Append-only record of checked ideas, closest prior work, and verdicts. Treat as anti-duplicate memory, not proof that literature coverage is current.
- **NOVELTY_REPORT = `idea-stage/NOVELTY_CHECK.md`**
- **NOVELTY_JSON = `idea-stage/NOVELTY_CHECK.json`**
- **MIN_SEARCH_ROUNDS = 3** before declaring `novel`. You may stop earlier only when clearly overlapping primary work establishes `not_novel`.
- **MAX_SEARCH_ROUNDS = 10** unless the user passes `--rounds N`.
- **DECISIONS = `novel | not_novel | unclear`**. If search tooling is unavailable, rate-limited, or blocked before sufficient primary evidence is inspected, emit `unclear`, never `novel`.

## Input Normalization

Accept plain text, a conversation hypothesis, a proposal note, or an idea JSON file. When the input is an AI-Scientist-style idea JSON, extract:

```json
{
  "Name": "lowercase_underscored_identifier",
  "Title": "Human-readable title",
  "Short Hypothesis": "Core research question or hypothesis",
  "Related Work": "Existing work and claimed distinction",
  "Abstract": "Conference-style proposal abstract",
  "Experiments": ["Concrete experiment plan"],
  "Risk Factors and Limitations": ["Known risks"]
}
```

If fields are missing, reconstruct them from the provided text and record `schema_status: partial` (or `plain_text`) in JSON output.

## Workflow

### Step 1: Extract Novelty-Bearing Claims

Write 2–5 atomic claims that would need to be new for the specific proposed contribution to hold. For each claim, record:

- `claim_id`
- the question, assumption, mechanism, or formulation being claimed
- the assumed task/domain
- what would constitute substantive prior-work overlap
- novelty type: `method | empirical | theory | application | system`

Do not search before making these claims explicit.

### Step 2: Load Local Archive Context (Read-Only)

Check these files when present in the active project:

- `idea-stage/IDEAS.json`
- `idea-stage/IDEA_REPORT.md`
- `idea-stage/NOVELTY_LEDGER.jsonl`
- `idea-stage/ELIMINATED_IDEAS.jsonl`
- project `LITERATURE_MAP.md` or local survey notes

Archive matches do not prove external prior art, but must be reported as `prior_internal_overlap` so the same idea is not silently re-proposed.

### Step 3: Multi-Round Literature Search

Sanitize unpublished drafts or private project details into public-safe conceptual queries before calling external services. Reuse the host's verified retrieval stack (see ResearchWorld's `core/capabilities.md`):

1. project-local literature maps, survey notes, and local PDFs
2. academic indexes & preprints (`retrieval-sources.md`: `openalex_fetch.py`, `semantic_scholar_fetch.py`, `arxiv_fetch.py`, AlphaXiv)
3. broad web / technical-report search (`smart-search` CLI or host web search)

For each search round:

1. Generate targeted queries from a claim using exact mechanism terms, alternative terminology across adjacent subfields, nearest benchmarks/tasks, key authors/lineages, and concurrent preprints (do not restrict only to the last two years—foundational older work can establish prior art too).
2. Inspect top candidates beyond search snippets: read abstracts and relevant primary sections before claiming overlap or non-overlap.
3. Update the closest-prior-work table and decide whether another query family is needed.

### Step 4: Closest Prior Work & Overlap Matrix

Classify each serious candidate on what it actually covers:

| Prior work | Year & Venue/Source | Claim overlap | What is already established | Real delta | Blocking? |
|---|---|---|---|---|---|

- `Blocking? = yes`: prior work substantively covers the same mechanism and target claim, even under different terminology.
- `Blocking? = partial`: substantial overlap exists, but a narrower, reframed, or deeper mechanistic contribution may remain open.
- `Blocking? = no`: adjacent, foundational inspiration, or conflicting evidence rather than direct overlap.

Note what the overlap *means* for the research (e.g., theoretical foundation, similar hypothesis needing mechanistic depth, same method requiring clear differentiation, core claim already established, or an unresolved contradiction creating an opportunity).

### Step 5: Independent Check & Verdict

When independent cross-check is requested or available through the active host's delegation/reviewer surface, pass the extracted claims, closest prior-work matrix, and inspected primary passages to verify the real delta. Never hardcode a stale model name; if only same-model local judgment ran, state that honestly (`review_independence: self-check` or `same-family`) rather than claiming cross-family review.

Choose one verdict:

- **`not_novel`** — primary prior work substantially establishes the same core claim/mechanism, or the remaining delta is trivial. State clearly what is covered without dismissing the broader research direction if meaningful open questions remain.
- **`unclear`** — evidence is insufficient, primary sources were inaccessible, search was limited, or the claim is too underspecified to adjudicate.
- **`novel`** — after at least `MIN_SEARCH_ROUNDS` rounds across relevant query families, no inspected prior work establishes the core claim, and the delta is concrete. Still list the closest prior work and honest positioning boundaries.

## Rules

- Make claims explicit before searching.
- Separate wording differences from genuine mechanistic, theoretical, or empirical delta.
- Do not infer novelty from missing hits or failed tools; weak coverage yields `unclear`.
- Recent preprints and technical reports can overlap or narrow a claim even before formal peer review.
- Application-only transfer is weaker novelty unless it changes the problem formulation, mechanism, or scientific insight.
- When combining known components, identify why the combination yields a non-obvious mechanism or effect.
- Do not launch experiments or invent rescue modules inside novelty verification; hand back substantive reframing to `problem-framing`.

## Outputs

For inline requests, deliver the claims, closest-prior-work matrix, verdict, and actionable implications directly in chat.

When persistent artifacts are requested or required by an enclosing pipeline, write:

1. `idea-stage/NOVELTY_CHECK.md` (with sections: `Idea`, `Core Novelty Claims`, `Search Rounds`, `Closest Prior Work Matrix`, `Verdict` including `Decision`, `Confidence`, `Real delta`, `Implications for direction`, `Required positioning`, `Follow-up searches`).
2. `idea-stage/NOVELTY_CHECK.json`:

```json
{
  "idea": {
    "Name": "",
    "Title": "",
    "Short Hypothesis": "",
    "schema_status": "complete|partial|plain_text"
  },
  "core_claims": [
    {
      "claim_id": "C1",
      "claim": "",
      "novelty_type": "method|empirical|theory|application|system",
      "blocking_condition": ""
    }
  ],
  "search_rounds": [
    {
      "round": 1,
      "query": "",
      "sources": [],
      "key_results": [],
      "decision": "continue|blocking_found|enough"
    }
  ],
  "closest_prior_work": [
    {
      "title": "",
      "year": null,
      "source": "",
      "overlap": "",
      "real_delta": "",
      "blocking": "yes|partial|no"
    }
  ],
  "decision": "novel|not_novel|unclear",
  "confidence": "high|medium|low",
  "review_independence": "cross-family|same-family|self-check",
  "positioning_advice": "",
  "generated_at": "<UTC ISO-8601>"
}
```

3. Append one JSONL row to `idea-stage/NOVELTY_LEDGER.jsonl`:

```json
{
  "timestamp": "<UTC ISO-8601>",
  "idea_name": "",
  "title": "",
  "decision": "novel|not_novel|unclear",
  "confidence": "high|medium|low",
  "closest_prior_work": ["title"],
  "core_delta": "",
  "report_path": "idea-stage/NOVELTY_CHECK.md"
}
```

## Routing Boundaries

- Use `research-survey` for broad literature mapping and historical problem genealogy.
- Use `problem-framing` to develop, reframe, or pivot research ideas.
- Use this targeted `research-survey` workflow for claim-level prior-work overlap verification.
- Use `research-review` when a developed idea, experiment, or manuscript needs independent scientific assessment.
