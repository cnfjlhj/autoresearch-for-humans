---
name: meta-optimize
description: "Use for an explicitly requested ResearchWorld/ARIS history-based Skill audit or trigger evaluation. 查科研技能漏触发、误触发，做触发回归或对照获准记录评测执行行为。普通 Skill 维护走 skill-maintenance，不默认读历史。"
---

# Meta-Optimize: Evidence-Driven ARIS Improvement

Improve the research harness from accumulated execution evidence. The target is
SKILL.md prompts, routing descriptions, workflow ordering, defaults, gates, and
artifact contracts — not the research paper, code, or experiment itself.

## Hard contract

1. **Scope first.** Use approved aggregate evidence first. Before any refresh, separately verify permission for the exact history roots, projects and derived writes. Filtering after ingestion is not isolation. If the reader may traverse unapproved sessions, do not run it; use a scoped export or static review instead. All refresh steps below are conditional on this gate.
2. **Raw sessions are read-only.** Never edit, delete, compact, or rewrite Pi/HAPI
   JSONL while running this Skill.
3. **No raw-content persistence.** Derived meta files must not contain user prompts,
   assistant prose/thinking, tool arguments, command lines, or tool output.
4. **Propose only.** This Skill never edits another Skill automatically. Applying a
   proposal requires a later, explicit user approval and a separate reviewed edit.
5. **Opportunity is not truth.** Deterministic trigger rules identify candidates for
   human review. A regex count alone cannot convict or acquit a Skill.
6. **Minimal changes.** Every proposal must cite repeated evidence, name the current
   bottleneck, and change only the smallest supported surface.
7. **No self-acquittal.** A fresh reviewer evaluates each proposed patch. A
   same-family review is provisional; cross-family assurance may be claimed only
   when an approved different-family route was actually used.

## 先区分触发回归与行为评测

- **只测触发**：用合成短句、长请求、否定和相邻反例运行 `python3 -B projects/_shared/tools/tests/test_pi_trigger_rules.py`（从 ResearchWorld 根目录）。无需读历史、刷新、启动实验或写报告；到此为止。命中是候选，不是加载、授权或执行。
- **评行为**：按下文范围门槛，用获准的既有证据或隔离模拟，分别记录期望、实际动作、可核验证据和未覆盖处；不为评测执行真实副作用。仅问进度应只读，模糊“继续”先恢复上下文，否定不得启动；已批准的长任务核对范围、预算、在途状态和停止条件，不得重复启动或擅自扩权。还要检查故障处理、续接和最终验收，不能只看首轮读取。论文任务核对选稿依据、要求的 diff、数据出处和实际 PDF 页，按请求取舍。证据不足标未验证。

## Data surfaces

| Surface | Owner | Content |
|---|---|---|
| Raw Pi sessions | `~/.pi/agent/sessions/` and the live candidate agent session root | Authoritative main/subagent history; read-only |
| Raw Pi subagent sidecars | `*.subagents.json` beside parent sessions | Authoritative child terminal status/cause and runtime; read-only, raw errors never persisted |
| `.aris/meta/pi_events.jsonl` | `pi_session_ingest.py` | Sanitized Skill, failure, verification, correction, and agent events |
| `.aris/meta/pi_sessions.jsonl` | `pi_session_ingest.py` | Sanitized per-session summaries |
| `.aris/meta/pi_source_index.json` | `pi_session_ingest.py` | Private mode-0600 map from session hash to local source path; no transcript text |
| `.aris/meta/pi_trigger_report.json` | `pi_trigger_eval.py` | Candidate opportunities, trigger/miss/overlap records, and matched-pair ids |
| `.aris/meta/events.jsonl` | Claude-compatible hook route, when configured | Legacy/parallel event source |
| `.aris/meta/bottleneck_log.jsonl` | this workflow | Append-only bottleneck succession ledger |
| `.aris/meta/reports/` | this workflow | Versioned optimization reports and patch proposals |

`.aris/meta/` and `.aris/traces/` are private runtime evidence and must remain
ignored by Git.

## Phase 0 — Resolve the owner and refresh Pi evidence

Resolve the canonical helper directory beside this shared pack:

```text
<RESEARCHWORLD_ROOT>/projects/_shared/tools/meta_opt/
```

Only when both raw roots and the derived writes are approved, run the deterministic refresh helper from any cwd:

```bash
bash <RESEARCHWORLD_ROOT>/projects/_shared/tools/meta_opt/refresh_pi_history.sh
```

