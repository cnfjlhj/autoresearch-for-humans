# Submission Check Protocol (CCFA-Adapted)

> Adapted from `CCFA-Skills/ccf-submission-checker` (MIT License) for ResearchWorld `paper-compile` (`submission-check` mode).

Use this mode **only** when preparing a real submission, camera-ready package, or when the user explicitly requests a submission/venue readiness check. Do **not** run full submission checks automatically on every routine draft compile.

## Core Rule

Treat submission readiness as a **build, venue-policy, page-budget, anonymity, and artifact-readiness gate**:

1. Verify actual official rules for the **exact venue, year, track, and stage** (submission vs camera-ready vs ARR commitment). **Never** treat a local profile from an older year or a legacy template example as authoritative current policy. Record the official rule URL and check date; mark unverified rules explicitly as `not_verified`.
2. Do **not** rewrite paper prose or invent missing experiments during a submission check. Route content/page edits to `paper-write`, figure defects to `scientific-visualization`, numerical/citation verification to `integrity-audit`, and post-review responses to `rebuttal`.
3. Distinguish `PASS`, `FAIL`, `NOT_APPLICABLE`, and `NOT_VERIFIED`. Missing tools or uninspected logs never imply `PASS`.

## Sub-Modes

- **`venue-format`**: template/style file, page limit (main body vs all-inclusive), double-blind anonymity, author block, required statements (Impact, AI Disclosure, Ethics, Reproducibility, Limitations), supplementary rules.
- **`package-check`**: clean LaTeX/PDF build logs, page count accounting, embedded fonts (`pdffonts`), PDF metadata (`pdfinfo` author/creator leak check), undefined refs/citations, stale unused `.tex` files, `[VERIFY]` markers, file size.
- **`artifact`**: code/data/model release plan, environment/lockfile, seeds, hardware specs, licenses, artifact README, reproducibility checklist.
- **`full`**: `venue-format` + `package-check` + `artifact`.

## Local Preflight Scripts & Venue Profiles

Scripts live in `scripts/` and edition profiles in `references/venue-profiles/`:

- `scripts/check_icml2027.py` — ICML 2027 TeX/PDF preflight (primary contribution type, Impact & AI Disclosure statements, page budget, anonymity)
- `scripts/check_acl2027.py` — ACL 2027 / ARR preflight (long/short track, ARR review vs ACL commitment separation, Limitations/Ethics)
- `scripts/check_cvpr2027.py` — CVPR 2027 TeX/PDF preflight (8-page main-text budget, LLM Usage Statement placement, anonymity)
- `scripts/check_venue_profile.py` — Generic profile-driven preflight against `references/venue-profiles/*.json` (`acsac-2026.json`, `eccv-2026.json`, `ecoop-2027.json`, `imc-2027.json`, or custom venue JSON)
- `scripts/yearly_submission.py` — Shared parser/checker library used by venue preflights

Also consult `../paper-write/references/venue-guides/index.md` for venue navigation before confirming live official rules.

### Manual Checks Scripts Cannot Prove

Local scripts cannot prove:
- Author enrollment / reviewer quota compliance on OpenReview/CMT
- Truthfulness of AI-use or ethics disclosures
- Official review-stage AI authorization or current-year CFP amendments

Always surface these as explicit manual checklist items rather than claiming verified pass.

## Standard Output Shape

```text
Mode: venue-format | package-check | artifact | full
Venue & rule freshness: <venue/year/track/stage> — <official URL + check date or NOT_VERIFIED>
Files checked: <main.tex, main.pdf, compile.log, ...>
Pass/fail checklist:
Build / package issues:
Anonymity / page / font / metadata issues:
Length budget status: <measured pages vs verified limit; main-only vs all-inclusive>
Artifact / reproducibility issues:
Required fixes (with owner skill):
```

Do **not** upload, push to Overleaf, or submit to any portal merely because a readiness check was requested.
