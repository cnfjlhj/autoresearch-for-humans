# Workflow Planning Reference (Intake, Options & Design Brief)

> Distilled from `CCFA-Skills/ccf-pipeline-orchestrator/references/workflow-planning/` (MIT License). Use in `plan` mode when a multi-stage research request is ambiguous, broad, or requires comparing distinct routes before committing work.

## 1. Lightweight Intake

Infer what is already clear from project files (`AGENTS.md`, `CURRENT.md`, `PROJECT_GUIDE.md`) and conversation context. Mark unknowns explicitly; ask **only** for `must-know` gaps that change route, scope, privacy, venue, or feasibility.

- **Goal & immediate decision**
- **Current stage**: rough idea · idea selection · literature grounding · experiment design · implementation/debugging · diagnosis · manuscript drafting/revision · rebuttal/resubmission · mixed
- **Available artifacts & constraints** (compute, deadline, target venue, scope limits)
- **Privacy boundary**: `public` (published papers, official rules) vs `private` (unpublished ideas, drafts, internal results, reviews) vs `mixed` — sanitize private text into public-safe queries before external search unless explicitly authorized.
- **Scope diagnosis**: `single-task` (route directly to one owner skill) · `multi-stage` (ordered stages with evidence handoffs) · `too-broad` (split into subprojects first) · `unclear` (ask at most 1–2 decisive questions).

## 2. Approach Options (Only When Genuinely Distinct)

Compare only genuinely different routes. Give the recommendation unless a neutral comparison was requested. Instead of asking the user to rank a menu, show which assumption drives the choice and what would reverse it. Ask only when the answer changes the decision and cannot be recovered from evidence. For example, a fixed replay may answer whether scores change, but not how a learner adapts. If the latter is the real question, explain that gap before seeking new authority.

```text
Option:
Best for:
First concrete step:
Tradeoff / Risk:
Primary owner skill:
```

## 3. Compact Design Brief (Inline by Default)

Do not create a new file unless the user requests a saved brief/plan:

```text
Decision / Goal:
Available Inputs & Verified State:
Constraints & Privacy Boundary:
Prerequisites (satisfied / missing / conflicting):
Recommended Route & Owner Skills:
Evidence Gates & Handoff Conditions:
Open Risks / What Not To Do Yet:
```

For a planning-only request, return the plan without executing side effects or creating scaffolding files.
