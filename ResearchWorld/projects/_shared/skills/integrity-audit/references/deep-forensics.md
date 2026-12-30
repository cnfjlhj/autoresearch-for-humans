# Deep Deterministic Forensics & Consistency Checks (`mode: forensics`)

Use the locally vendored **Anti-Autoresearch** toolkit at `projects/_shared/vendor/Anti-Autoresearch` (plus `projects/_shared/tools/forensics_gate.py` when a typed submission gate is needed) for span-anchored claim ledgers, numeric/table self-consistency (GRIM/GRIMMER/delta arithmetic), presentation artifacts, and style signals.

> **Epistemic Boundary**: Deterministic checks are **investigation leads**, never standalone proof of fabrication—nor can a deterministic pass alone certify full semantic truth (`CLEAN_GIVEN_EVIDENCE` means zero flags within the checked evidence, not proof that the paper is error-free). Always inspect flagged spans against raw files and state omitted checks explicitly.

## 1. Output Location & Observability Level

- Write outputs under the target project's review directory (never pollute ResearchWorld root). If no project is specified, use `projects/_shared/reviews/anti-autoresearch-<YYYYMMDD>/<paper-id>/`.
- Prepare inputs cleanly:
  - PDF → copy as `paper.pdf` and extract `paper.txt` via `pdftotext -layout paper.pdf paper.txt`.
  - LaTeX → pass all `*.tex` files with `--latex`.
- Declare exact observability level:
  - `L0`: PDF / extracted text only
  - `L1`: LaTeX source available, no runnable code/raw results
  - `L2`: code + raw result artifacts available
  Never claim code- or raw-result integrity from `L0`/`L1`.

## 2. Deterministic Forensic Spine (Local Vendored Toolkit)

From ResearchWorld root:

```bash
AAR="$PWD/projects/_shared/vendor/Anti-Autoresearch"
DIR="<project-review-dir>/<PAPER_ID>"
mkdir -p "$DIR"

python3 "$AAR/tools/build_manifest.py" \
  --paper-id "$PAPER_ID" --dir "$DIR" --pdf-text "$DIR/paper.txt" \
  --out "$DIR/artifact_manifest.json"

python3 "$AAR/tools/build_claim_ledger.py" \
  --paper-id "$PAPER_ID" --pdf-text "$DIR/paper.txt" --observability-level 0 \
  --out "$DIR/claims.json"

python3 "$AAR/tools/check_numeric_consistency.py" \
  --ledger "$DIR/claims.json" \
  --out "$DIR/consistency-audit.deterministic.findings.json"

python3 "$AAR/tools/check_presentation.py" \
  --ledger "$DIR/claims.json" \
  --out "$DIR/presentation-signals.deterministic.findings.json"

python3 "$AAR/tools/check_ai_style.py" \
  --ledger "$DIR/claims.json" \
  --out "$DIR/ai-style-impressions.deterministic.findings.json"

python3 "$AAR/tools/adjudicate_findings.py" \
  --findings "$DIR/consistency-audit.deterministic.findings.json" \
             "$DIR/presentation-signals.deterministic.findings.json" \
             "$DIR/ai-style-impressions.deterministic.findings.json" \
  --ledger "$DIR/claims.json" --paper-id "$PAPER_ID" --observability-level 0 \
  --out "$DIR/report.json" --md "$DIR/REPORT.deterministic.md"
```

For LaTeX source (`L1`), pass all `*.tex` files via `--latex` and set `--observability-level 1`.

For interpreting specific pattern IDs and known false positives, consult:
- `projects/_shared/vendor/Anti-Autoresearch/references/hack-pattern-taxonomy.md`
- `projects/_shared/vendor/Anti-Autoresearch/workflows/anti-autoresearch/SKILL.md` (and only the specific `skills/*/SKILL.md` dimensions needed).

## 3. Optional Typed Submission Gate (`forensics_gate.py`)

When invoked by `rebuttal` (`resubmission` mode) or when a machine-verified gate + append-only obligations ledger is requested, evaluate the generated `report.json` via `projects/_shared/tools/forensics_gate.py`:

```bash
COMMIT="$(git -C projects/_shared/vendor/Anti-Autoresearch rev-parse HEAD 2>/dev/null || echo 'vendored')"
python3 projects/_shared/tools/forensics_gate.py evaluate \
  --report "$DIR/report.json" \
  --paper-dir "$PAPER_DIR" \
  --anti-ar-commit "$COMMIT" \
  --executor-model "<actual-executor-model>"
```

Check gate freshness before downstream submission steps:
```bash
python3 projects/_shared/tools/forensics_gate.py fresh \
  --paper-dir "$PAPER_DIR" --anti-ar-commit "$COMMIT"
```

Remember: deterministic-only forensics can raise `HARD_FLAGS` / `SOFT_FLAGS` (useful early warnings to inspect against primary sources), while AI-style signals alone are stylistic impressions and never constitute fabrication evidence.
