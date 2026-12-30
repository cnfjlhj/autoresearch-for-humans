> Migrated from standalone `ablation-planner` into `experiment-plan/references/ablation-design.md`.

# Ablation Planner

Design targeted ablation studies that isolate **why** a mechanism works (or fails) and separate competing explanations, while keeping compute cost disciplined.

## Context: $ARGUMENTS

## When to Use

- Early or exploratory observations show a behavioral or mechanistic difference and you need targeted component/condition interventions to isolate what drives it (does not require positive main results first)
- Main results exist (or passed `experiment-diagnosis` / `integrity-audit`) and systematic mechanism/component isolation, interaction checks, or sensitivity analyses are needed
- The user explicitly requests an ablation plan or design-choice comparison

## Workflow

### Step 1: Prepare Context

Read available context from the conversation and active project files (do not require legacy paths to exist):

- Method description, hypothesis, and removable/replaceable components (from conversation, project README/protocol, `EXPERIMENT_PROTOCOL.md`, or existing proposal docs)
- Current experiment results (from `EXPERIMENT_LOG.md`, `EXPERIMENT_TRACKER.md`, `EXPERIMENT_JOURNAL.jsonl`, or W&B / run logs)
- Current claims and competing explanations (from `experiment-diagnosis` / `integrity-audit` output or project notes)
- Compute budget and fairness constraints (from project protocol, `~/.codex/ops/hosts/` when relevant, or user constraints)

### Step 2: Design Mechanism-First Ablations

Prioritize **scientific mechanism isolation** first, and anticipated reviewer questions second. If an independent reviewer agent is available and helpful through the current host, you may ask it to challenge blind spots after drafting—never hardcode obsolete model names or require external delegation when local scientific analysis is sufficient (note provenance honestly if external review was or was not used).

Design ablations across three focused categories:

1. **Mechanism & Component Isolation (highest priority)**: remove a component or replace it with a simpler fixed/random/baseline alternative to test whether the hypothesized mechanism is truly responsible.
2. **Competing-Explanation Controls**: control for confounds (compute/rollout budget, parameter count, search breadth, initialization) that could explain the gain without the proposed mechanism.
3. **Key Design Choices & Sensitivity (only when informative)**: test structural alternatives or sensitive hyperparameters that change qualitative behavior—skip dense grid sweeps that add no insight.

For every ablation, specify:

- `name`: exact change (e.g., `remove archive sharing`, `replace learned router with fixed schedule`)
- `what_it_tests`: the specific mechanistic question or confound it resolves
- `expected_if_mechanism_matters`: concrete predicted outcome if our explanation holds vs under the competing explanation
- `priority`: 1 (must-run) to 5 (optional)

Also explicitly list **Unnecessary Ablations** (things that look standard on paper but add no real scientific information—skip them).

### Step 3: Structure the Ablation Plan

```markdown
## Ablation Plan

### Mechanism & Component Isolations (highest priority)
| # | Name | What It Tests | Expected If Mechanism Matters | Priority |
|---|---|---|---|---|

### Competing-Explanation Controls
| # | Name | Confound Ruled Out | Expected Outcome | Priority |
|---|---|---|---|---|

### Key Design Choices & Sensitivity (only where informative)
| # | Parameter / Choice | Values / Variants | What It Tests | Priority |
|---|---|---|---|---|

### Unnecessary Ablations (Intentionally Skipped)
- [Experiment] — why it adds no insight

### Run Order & Estimated Compute
- Order optimized for maximum early discriminating information
- Estimated GPU/NPU-hours and config-only vs code-change split
```

### Step 4: Check Feasibility & Respect Protocol

Before launching anything:

- Verify budget against project `EXPERIMENT_PROTOCOL.md` and live compute availability.
- Separate **config-only** ablations from **code-change** ablations; when equally discriminating, prefer the cheaper, lower-risk option.
- Identify which runs can share baselines or run in parallel.
- If compute exceeds budget, explicitly propose priority cuts rather than silently dropping ablations.

### Step 5: Execute & Record (Only When Authorized)

Do not automatically launch runs unless execution is requested or authorized:

1. Smoke-test each ablation config before full runs.
2. Run in information-maximizing order with descriptive names (e.g., `ablation-no-sharing`).
3. Log every outcome—including negative or null results—in the project's experiment log/journal (`EXPERIMENT_LOG.md` / `EXPERIMENT_JOURNAL.jsonl`).

## Rules

- **Mechanism isolation comes before reviewer appeasement.** Every ablation must answer a real scientific question or rule out a concrete confound.
- Every ablation requires `what_it_tests` and `expected_if_mechanism_matters`. No "just try it" runs.
- Component/mechanism isolations and confound controls take priority over hyperparameter sweeps.
- A config-only ablation is not a prerequisite for a more discriminating code-change comparison.
- Never generate no-op ablations identical to the baseline.
- Always record negative and null ablation results—they are high-value scientific evidence.