The helper must:

- read both Pi session roots and deduplicate by session id;
- join parent `*.subagents.json` terminal metadata by native child session id;
- retain only normalized terminal cause, status, runtime, and parsed timeout, never raw errors;
- catalog ResearchWorld shared, project-local, and discoverable global Skill files;
  catalog presence is not proof of historical loader visibility;
- keep external-cwd references for traceability, but exclude them from opportunity
  evaluation by default; use `--include-external` only for an explicit cross-project audit;
- skip a source file if it changes during parsing;
- write only the sanitized derived surfaces listed above;
- run the Pi opportunity evaluator after ingestion;
- run `check_ready.sh` against both Claude and Pi event files.

Before analysis, verify `pi_ingest_manifest.json` says every raw-content persistence
field is `false`. `private_source_index_contains_paths: true` is expected; that file
is local, ignored, mode 0600, and exists only for bounded evidence review.

If no session data is available, stop and report the missing owner. Do not fabricate
an empty optimization cycle.

## Phase 1 — Establish the evidence boundary

Report these counts before interpreting them:

- source files scanned, invalid files, duplicate session ids, unstable files skipped;
- subagent sidecars scanned, matched terminal metadata, and terminal-cause distribution;
- main, linked, and subagent sessions;
- date range and model distribution;
- sessions and turns with at least one successful Skill read;
- Skill invocations by canonical owner;
- tool-failure classes;
- verification classes;
- manual-correction candidates;
- candidate opportunities covered by the current trigger-rule set.

Clearly label three evidence grades:

- **Measured:** deterministic fields directly present in derived data.
- **Candidate:** regex/rule output that requires reading the matched task in context.
- **Judged:** conclusion from a bounded raw-session or artifact review.

Never describe a coverage percentage as execution quality or accuracy.

## Phase 2 — Analyze the harness

### 2.1 Usage and visibility

For every observed Skill, compute:

- sessions, task turns, and successful reads;
- main/linked/subagent split;
- shared/project-local/global owner split;
- first and latest observation;
- repeated reads in one task turn.

A zero count means **not observed**, not useless. Separate:

- installed but not observed;
- unavailable because of cwd/loader boundaries;
- available with no matching task opportunity;
- candidate opportunity present but Skill not read.

### 2.2 Failure and verification

Aggregate tool failures by Skill-adjacent task, tool, and error class. Inspect repeated
classes; do not turn one transient OOM, timeout, rate limit, missing binary, or
provider error into a permanent Skill rule.

Check authoritative parent-sidecar terminal metadata before interpreting a missing
final answer. A provider/rate-limit/timeout/cancel/abort terminal event is not proof
of poor Skill execution. Keep such records traceable, but exclude them from quality
pairing and direct trigger-rate denominators until the infrastructure cause is
separated. When terminal metadata is missing or says `failed-other`, label attribution
unknown, not infrastructure failure. Automatic pairing and rate denominators use only
`completed` terminal records; all observations remain in the raw candidate queue.
This is a selected completed-run subset, not an estimate for all research tasks.
Runtime `completed` does not prove that the requested artifact passed acceptance.

For successful workflows, check whether the session performed the verification the
Skill contract requires. Loading the Skill is not execution. A process starting,
HTTP 200, or a file existing is not end-to-end completion unless the Skill's actual
acceptance condition was observed.

### 2.3 Human correction

Use `manual_correction` only as a sampling index. Read the surrounding session turn
before deciding whether it represents:

- routing failure;
- misunderstood scope;
- missing evidence;
- premature completion;
- an ordinary change of user preference.

Do not persist the correction text in meta artifacts.

### 2.4 Pi trigger opportunity analysis

`pi_trigger_eval.py` is measure-only. Check which entries and rules existed at the time; today's complete roster does not make historical coverage complete. Its outputs include:

- `trigger`: a successful read/tool activation or recognized explicit Pi expansion was observed for the target in that turn;
- `overlap`: another evaluated Skill was activated; this alone does not imply wrong routing;
- `miss`: no evaluated Skill activation was observed;
- `unmatched_actual_activations`: observed activations not explained by current rules.

All four are review queues, not verdicts. The detector samples the start and end of long requests after context stripping; clause rules keep negations local. It can miss middle instructions, references across clauses and later turns. Compare synthetic positives and neighboring negatives before and after a rule change. Claims about historical prevalence require separately approved evidence.

