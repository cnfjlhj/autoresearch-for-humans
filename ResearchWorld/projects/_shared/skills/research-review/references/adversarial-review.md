# Adversarial Review Protocol (Kill Argument & Top Reviewer Attacks)

Use for late-stage pre-submission stress-testing—especially for theory, scope-heavy, or ambitious papers where balanced weakness lists miss the **single most damaging rejection paragraph** a senior area chair or hostile reviewer would write.

## Mode A: Lightweight Attack Preparation (Interactive)

When the user asks for likely reviewer attacks without needing formal JSON audit artifacts:
- Identify the **single strongest rejection argument** (~200 words, committed, no hedging) plus up to 4 additional high-leverage reviewer attacks.
- For each point, inspect the current manuscript and classify honestly: `answered_by_current_text` / `partially_answered` / `still_unresolved`, anchored to exact `file:line` or section evidence, with the smallest concrete defense or revision.

## Mode B: Two-Thread Attack–Adjudication Protocol (`KILL_ARGUMENT.md` + `KILL_ARGUMENT.json`)

Use when explicitly requested or invoked by submission workflows (`research-pipeline`, `paper-write`, `rebuttal` resubmission mode, `academic-presentation`).

### Independence Contract

Run **two separate fresh contexts** (Thread 1 Attack, Thread 2 Adjudication) using the host's configured independent reviewer route (`../../shared-references/reviewer-routing.md` & `reviewer-independence.md`). Neither thread receives prior round reviews, fix lists, executor summaries, or the other thread's private reasoning; Thread 2 receives only the paper files + Thread 1's verbatim Attack Memo.

If fresh independent delegation is unavailable on the host, report `verdict: "BLOCKED"` (`reason_code: "independent_reviewer_unavailable"`) for formal submission gates rather than faking two-thread independence.

### Applicability Check

Before spawning threads, check applicability:
- Missing `main.tex` or section files → `BLOCKED` (`source_files_missing`).
- If the paper has `<2` theorem-class environments (`theorem|lemma|proposition|corollary`) AND no broad generality/scope claims in the abstract → may emit `NOT_APPLICABLE` (`not_theory_or_scope_paper`) unless the user explicitly wants adversarial stress-testing on an empirical paper.

### Thread 1 — Attack Memo (~200 words, single committed argument)

Prompt Thread 1 with **only** the paper source paths (`main.tex`, section `.tex`, `.bib`, compiled PDF if present):
- Ask for the **single most damaging ~200-word rejection paragraph** that could sink the paper at a top venue, grounded in specific theorems, assumptions, experiments, or scope claims—no polite hedging or balanced laundry list.

### Thread 2 — Independent Point-by-Point Adjudication

Prompt Thread 2 (fresh context) with the paper source paths + Thread 1's verbatim Attack Memo:
1. Decompose the attack memo into discrete claims (`P_1, P_2, ...`).
2. Strictly from current paper files, classify each point:
   - `answered_by_current_text` (with exact `file:line` evidence)
   - `partially_answered` (note intentional author scope decisions honestly; evaluate whether sustainable under attack)
   - `still_unresolved` (do not minimize; tag `severity_if_unresolved`: `critical | major | minor` and `recommended_fix`)
3. Provide a concise **Net assessment** and **Top action items (max 3)**.

### Deterministic Verdict Mapping (Computed by Skill, Not Self-Graded by Thread 2)

| Verdict | `reason_code` | Condition |
|---|---|---|
| `FAIL` | `unresolved_critical` | ≥1 `still_unresolved` with `critical` severity |
| `WARN` | `unresolved_major_or_minor` | 0 critical unresolved, ≥1 `still_unresolved` (`major` or `minor`) |
| `WARN` | `partial_critical_or_repeated_major` | 0 `still_unresolved`, ≥1 `partially_answered` at `critical` or `major` |
| `PASS` | `defense_survives_with_minor_partial_only` | 0 `still_unresolved`, ≥1 `partially_answered` (all `minor`) |
| `PASS` | `defense_survives` | 0 `still_unresolved` and 0 `partially_answered` |

### Machine-Readable Artifact Schema (`<paper-dir>/KILL_ARGUMENT.json` + `KILL_ARGUMENT.md`)

Emit both `<paper-dir>/KILL_ARGUMENT.md` (verbatim attack memo, per-point adjudication, net assessment, top action items) and `<paper-dir>/KILL_ARGUMENT.json` matching `../../shared-references/assurance-contract.md` and `projects/_shared/tools/verify_paper_audits.sh`:

```json
{
  "audit_skill": "research-review",
  "audit_mode": "adversarial-review",
  "verdict": "PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR",
  "reason_code": "<from table above>",
  "summary": "<one-line summary>",
  "audited_input_hashes": {
    "main.tex": "sha256:<...>"
  },
  "trace_path": ".aris/traces/kill-argument/<date>_run<NN>/",
  "agent_id": "<adjudicator agent/session id>",
  "executor_model": "<actual executor model>",
  "executor_family": "<family>",
  "reviewer_model": "<actual reviewer model>",
  "reviewer_family": "<family>",
  "review_independence": "cross-family | same-family",
  "acceptance_status": "accepted | provisional",
  "reviewer_reasoning": "<actual effort>",
  "generated_at": "<UTC ISO-8601>",
  "details": {
    "attack_agent_id": "<thread 1 id>",
    "defense_agent_id": "<thread 2 id>",
    "attack_memo": "<verbatim>",
    "decomposed_points": [
      {
        "id": "P_1",
        "label": "<short label>",
        "attack_claim": "<...>",
        "verdict": "answered_by_current_text | partially_answered | still_unresolved",
        "evidence": "<file:line>",
        "severity_if_unresolved": "critical | major | minor",
        "recommended_fix": "<...>"
      }
    ],
    "counts": {
      "answered_by_current_text": 0,
      "partially_answered": 0,
      "still_unresolved": 0
    },
    "net_assessment": "<...>",
    "top_action_items": ["..."]
  }
}
```

Save both threads' raw traces per `../../shared-references/review-tracing.md`. Default posture is **detect-only** (do not auto-edit paper files); optionally render HTML via `render-html` when requested.
