> Optional mode: use only when the user explicitly requests a full multi-track parallel review.

# Full-Parallel Tracks Protocol (research-review)

This protocol defines an explicitly requested track-by-track paper review using the current canonical references, with auditable coverage. The track list is not proof that every legacy module was ported verbatim or that every review executed.

## Mode Selection

- **Default**: `targeted` (run only relevant tracks, always produce final synthesis).
- **Full-Parallel**: run **all tracks** below, even if some are partially `SKIP` due to missing inputs.

Activate Full-Parallel only when the user explicitly requests all review tracks. A general full-paper review or a request to parallelize selected checks does not authorize seven review calls. Keep targeted mode for the requested subset.

## Core Rule: Track Independence

Treat each track as an independent “mini-reviewer”:

- Do **not** reuse conclusions across tracks.
- Do **not** let one track’s framing bias another track’s critique.
- Do **not** remove findings because “another track already said it”.
- It is acceptable (and expected) to be redundant.

After all tracks finish, produce a synthesis that de-duplicates and resolves conflicts.

## Track List (Must Run in Full-Parallel)

Each track produces its own section in the final report. All tracks must be visible.
Record each track's actual route, inspected inputs and execution/coverage status. A missing input or unavailable authorized reviewer is NOT_RUN/PARTIAL/SKIPPED with a reason, never a fabricated finding or passing review. Resolve real host capabilities and data authorization first; these track labels do not guarantee independent model families.

1) **Track A — Paper Self-Review (paper-level QA)**
   - Sources: [scientific review workflow](workflow.md), [scientific criteria](rubric-and-calibration.md) and [desk checks](desk-checks.md).
   - Output: structure/logic/citations/figures/writing checklist + findings

2) **Track B — Academic Paper Helper (LaTeX + templates + fix-ready text)**
   - Sources: [paper compilation](../../../paper-compile/SKILL.md) and [table/citation conventions](../../../paper-write/references/table-and-citation-guide.md). Review does not authorize manuscript edits.
   - Output: concrete paste-ready text blocks and LaTeX troubleshooting notes

3) **Track C — ML Paper Writing (narrative + reviewer attacks)**
   - Sources: [scientific storyline](../../../paper-write/references/storyline-blueprint.md) and [rhetorical defense](../writing-review/rhetorical-defense.md).
   - Output: What/Why/So-what + Top-5 likely reviewer attacks + defense text suggestions

4) **Track D — Anti-AI Polish**
   - Source: [meaning-preserving prose review](../writing-review/anti-ai-and-rhythm.md).
   - Output: pattern detection + rewrites + (optional) quick scoring rubric

5) **Track E — LaTeX Rhythm Refinement**
   - Source: [revision and LaTeX checks](../writing-review/revision-and-latex.md).
   - Output: 1–3 targeted rhythm rewrites + verification checklist (citations preserved)

6) **Track F — Citation Audit (Claim-level)**
   - Sources: [citation integrity](../../../integrity-audit/references/citation-audit.md) and [actual citation tools](../../../../tools/citation/README.md).
   - Output:
     - If bibliography/sources are missing: emit `SKIP` with a precise reason and what’s needed.
     - If sources exist: produce the legacy-style audit report.

7) **Track G — Rebuttal / Review Response**
   - Sources: [rebuttal strategy](../../../rebuttal/references/response-strategy.md) and [rebuttal workflow](../../../rebuttal/SKILL.md).
   - Output:
     - If reviewer comments are provided: point-by-point rebuttal draft + revision plan.
     - If comments are absent, report this track as inapplicable or provide a clearly hypothetical readiness analysis only when requested; do not invent actual reviewer comments.

## Post-Track Synthesis (Mandatory)

After all tracks:

1) Produce **Section-by-section review** (final, consolidated).
2) Produce **P0/P1/P2** prioritized issue list (final, de-duplicated).
3) Produce **Revision plan** (3–8 items) with acceptance criteria.
4) Produce **Conflicts & resolutions**:
   - List any disagreements between tracks.
   - Explain which recommendation is adopted and why.

---

# Report Template (research-review · Full-Parallel)

Use this as a coverage aid for the explicitly requested full-parallel mode, adapting presentation to the user's format. It is not a mandatory fixed report for ordinary targeted reviews.

## Header

- Paper context: venue (ICML/ICLR/NeurIPS/AAAI), submission stage (draft/blind/camera-ready), scope (full paper vs sections).
- Inputs received: LaTeX excerpt / PDF / reviewer comments / bibliography presence.
- Mode: `targeted` or `full-parallel`.

## Tracks (Full-Parallel Only)

If mode is `full-parallel`, include all sections below and keep them visible:

### Track A — Paper Self-Review

- Structure review findings
- Logic consistency findings
- Figures/tables findings
- Writing clarity findings
- Final checklist (checked/unchecked)

### Track B — Academic Paper Helper

- Paste-ready fixes (at least 2 blocks if issues exist)
- LaTeX pitfalls (if relevant)
- Suggested structural templates (if requested)

### Track C — ML Paper Writing (Narrative + Reviewer Attacks)

- One-sentence contribution (as understood; ask for confirmation if needed)
- What/Why/So-what assessment
- Top-5 likely reviewer attacks + defense text suggestions

### Track D — Anti-AI Polish

- Pattern detections (>= 3 types if issues exist)
- Revised version(s)
- Optional quick scoring (if user wants)

### Track E — LaTeX Rhythm Refinement

- Targeted rewrites (1–3)
- Verification checklist (citations/LaTeX preserved)

### Track F — Citation Audit (Claim-level)

- `SKIP` (with reason + required inputs) OR legacy-style audit report

### Track G — Rebuttal / Review Response

- If reviewer comments exist: classification + strategy + rebuttal draft + revision plan
- Else: inapplicable without reviewer comments, or an explicitly requested hypothetical readiness analysis, clearly labeled.

## Final Synthesis (Always)

### View A — Section-by-Section Review (Consolidated)

For each section:
- What works (1–3 bullets)
- Missing/unclear (P0/P1/P2 tagged)
- Concrete fixes (paste-ready when feasible)

### View B — P0/P1/P2 Issue List (Consolidated)

Each issue must include:
- Priority: P0/P1/P2
- Category
- Where (section + anchor)
- Problem
- Fix
- Verification (if needed)

### Minimal Revision Plan (3–8 items)

- Task → acceptance criteria → dependency notes

### Conflicts & Resolutions

- Track disagreements (if any) + the adopted resolution and rationale