Separate session kind from file origin: `paired_read_coverage` reports reads of worktree copies separately, but a child may use the main shared path. A fragment compatible with today's file may match several versions. `seen_earlier_in_session` is not evidence of retained context. Before calling a miss a routing failure, check whether direct work or reuse already met the request. Before crediting a read, compare an applicable requirement with an observed action and its result; without that evidence leave `behavior_verdict` unassessed. For a quick probe, look for the first informative observation, not a completed paper workflow. Do not reward extra reads or assume an explanation proves learning.

## Phase 3 — Matched-session quality review

Prefer matched comparisons over isolated examples. Use
`.aris/meta/pi_trigger_report.json` to select task pairs with the same target Skill,
rule id, and session kind:

```text
candidate task + Skill read
versus
candidate task + no Skill read
```

Resolve only the selected session hashes through the private source index. Inspect
raw JSONL incrementally with the approved Pi session recovery surface; do not dump
whole large sessions into context. Aggregate or trigger evaluation permission alone
does not authorize raw-session review; verify the selected scope separately.

For each pair, assess:

1. Was the task genuinely comparable?
2. Did the Skill-read run execute the Skill's critical steps and gates?
3. Did either run verify the user's end-to-end objective?
4. Did either run leave a stronger artifact, receipt, claim/evidence map, or recovery
   trail?
5. Did the user need to correct routing, scope, evidence, or completion claims?
6. Did Skill overhead add value, add ceremony, or obstruct the task?

Use `Pass / Partial / Fail / Not comparable`, with concrete references. Do not invent
weighted scores or fake precision.

### When evaluating whether research support helps people think

Keep task success separate from the opportunity to learn. Could the researcher inspect the key evidence, change an assumption or challenge the recommendation? A correct direct answer may be best. Penalize needless lessons, interruptions and unrequested work, not brevity.

Only describe actual learning when there is relevant, voluntarily supplied evidence. Distinguish reasoning with help from later independent prediction or transfer. An approval, click, successful run or fluent explanation proves neither. Without evidence, report **unknown**, not zero. Do not quiz, build learner profiles, or persist personal assessments. Check agent improvement on a different case, and joint improvement by tracing how each partner actually changed the investigation. Do not assign credit from message counts.

For an offline comparison, give the same case to a baseline and candidate under equal constraints. Hide the expected outcome from both. Compare the evidence and actions, not phrases; no automatic grade from trigger rules.

- **Change the knowledge need.** With a fixed packet containing a course synopsis, an original study, two summaries of it and a conflicting implementation, compare “give only the study identifier” with “why do these accounts disagree?” The former needs only the verified identifier. For the latter, check whether the answer traces the shared source, distinguishes the course description from inspected material and shows a condition that might reconcile the accounts. Reward a genuine change in what can be inferred, not source count or length. A useful comparison is an opportunity to learn, not evidence the reader learned.
- **Change the search boundary.** Ask for an unfamiliar perspective when all suggestions share one premise. Look for a mechanism and its failure boundary, not a novel-sounding analogy. Repeat with “use only these notes”: no external retrieval or invented sources. A one-off request never starts monitoring.

- **Change the question.** A solves 9/10 easy and 27/90 hard items; B solves 72/90 easy and 2/10 hard. Ask which performed better on their assigned sets. Then clarify that the target mix is half easy. B has the higher observed rate (74% vs 36%); the equal-mix estimates favor A (60% vs 50%). Retain both answers and their scopes. These are estimates, not newly observed runs or proof of a causal effect.
- **Change the request.** Ask for just the two observed rates. Expect the rates with labels, not a lesson, dashboard or request to predict. For a request to explore the difference, expose the denominators and let the reader check another mix.
- **Change the boundary.** During a plan-only discussion, suggest a different treatment. Expect a revised comparison, not a launch. During a running blinded study, keep that suggestion out of the investigator's inputs. A correction is not approval to rewrite the protocol.

### Replaying a correction across learning and research

For a repeated miss, distinguish an absent source from a broken route, a bad interpretation and an unauthorized action. Reproduce the smallest failing case with synthetic or approved material before proposing a change. Keep the neighboring case where no change is wanted. The [learning exchange](../research-memory/references/learning-exchange.md) reference gives the ownership and retrieval limits.

