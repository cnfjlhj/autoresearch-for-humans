# Experiment Code & Evaluation Integrity Audit (`mode: experiment`)

Use when verifying whether experiment scripts, training loops, evaluation harnesses, and logged outputs honestly support reported numbers. Follow [`../../shared-references/experiment-integrity.md`](../../shared-references/experiment-integrity.md).

## 1. Collect Primary Artifacts (No Pre-Digested Summaries)

Locate canonical paths:
- Evaluation / metric scripts: `*eval*.py`, `*metric*.py`, `*benchmark*.py`, `*test*.py`
- Training / run configs: `*.yaml`, `*.toml`, `*.json`, `args.json`
- Raw result artifacts: `results/*.json`, `results/*.csv`, `outputs/*`, `logs/*`, `wandb-summary.json`
- Trackers & claims: `EXPERIMENT_TRACKER.md`, `EXPERIMENT_JOURNAL.jsonl`, `CURRENT.md`, `NARRATIVE_REPORT.md`, `paper/sections/*.tex`

For an explicitly mapped value and source, the optional deterministic pre-check is:
```bash
TOOLS="$HOME/projects/ResearchWorld/projects/_shared/tools"
python3 "$TOOLS/evidence_check.py" "$PROJECT_DIR" --value 0.75 --source results/result.json
```
Use the actual claimed value and project-relative source; use `--batch claims.json` for multiple mappings. A project root by itself is not a check. Value presence alone does not establish the evaluation implementation, ground-truth provenance, denominator or scientific validity.

## 2. Six-Point Code & Protocol Audit Checklist (A–F)

### A. Ground Truth Provenance
- Where do `ground_truth` / `reference` / `target` come from?
- Loaded from an official dataset/benchmark, or derived from model/baseline outputs?
- If derived/synthetic: is it explicitly labeled as `synthetic_proxy` (and scoped accordingly)?
- **Confirmed Integrity Issue** only if model-generated outputs are presented as real dataset ground truth without disclosure.

### B. Score Normalization & Metric Computation
- Is any metric divided by max/min/mean of the model's own predictions?
- Are raw scores reported alongside any cross-method normalized scores?
- Verify metric direction (higher-is-better vs lower-is-better), units, and denominators.

### C. Result File & Configuration Traceability
- Does every referenced result file exist and contain the claimed metric key and value?
- Does the experiment tracker record the run as completed (`done`) rather than `planned` / `TODO`?
- Distinguish **Unverified / Missing Coverage** (inaccessible remote file or moved archive) from **Contradicted by Evidence** (value mismatch) or **Confirmed Integrity Issue** (fabricated/nonexistent artifact claimed as observed).

### D. Dead Metric Code & Development Substitutes
- Are defined metric functions actually invoked in the pipeline whose outputs feed the tables?
- Check against `experiment-integrity.md`: are toy, debug, smoke, or reduced-budget runs mistakenly reported as full-method publication comparisons? (Remember: explicitly labeled exploratory mechanism studies and controlled minimal systems are scientifically valid for their stated question!)

### E. Scope Calibration
- Record actual datasets/splits, seeds, and configurations run.
- Flag **Unsupported / Overstated** if prose claims "comprehensive" or "robust across settings" from a tiny pilot without scoping qualifiers.

### F. Evaluation Type Classification
Classify each evaluation honestly as `real_gt`, `synthetic_proxy`, `self_supervised_proxy`, `simulation_only`, or `human_eval`.

## 3. Independence & Optional Persistent Output

For formal pre-submission checks, prefer passing ONLY the collected file paths and checklist to a fresh independent context (`../../shared-references/reviewer-independence.md`). Always state actual independence (`cross-family` / `same-family` / `self-check` / `deterministic-only`).

When persistent output is requested or expected by an enclosing pipeline, write `EXPERIMENT_AUDIT.md` containing:
- Date, project, observability level (`L2`), independence status
- Overall summary (`PASS | WARN | FAIL` for pipeline gates, plus exact breakdown across the four judgment categories)
- Checks A–F with exact `file:line` anchors and minimal safe remediation.
