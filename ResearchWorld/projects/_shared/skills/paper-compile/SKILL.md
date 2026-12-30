---
name: "paper-compile"
description: "Use when compiling LaTeX papers, fixing errors, verifying PDF output or checking submission readiness (format, page limits, anonymity, metadata, AI disclosure, artifacts). 编译论文、生成 PDF、检查定稿 PDF 排版、看表格是否溢出、投稿检查、会议格式。"
---

# Paper Compile & Submission Check

Compile LaTeX sources to a clean PDF, or run an explicit venue submission readiness check for: **$ARGUMENTS**

先按用户指定或项目定稿记录核对版本、实际入口、包含章节和目标 PDF；不要凭最新时间、文件名或默认 `main.tex` 猜。冲突时先澄清。只查现有 PDF 就直接检查该文件，不重编、不改稿；以下构建命令的文件名按实际入口替换。

## Two Independent Modes

Choose the mode from the user's request — **do NOT force a full submission check on routine draft compiles**:

1. **`compile` (Default)**: Clean LaTeX build, diagnose and fix compilation errors, verify PDF integrity, page count, undefined refs/citations, fonts, and stale `.tex` files.
2. **`submission-check` (On-Demand — only when preparing submission or explicitly requested)**: Load [`references/submission-check.md`](references/submission-check.md) and run venue-format, package, anonymity, PDF metadata, AI-disclosure, and artifact-readiness checks using `scripts/` and verified current official venue rules.

---

## Mode 1: `compile` (LaTeX Build & Verification)

### Constants

- **COMPILER = `latexmk`** (handles multi-pass build automatically)
- **ENGINE = `pdflatex`** (default; switch to `xelatex` or `lualatex` for CJK / custom fonts)
- **MAX_COMPILE_ATTEMPTS = 3** — if the same error class repeats after two attempts, preserve `compile.log` and request focused help rather than looping blindly.

### Workflow

1. **Verify prerequisites & entry files**: confirm `pdflatex`/`xelatex`, `latexmk`, `bibtex`/`biber`, `main.tex`, `references.bib`, and referenced figure paths exist. If LaTeX is missing, report concrete install commands instead of failing silently.
2. **Build into a fresh output directory**, or the project's documented equivalent. Preserve previous outputs and source files; do not run destructive cleanup by default. This is a **Bash** example for the default engine:
   ```bash
   set -euo pipefail
   cd -- "$PAPER_DIR"
   umask 077
   BUILD_DIR=$(mktemp -d "${TMPDIR:-/tmp}/paper-build.XXXXXX")
   printf 'Build directory: %s\n' "$BUILD_DIR"
   latexmk -pdf -outdir="$BUILD_DIR" -interaction=nonstopmode -halt-on-error main.tex 2>&1 | tee "$BUILD_DIR/compile.log"
   test -s "$BUILD_DIR/main.pdf"
   ```
   `pipefail` propagates compiler or logging failure; an old PDF or successful `tee` is not a successful build. Use the project's `-xelatex` / `-lualatex` entrypoint when needed, preserving the same exit-status and fresh-artifact checks.
3. **Diagnose from the failed command's driver/engine logs**; use the final successful engine/BibTeX/Biber logs to determine which warnings remain:
   - Missing `.sty` packages, undefined `\ref`/`\cite` (`??` / `[?]`), missing figures or extension mismatches, BibTeX syntax errors, missing `\crefname` declarations, leftover `[VERIFY]` markers, severe overfull `\hbox` (>20pt).
   - Never delete user source files or overwrite an earlier delivered PDF to hide failure. Keep the new build's logs and path; first-pass undefined-reference messages in an accumulated multi-pass driver log do not prove that references remain unresolved.
4. **Post-compilation verification**:
   - Confirm that this successful invocation produced `$BUILD_DIR/main.pdf` and that `pdfinfo "$BUILD_DIR/main.pdf"` can parse it. A nonzero compiler/logging exit is FAILED even if a PDF exists.
   - 检查实际交付 PDF 的渲染页（如用 `pdftoppm`）。看改动页及相邻分页，尤其是合并表头、空白格、截断、重叠、浮动体和交叉引用；要求全篇就逐页查，报告路径、页码与未查范围。编译成功或仅抽取文本不等于版面通过；看不到页面标 `NOT_VERIFIED`。
   - Inspect the **final** `$BUILD_DIR/main.log` and bibliography log for remaining undefined refs/citations; inspect relevant rendered text/pages when ambiguous. Do not use earlier-pass warnings from accumulated `compile.log` as a final verdict.
   - Inspect `pdffonts "$BUILD_DIR/main.pdf"` and its `emb` column for each required font. A missing inspection tool is NOT_VERIFIED, not YES or NO.
   - Check orphaned section files under `sections/` or `sec/` not `\input`-ed by `main.tex`.
   - Verify page count accurately according to the venue's counting rule:
     - Use the current official **venue, year, track and submission stage** rule for body, references, appendix and supplementary material. Do not infer one counting rule from an ML/AI or IEEE label.
     - Without a verified applicable rule, report measured PDF total pages and observed section boundaries, but mark counted-limit compliance **NOT_VERIFIED**. Routine draft compilation does not require inventing a target venue or fetching every CFP.

### Compilation Report

```markdown
## Compilation Report
- **Build status**: SUCCESS / FAILED (actual compiler and logging result)
- **Document verification**: PASS / FAIL / PARTIAL / NOT_VERIFIED (final refs/citations, PDF and fonts)
- **PDF**: <fresh build path> (<size>)
- **Pages**: <main body> + <references> + <appendix> (total <N>)
- **Errors fixed**: <list or none>
- **Warnings remaining**: <undefined refs/cites, severe overfull hbox, stale files>
- **Fonts embedded**: YES / NO / NOT_VERIFIED (actual inspected `emb` column)
```

---

## Mode 2: `submission-check` (Venue & Package Readiness Gate)

Activate when the user is preparing submission/camera-ready or asks for format, anonymity, page-limit, AI-disclosure, or artifact checks:

1. Read [`references/submission-check.md`](references/submission-check.md).
2. Always verify **current official venue/year/track rules** (never treat a past-year guide or profile as current policy; mark unverified items `NOT_VERIFIED`).
3. Run the matching local preflight script in `scripts/` (`check_icml2027.py`, `check_acl2027.py`, `check_cvpr2027.py`, or `check_venue_profile.py` with `references/venue-profiles/*.json`) and inspect `pdfinfo` / `pdffonts` / `compile.log`.
4. Route substantive fixes to their owners: prose/page tightening → `paper-write`; figure/layout defects → `scientific-visualization`; numerical/citation accuracy → `integrity-audit`; post-review edits/resubmission isolation → `rebuttal`.

## Key Rules

- Never silently suppress warnings or claim a clean build from an old cached PDF.
- Never rewrite paper scientific claims during compilation or submission checking.
- Never upload, push to Overleaf, or submit to any portal without explicit user authorization.


## Portable distribution note

Some external venue styles, examples, figure corpora or reference assets are not bundled in this candidate. Use verified official or authorized upstream originals when required. If unavailable, report the gap; never manufacture a substitute or claim verification.
