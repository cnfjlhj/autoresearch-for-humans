# Feature Implementation Discipline

Use this reference when implementing a substantial new research component, multi-module prototype, or complex integration where silent assumptions or broken intermediate states would invalidate downstream experiments. Small localized edits to an established codebase do not require staged scaffolding.

## 1. Declare Consequential Assumptions Before Coding

Before writing code that depends on an under-determined choice, decide whether the choice is routine engineering or scientifically consequential:

- **Routine engineering** (decide independently, no ledger needed): variable/helper naming, internal module structure, formatting, harmless logging layout.
- **Scientifically consequential** (declare explicitly BEFORE implementing, and confirm with the researcher if not covered by existing protocols or authorization):
  - Dataset splits, filtering, truncation, or preprocessing semantics
  - Whether failed/invalid rollouts count toward the compute or rollout budget
  - What state is restored on resume/branching (weights only vs optimizer, scheduler, RNG, archive state)
  - Metric definitions, normalization, tie-breaking, or aggregation units
  - Any substitute evaluator, proxy reward, or approximation replacing the intended target

Record consequential assumptions where the project already tracks design decisions (code comments, existing project notes, or the task summary). Create a dedicated `ASSUMPTIONS.md` only for large multi-session builds where inline notes would be lost.

## 2. Spine Before Features (For Complex New Builds)

When building a substantially new pipeline or experimental harness from scratch:

1. **Establish a minimal runnable end-to-end spine first** — real data/input in, real output/metric out through the intended entry point—before layering advanced mechanisms.
2. **Extend incrementally** — add one cohesive capability at a time and run targeted checks covering both the new behavior and relevant invariants affected by the change.
3. **Do not invent ceremonial quotas** — there is no fixed number of rungs, no fixed retry cap, and no automatic `git commit` per step (follow the active repo's Git authorization rules).
4. **Reuse existing spines** — in an already working codebase, extend the real entry point directly instead of rebuilding a parallel skeleton.

## 3. Stub and Placeholder Discipline

Temporary stubs are permitted during staged construction only under strict rules:

- Mark every placeholder explicitly in code (e.g., `# PLACEHOLDER: fixed constant; real scorer pending`) and report it clearly in the build summary.
- **Hard rule**: Never allow a placeholder, mocked verifier, or unimplemented branch to silently produce numbers for a formal benchmark, comparison table, or scientific conclusion. Fail loudly if a placeholder is reached in formal evaluation mode.

## 4. Independent Silent-Assumption Sweep (When High-Risk)

For complex scientific mechanisms or edits that could subtly alter measurement or comparison semantics, an independent fresh reviewer (reading only the requirement and actual diff/code, without the author's rationale) can catch undeclared assumptions the implementer missed.

- Keep the sweep focused strictly on **hidden scientific/semantic assumptions and silent fallbacks**, not style nitpicks or defensive boilerplate.
- Do not force cross-model sweeps on routine bug fixes or low-risk localized edits; if no independent reviewer route is available on the host, state that honestly instead of claiming independent clearance.
