# Mass Idea Divergence, Anti-Duplicate Archive & Cheap Pilot Gating

> Distilled from `idea-creator` and `research-idea-convergence` for requested batch ideation, tracking across iterations or cheap pilot screening. Do **not** force this schema for ordinary conceptual framing or single-mechanism exploration.

## When to Use

- A literature map or survey already exists and the goal is to generate, deduplicate, rank, and cheaply screen multiple concrete candidate ideas before committing heavy compute.
- An authorized project maintains `idea-stage/` artifacts (`IDEAS.json`, `NOVELTY_LEDGER.jsonl`, `ELIMINATED_IDEAS.jsonl`).

## Structured Idea Archive & Anti-Duplicate Rules

When persisting candidates in a project's `idea-stage/` (or project-designated ideation directory):
- **`IDEAS.json`**: structured archive of candidate ideas (`Name`, `Title`, `Short Hypothesis`, `Related Work`, `Abstract`, `Experiments`, `Risk Factors and Limitations`). Load before generating new ideas so prior candidates are never silently reinvented.
- **`ELIMINATED_IDEAS.jsonl`**: append-only history of rejections and their reasons. Check what was refuted under which conditions, what overlapped prior work and what was simply infeasible. Leave immature or deferred ideas in the existing candidate record, not the rejection ledger. Revisit an old idea only when something relevant has changed; cite the original objection and explain why it may no longer apply. Preserve the old evidence, including disconfirming results. A revisit grants no execution authority.
- **`NOVELTY_LEDGER.jsonl`**: append-only prior-art verdicts written via `research-survey/references/novelty-verification.md`.

### Optional Project Wiki Context (Fail-Closed Scan)

If the active project has `research-wiki/query_pack.md`, scan it with `projects/_shared/tools/threat_scan.py <path> --scope strict` immediately before reading. If the scanner is unavailable or flags the file, leave the raw file untouched, skip wiki context, and proceed with primary ideation. Never rebuild or write to `research-wiki/` without authorization.

## Divergence & Screening Discipline

1. **Ground first**: reuse the existing literature map or `research-survey` findings; respect `REFRESH_MODE` (`none` / `incremental` / `full`) and source/no-browsing restrictions. Never force recent-only searches.
2. **Follow substantive differences.** Honor an explicit request for breadth or a count. Otherwise expand while another idea could change the explanation or the decision. Merge cosmetic variants; if the evidence supports fewer distinct options than requested, explain the shortfall rather than padding the list.
3. **Check overlap where it matters.** For shortlisted candidates, compare the closest work within the permitted sources (if local-only, mark overlap `unverified`). Use `research-survey/references/novelty-verification.md` for consequential novelty judgments, not a fixed number of finalists.
4. **Independent concept review**: optionally stress-test the shortlist via `research-review` (`idea` mode) without requiring premature full-scale experiment numbers.
5. **Cheap pilot gating (only when compute execution is explicitly authorized)**:
   - Default guardrails (overridable by user): `PILOT_MAX_HOURS = 2h/GPU`, `PILOT_TIMEOUT_HOURS = 3h`, `MAX_PILOT_IDEAS = 3`, `MAX_TOTAL_GPU_HOURS = 8 GPU-hours`.
   - Flag any candidate needing > 2h/GPU as `needs manual pilot` rather than silently expanding compute.
   - Terminate only attributable jobs under explicit host permission; preserve partial logs and negative pilot findings as evidence.

## Publishable Angle Template (When Converging on a Lead Direction)

When the researcher chooses to lock one direction for downstream project planning (e.g., BSGT / paper-planning handoffs), record it concisely:

```markdown
# Publishable Angle
- **研究方向 / Research Direction**: <name>
- **核心创新点 / Core Mechanism**: <1-2 sentences>
- **研究问题 / Scientific Question**: <exact question>
- **方法概要 / Key Technical Ingredients**: <bullets>
- **对标基线 / Baselines & Competing Explanations**: <bullets>
- **预期贡献 / Expected Contributions**: <bullets>
- **目标刊物 / Target Venue**: <optional>
- **选择与弃选记录 / Selection Rationale**: chosen over <discarded candidates + exact reasons>
```
