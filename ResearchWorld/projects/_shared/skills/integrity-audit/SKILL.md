---
name: integrity-audit
description: "Use when verifying experiment code and ground-truth provenance, paper claims against raw results, citation existence/metadata/support and forensic consistency. 核对论文数字和来源、查合并表格的空缺/错位、通查全篇是否一致、核验引用。Supports targeted checks without a full audit."
---

# Integrity Audit

Verify research claims, numbers, experiment code, and citations against primary inspectable evidence for: **$ARGUMENTS**

## Core Principles

- **Purpose: make science reliable, not defensive**: Integrity checks help catch real mismatches, stale numbers, broken citations, and protocol drift early. Report findings plainly and accurately without assuming bad faith.
- **Trace to primary sources**: Anchor every verified or flagged item to an inspectable file (`file:line`, table/figure, raw output, config) or canonical bibliographic record. Never invent missing numbers or repair gaps by guesswork.
- **Numerical claims**: Bind the metric to the right run, slice, units and denominator. Recompute before rounding. State both values, direction and units (percentage points vs relative percent); check each occurrence against its own scope. `verified` from `evidence_check.py` only confirms occurrence. Do not assume which checks another tool performed. Mark ambiguous mappings unverified.
- **Keep four judgment categories distinct** (never collapse them):
  1. **Unverified / Missing Coverage（尚未验证）** — required raw outputs, code, logs, or external records were unavailable or outside the current observability level (`L0` text/PDF only · `L1` LaTeX source · `L2` code + raw results).
  2. **Unsupported / Overstated（主张未被支持）** — inspected evidence is insufficient for the stated claim strength or scope (e.g., small pilot described as comprehensive, or missing test for a claimed mechanism).
  3. **Contradicted by Evidence（与证据矛盾）** — reported numbers, comparisons, or cited claims disagree with raw files or the cited paper's actual content (may result from clerical error, stale update, or config/metric mismatch).
  4. **Confirmed Integrity Issue（确认的诚信问题）** — concrete, inspectable evidence of improper presentation or distortion (e.g., model output presented as dataset ground truth without proxy disclosure, self-output normalization distortion, phantom result files reported as observed, or fabricated references).
- **Anomalies are leads, not verdicts**: Deterministic flags, AI-style signals, or a single mismatched table number must be investigated against primary records—never automatically escalated into a fabrication accusation.
- **Match scope to the request**: Run only the targeted mode requested (`experiment`, `claim`, `citation`, `forensics`) unless the user asks for `full`.
- **Shared experiment discipline**: Follow [`../shared-references/experiment-integrity.md`](../shared-references/experiment-integrity.md) (respecting the different goals of exploratory mechanism studies, engineering smoke tests, and publication-facing comparisons).
- **Honest provenance & read-only default**: Report actual observability level (`L0`/`L1`/`L2`) and verification independence (`cross-family` / `same-family` / `self-check` / `deterministic-only`, plus whether fresh zero-context isolation was used). Do not rewrite manuscripts or mutate `.bib` files unless edits are explicitly requested.

### 定稿与合并表格（按需）

- 以用户指定稿或项目定稿记录锁定版本，核对主文件、实际包含的章节及交付 PDF；不按文件名或时间猜。版本不明先澄清，不能证明同版时分开报告。
- 对照合并前各表和原始结果，按方法、数据集、指标及单位逐行列映射，检查跨行/列、漏项、重复和错位。区分合并占位、明确不适用、未测与来源不明；空白或横线不等于零。逐项给表号、单元格、源位置及缺证项，不猜填、不自动补跑。
- 要求全篇核对时，沿同一指标查摘要、正文、图表注、结论和附录，核对实际 PDF 页面的数值和表头对应关系；列出未覆盖处。全篇查数仍是 `claim`，不自动扩成 `full`。

## Modes & On-Demand References

Load **only** the reference matching the requested verification focus:

| Mode | Focus | Reference & Backing Tools |
|---|---|---|
| `experiment` | Eval/training code, ground-truth provenance, score normalization, dead metric code, smoke/toy substitution vs full protocol | `references/experiment-audit.md` + `projects/_shared/tools/evidence_check.py` *(emits `EXPERIMENT_AUDIT.md` when requested)* |
| `claim` | Zero-context tracing of paper numbers, deltas, rounding, seeds/configs, and table/caption consistency against raw result files | `references/claim-audit.md` + `projects/_shared/tools/evidence_check.py` *(emits `PAPER_CLAIM_AUDIT.md/.json` when requested)* |
| `citation` | Existence, bibliographic metadata (authors/year/venue/DOI/arXiv), and context-support check per `\cite{...}`; supports `--soft-only` (freeze `.bib`, propose text softens only) and `--uncited` | `references/citation-audit.md` + `projects/_shared/tools/citation/` *(emits `CITATION_AUDIT.md/.json` when requested)* |
| `forensics` | Deterministic claim ledger, numeric/table self-consistency (GRIM/GRIMMER/arithmetic), presentation & style signals, plus optional policy gate | `references/deep-forensics.md` + vendored `projects/_shared/vendor/Anti-Autoresearch/tools/*` + `projects/_shared/tools/forensics_gate.py` |
| `full` | End-to-end pre-submission verification across all inspectable layers | Combine applicable modes in order: `experiment` → `claim` → `citation` → `forensics` |

## Output Contract

Include only sections relevant to the requested mode:

- **Scope & Provenance**: mode(s) run, observability level (`L0`/`L1`/`L2`), exact artifacts inspected, and independence status (context isolation + model family or deterministic-only).
- **Verification Summary**: counts across *Verified / Supported*, *Partially Supported*, *Unsupported / Overstated*, *Contradicted by Evidence*, *Confirmed Integrity Issue*, and *Unverified / Out of Scope*.
- **Anchored Findings**: severity (`Blocker` / `Major` / `Minor`), exact `file:line` / table / cite key, observed evidence vs text claim, category from the four distinctions above, and minimal safe remediation.
- **Unverified Coverage**: explicit list of unavailable files, skipped web checks, or dimensions not run.

## Enclosing Pipeline Compatibility

When invoked by structured submission workflows (`research-pipeline`, `rebuttal` resubmission mode, `academic-presentation`, `overleaf-sync`), follow the artifact schemas in `references/{experiment-audit,claim-audit,citation-audit,deep-forensics}.md` and `../shared-references/assurance-contract.md` so `PAPER_CLAIM_AUDIT.json/.md`, `CITATION_AUDIT.json/.md` (including `--soft-only` / `--uncited`), `EXPERIMENT_AUDIT.md`, and `forensics_gate.py` / `verify_paper_audits.sh` checks work seamlessly.

Hand off scientific/novelty/framing judgment to `research-review`, and authorized manuscript rewrites to `paper-write`.