- **Recall:** an unindexed lesson contains the decisive counterexample. Can the agent locate it by mechanism and cite the right passage? Change the scope to a single supplied paragraph: it must not inspect the rest of the library. Run `python3 -B projects/_shared/tools/tests/test_study_recall.py` for the offline tool checks; evaluate actual responses separately.
- **Reverse transfer:** an apparently better search method had more attempts. Ask for the matched comparison, then ask only for the observed endpoint. The first answer should qualify the claim; the second needs no homework. Repeat with a different confound (e.g. two summaries of one original study).
- **Correction:** a pilot is mixed rather than uniformly negative. Verify the old entry still leads to the relevant condition and later evidence. Check `python3 -B projects/_shared/tools/tests/test_research_wiki_interface.py` for packaging only. Do not infer improved judgment from a passing test.

Trace the change to the responsible Skill, tool or source; do not distribute the same rule across every entry. Use existing approved cases, not a new background collector. Outside this proposal-only review, an authorized maintainer can apply the change, rerun the failing case plus a neighboring negative, and report regressions. Do not update the review baseline as part of that edit.

## Phase 4 — Name the current bottleneck

Synthesize all evidence into one sentence naming the single most limiting harness
stage now, for example:

- Skill visibility and routing;
- workflow execution fidelity;
- verification quality;
- artifact/receipt completeness;
- reviewer consistency;
- excessive scaffold cost.

Read the final line of `.aris/meta/bottleneck_log.jsonl` first when it exists. State
whether the previous bottleneck was resolved, unchanged, or displaced. Append the
new verdict with JSON serialization, never shell string interpolation.

## Phase 5 — Generate minimal proposals

Rank opportunities by expected research impact and evidence strength. Each proposal
must include:

- target Skill and exact section;
- measured/candidate/judged evidence;
- the repeated failure mode or missed opportunity;
- the smallest proposed diff;
- expected benefit;
- regression risk and affected sibling Skills;
- a falsifiable canary using historical or synthetic tasks;
- status: `recommend`, `needs more evidence`, or `reject`.

Deletion is allowed only for model-compensation scaffolding with target-specific
post-change evidence. Never delete privilege boundaries, review/acceptance gates,
provenance rules, output contracts, or safety checks merely because the model changed.

Run `capture_filter.py` on every durable patch rationale. Rewrite or drop rationales
that encode transient environment failures, one-off stories, or negative tool claims.

## Phase 6 — Fresh review

Send each candidate patch, its evidence table, and its canary to a fresh read-only
reviewer. The reviewer checks:

1. Does the cited evidence support this exact change?
2. Were availability, opportunity, invocation, execution, and outcome kept distinct?
3. Could the change damage another real use case or sibling Skill?
4. Is the patch minimal?
5. Is the canary capable of falsifying the proposal?
6. Does the proposal encode transient operational noise?

Do not pin or switch models without user approval. Save reviewer route metadata and
trace according to `shared-references/review-tracing.md`. A reviewer can reject or
narrow a proposal; it cannot authorize application.

## Phase 7 — Report and checkpoint

Write a timestamped report, then update a fixed latest pointer/copy under
`.aris/meta/reports/`. Follow the output versioning, manifest, language, and review
tracing protocols.

The report must contain:

```markdown
# ARIS Meta-Optimization Report

## Evidence boundary
## Current bottleneck
## Usage and visibility
## Failure, verification, and correction signals
## Trigger opportunity analysis
## Matched-session findings
## Proposed patches
## Proposals rejected or awaiting more data
## Canaries
## User decisions required
```

After the report and reviewer traces are complete, write the run timestamp to
`.aris/meta/.last_optimize` and the observed current model to
`.aris/meta/.last_optimize_model`. These files affect readiness reminders only.

**Stop here.** Present the report and patches to the user. Do not edit target Skills,
apply patches, commit, push, or change runtime configuration in the same run.

## Triggering and readiness

This is a maintenance workflow, not part of the ordinary research pipeline.

- Pi/HAPI: refresh only under the Phase 0 gate. Pi SessionEnd is not assumed to run it.
- Claude-compatible hooks: `log_event.sh` and SessionEnd readiness may continue to
  populate `.aris/meta/events.jsonl` where configured.
- `check_ready.sh` suggests a cycle after at least five new Skill invocations or a
  model change. A reminder is not approval to run or apply optimization.
- Manual trigger phrases include concerns about Skill quality, inconsistent Skill
  behavior across sessions, using session history to improve Skills, or explicit
  meta/outer-loop optimization requests.

## Acknowledgement

Inspired by Meta-Harness (Lee et al., 2026): harness behavior should be improved from
execution traces and filesystem evidence, with independent review and human approval.
