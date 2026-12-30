# Paper Claim & Numerical Fidelity Audit (`mode: claim`)

<!-- Combines CCFA-Skills ccf-integrity-auditor principles (MIT License, Copyright (c) 2026 Chaoyue Li) with ResearchWorld zero-context paper claim verification. -->

Use to verify that every numerical value, delta, comparison, table/figure caption, and scope statement in a manuscript matches raw result files and internal cross-references.

## 1. Zero-Context Isolation Protocol (When Independent Verification Is Used)

To avoid confirmation bias from authoring memory, pass **ONLY**:
- Manuscript source files: `main.tex`, `sections/*.tex`, `tables/*.tex` (or PDF text if `L0`)
- Raw result & config files: `results/*.{json,jsonl,csv,tsv}`, `outputs/*`, `metrics.json`, `wandb-summary.json`, `config.yaml`, `args.json`

**Exclude** from a zero-context auditor: `EXPERIMENT_LOG.md`, `EXPERIMENT_TRACKER.md`, `AUTO_REVIEW*.md`, `NARRATIVE_REPORT.md`, `PAPER_PLAN.md`, and any author-written summaries.

For an explicitly mapped value and source, the optional deterministic pre-check is:
```bash
TOOLS="$HOME/projects/ResearchWorld/projects/_shared/tools"
python3 "$TOOLS/evidence_check.py" "$PROJECT_DIR" --value 0.75 --source results/result.json
```
Replace the example with the actual claimed value and project-relative source path; `--batch claims.json` accepts a list of such mappings. A project directory alone is not a valid check. A `verified` result means the value was found, not that the metric, denominator, comparison or scientific claim is correct.

## 2. Verification Checks

1. **Extract & Trace Every Quantitative Claim**: Record location (section/table/figure/caption/abstract/conclusion), exact text, claimed value, raw evidence file, and exact raw value.
2. **Deterministic Arithmetic & Cross-Consistency**:
   - Check standard rounding precision (flag inflation beyond displayed rounding).
   - Recompute all relative/absolute deltas, percentage changes, units, and metric directions deterministically.
   - Cross-check Abstract, Introduction, Tables, Figures, Captions, and Conclusion against one another. Distinguish *not comparable* (different splits/settings) from *inconsistent*.
3. **Specific Mismatch Patterns**:
   - Best-seed cherry-pick presented as average, or claimed seed count differing from actual runs.
   - Config/hyperparameter/dataset-split mismatch between compared methods.
   - Caption describing a different trend or metric than the figure/table shows.
   - Scope overclaim (language broader than actual evaluated benchmarks/seeds).
4. **Honest Categorization**:
   - Missing raw files → **Unverified / Missing Coverage** (do not accuse of fabrication).
   - Arithmetic/rounding/stale-number mismatch → **Contradicted by Evidence** (investigate cause; fix from raw files).
   - Overbroad phrasing → **Unsupported / Overstated**.
   - Deliberate distortion (e.g., invented rows or synthetic GT misrepresented as real) → **Confirmed Integrity Issue** only when supported by concrete evidence.

## 3. Enclosing Pipeline Artifact Schema (`PAPER_CLAIM_AUDIT.md` + `PAPER_CLAIM_AUDIT.json`)

When requested or invoked by submission workflows (`research-pipeline`, `paper-write`, `rebuttal` resubmission mode, `academic-presentation`, `overleaf-sync`), emit:
- `<paper-dir>/PAPER_CLAIM_AUDIT.md`: Summary counts (`exact_match`, `rounding_ok`, `ambiguous_mapping`, `missing_evidence`, `mismatch`), anchored issues table, and minimal safe fixes.
- `<paper-dir>/PAPER_CLAIM_AUDIT.json` matching `../../shared-references/assurance-contract.md` and `projects/_shared/tools/verify_paper_audits.sh`:

```json
{
  "audit_skill": "integrity-audit",
  "audit_mode": "claim",
  "verdict": "PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR",
  "reason_code": "<e.g., all_claims_verified | minor_rounding_or_scope_warn | number_mismatch | missing_raw_evidence>",
  "summary": "<one-line summary>",
  "audited_input_hashes": {
    "main.tex": "sha256:<...>"
  },
  "trace_path": ".aris/traces/paper-claim-audit/<date>_run<NN>/",
  "agent_id": "<fresh auditor id or deterministic>",
  "executor_model": "<actual executor model>",
  "executor_family": "<family>",
  "reviewer_model": "<actual reviewer model>",
  "reviewer_family": "<family>",
  "review_independence": "cross-family | same-family | deterministic",
  "acceptance_status": "accepted | provisional",
  "reviewer_reasoning": "<actual effort>",
  "generated_at": "<UTC ISO-8601>",
  "details": {
    "claims_total": 0,
    "counts": {
      "exact_match": 0,
      "rounding_ok": 0,
      "ambiguous_mapping": 0,
      "missing_evidence": 0,
      "mismatch": 0
    },
    "claims": []
  }
}
```

Use paper-dir-relative paths in `audited_input_hashes` so `verify_paper_audits.sh` can re-hash them cleanly. Never silently rewrite the paper during an audit unless edits were explicitly requested.
