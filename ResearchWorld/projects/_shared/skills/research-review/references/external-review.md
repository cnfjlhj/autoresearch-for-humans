# External & Local Agentic Review Services (ARD-Review & paperreview.ai)

Use **only** when the user explicitly wants to run the local **ARD-Review** agentic review pipeline or submit an approved PDF to the external **paperreview.ai** service. Neither tool is mandatory for ordinary manuscript review.

> **Hard Authorization Gate — both routes**: A locally launched reviewer can still transmit paper text and tool-read files to model/embedding services. Before either route runs, identify the actual endpoint/provider(s), models, authorized material paths and disclosure scope, and obtain explicit authorization for that destination and material. For `paperreview.ai`, also verify the exact final PDF. Unknown or unapproved destinations mean **NOT_RUN**; an installed client, API variable or a request prepared on disk is not permission to transmit.

---

## Option 1: Local Agentic Review (ARD-Review)

Runs the ARD-Review two-stage pipeline (**Harsh Critic → Merger**) reading the full paper from disk in chunks with zero author context or project memory.

**Local process is not local inference.** Inspect the selected installation's actual non-secret provider settings without retrieving or printing credentials. The currently vendored `code/tools.py` defaults an unset `REVIEW_API_BASE_URL` to `https://openrouter.ai/api/v1`; calibration can also use an embedding service and download a corpus/index. `--no_cal` disables calibration only, not model requests or paper transmission. Resolve and authorize every actual destination before launch; if the route is unknown, stop. Do not silently change API/model configuration to make it run.

### Prerequisites

Inspect an existing installation first. Cloning, installing dependencies and applying a transport patch below are setup changes requiring separate authorization; they are not automatic consequences of asking for a review. A prepared environment or successful import is not an executed review.

1. Clone ARD-Review (first use per machine):
   ```bash
   git clone https://github.com/weathon/ARD-Review.git "$SHARED_TOOLS/ard-review"
   ```
2. Apply the local chat-completions patch (switches transport from `/responses` to `OpenAIChatCompletionsModel` `/chat/completions` to avoid 500 errors on OpenAI-compatible endpoints, and raises `max_turns` to 200 so long papers with appendices are read completely):
   ```bash
   cd "$SHARED_TOOLS/ard-review"
   patch -p1 < "$SHARED_SKILLS/research-review/patches/ard-review-chat-completions.patch"
   ```
3. Python 3.12+ venv with `pip install -r code/requirements.txt`.
4. Required environment variables (no silent defaults):
   - `REVIEW_API_KEY`, `REVIEW_API_BASE_URL`, `REASONING_EFFORT` (`low|medium|high|max`)
   - `HARSH_MODEL`, `MERGER_MODEL`, `EXTRACTOR_MODEL`
   - `REVIEW_EMBEDDING_MODEL` (only needed without `--no_cal`)

### Running

Convert the full PDF to text first—do **not** pass a raw PDF directly to ARD-Review because its default conversion truncates after 10 pages and drops appendices:

Use the already approved interpreter (`ARD_PYTHON`) and **absolute** approved PDF/text paths. Preserve an existing text artifact rather than overwriting it. Only after destination/material authorization:

```bash
set -euo pipefail
: "${ARD_PYTHON:?Set the already approved ARD virtualenv interpreter}"
[[ "$APPROVED_PDF" == /* && "$PAPER_TEXT" == /* ]] || exit 2
[[ ! -e "$PAPER_TEXT" && ! -L "$PAPER_TEXT" ]] || exit 2
umask 077
: "${PRIVATE_REVIEW_PARENT:?set an approved absolute private directory outside shared tools}"
[[ "$PRIVATE_REVIEW_PARENT" = /* ]] || exit 1
REVIEW_RESULTS_DIR=$(mktemp -d "$PRIVATE_REVIEW_PARENT/review.XXXXXXXX") || exit 1
export REVIEW_RESULTS_DIR
pdftotext -layout "$APPROVED_PDF" "$PAPER_TEXT"
test -s "$PAPER_TEXT"
cd -- "$SHARED_TOOLS/ard-review"
"$ARD_PYTHON" code/main.py --single_paper "$PAPER_TEXT" --no_cal --skip_calibration
```

The current CLI uses `--single_paper`, not `--input`. Recheck the selected installation's non-secret CLI contract if its version differs; do not import/start a model-backed service merely to infer a missing flag.

Outputs: `$REVIEW_RESULTS_DIR/reviews/<paper>_review_<timestamp>.md` (post-Merger) and raw Harsh Critic output in `$REVIEW_RESULTS_DIR/pipeline.log`. Save a `before/` snapshot if you plan to compare against later edits.

### Mandatory Output Degradation Checks (Do Not Skip)

Some models emit native tool-call delimiters (`<｜DSML｜tool_calls>`, `<｜tool_calls｜>`) that the SDK cannot parse, causing the Harsh Critic to degrade to one sentence and the Merger to output an inflated score (e.g., 8.0 instead of 6.0):

1. **Harsh Critic sanity check**: Inspect `results/pipeline.log`. If the raw critique is shorter than ~500 characters or contains unparseable native tool-call markers, treat Stage 1 as **failed**—do not trust the Merger score; rerun with a different `HARSH_MODEL` or report the failure.
2. **Merger integrity check**: If the final review's `Removed Points` notes that the Harsh Critic output was non-substantive, mark the run invalid.

With `--no_cal`, treat the numeric score as a relative internal signal; the **weakness report** is the primary deliverable. Running a second model family and intersecting independent weaknesses gives stronger signal—always verify every adopted factual claim against the manuscript.

---

## Option 2: External Review via `paperreview.ai`

### Scripts (under `research-review/scripts/`)

- `scripts/submit_http.py` — preflight / submit an approved PDF to `paperreview.ai`
- `scripts/watch_review.py` — poll and retrieve completed review results
- `tests/test_paperreview_scripts.py` — unit tests for submission & polling helpers

Consult script `--help` / headers for exact flags.

### Mandatory Safety & Disclosure Rules

1. **Explicit approval & final PDF check**: Confirm the user is permitted to disclose the PDF to `paperreview.ai` and has explicitly approved the exact final PDF path before invoking `--submit`.
2. **Dry-run first**: Prefer a dry-run / preflight check when the user has not yet confirmed live upload.
3. **Credential & PII isolation**: Pass `--email` explicitly only when invoking `--submit`; never hard-code or echo personal email addresses. Keep access tokens strictly in the gitignored token file—never in saved review artifacts, terminal summaries, commits, or chat transcripts.
4. **Private artifacts**: Do not publish or commit generated `*.paperreview.*` artifacts by default.
5. **Honest stage reporting**: Report distinctly whether you validated, submitted, polled, or retrieved results.
