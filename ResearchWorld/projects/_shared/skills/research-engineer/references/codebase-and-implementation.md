# Codebase and Implementation

Adapted from CCFA-Skills (`ccf-research-engineer/references/codebase-and-implementation.md`, MIT License, Copyright (c) 2026 Chaoyue Li) for ResearchWorld.

Use the sections needed for codebase selection, mechanism implementation, or environment repair. Inspect current official project documentation when an API or compatibility decision depends on it.

## Inspect the Existing Project

Locate the actual repository root, current revision and user changes, training/evaluation entry points, configuration composition, dataset preprocessing, model/loss/optimizer construction, and outputs relevant to the task. Follow an actual sample or tensor through the changed path rather than inferring the whole architecture from filenames. Read the applicable project instructions (`AGENTS.md`, `CURRENT.md`, `PROJECT_GUIDE.md`, `EXPERIMENT_PROTOCOL.md`) and existing tests. Do not treat an untracked file or dirty tree as disposable.

Identify who writes each shared surface. Use the current checkout for compatible scoped edits; an isolated worktree or environment is useful for competing candidates or incompatible dependencies when the host supports it. Isolation is a concrete execution choice, not a reason to duplicate datasets, model weights, or the entire project into a task folder. Keep outputs distinct and serialize edits that cannot be isolated (especially on shared-volume remote hosts). Inspect branch/worktree state before reuse or cleanup.

## Select a Starting Point

First assess whether the supplied code can support the target mechanism and workload. When alternatives matter, compare enough actual candidates to decide; do not require a fixed count or select by stars, newest release, or brevity alone. Prefer an official or well-maintained implementation when its behavior and dependencies fit, while checking the code and configuration behind that label.

| Decision | Inspectable evidence |
| --- | --- |
| **Scientific fit** | Required model components, loss, supervision, preprocessing, tokenizer/feature definitions, training stages, and evaluation semantics; identify omissions that would change the method. |
| **Working baseline** | Relevant recipe, checkpoint and data availability, executable train/eval path, reported configuration, and available reproduction evidence. An import or demo is not a reproduced baseline. |
| **Extension cost** | Concrete modules/interfaces to change, registry or plugin support, configuration propagation, and coupling to training, inference, checkpointing, or distributed layout. |
| **Environment and hardware fit** | Supported language/framework/runtime versions, accelerator (NVIDIA GPU, Ascend NPU, CPU) and precision requirements, custom kernels, memory needs, and whether the available host can execute the relevant path. |
| **Reuse and maintenance** | License/access constraints, pinned revision or release, meaningful tests, known issues affecting this task, and the cost of carrying a fork or patch. |

Choose the route from these observations: extend the current project, adopt a better-fitting codebase, migrate a bounded component, or implement missing code. A rewrite is justified by a concrete incompatibility, unavailable suitable implementation, or the research question itself; name which mature components remain reusable and how method fidelity will be checked. Do not silently discard essential components to fit a preferred framework or resource limit. Preserve an explicitly requested small research system when it answers the user's actual question.

Keep the decision and decisive source anchors in the existing task context or requested artifact. Do not generate a ranking table or selection report unless it helps the requested decision. Missing external method/data provenance can be resolved with `research-survey`; code compatibility remains this skill's responsibility.

## Preserve the Environment and Execution Identity

Use the project's existing lockfile, environment specification, `uv` isolated run (`uv run --with ...`), conda/venv environment, container recipe, or validated host setup when available. Inspect installed versions and the failing import/build/runtime path before changing dependencies. Pin the chosen code revision and material dependencies for reproducible runs; retain the actual interpreter, framework/runtime, accelerator, data/split, and configuration identity relevant to the result. Record unavailable information as unavailable.

For remote compute, read the matching host policy card under `~/.codex/ops/hosts/` and `~/.codex/resources/compute-route.md`, and prefer `~/.codex/skills/ssh-skill` where it fits. For formal verification or proof-assistant projects (e.g., Lean 4), execute real verifiers on the authorized formalization host rather than simulating verification locally when the toolchain is absent on the control host.

For conflicting packages, incompatible kernels, or divergent candidates, choose a project-scoped environment or container if available. Compare the proposed dependency change with the code's supported versions and test its affected path. Avoid broad upgrades, global package replacement, or editing unrelated projects to make one experiment import. Changing a framework, runtime, compiler, or kernel can change numerical behavior and invalidate prior performance evidence; recheck affected comparisons.

Inspect configuration precedence and the resolved runtime values, including overrides and environment variables. Preserve established data/checkpoint paths. Reuse immutable shared inputs where supported; separate run outputs and writable caches when they would collide. Retain meaningful dependency and configuration changes with the code, without exposing credentials or private machine details in public artifacts.

## Map the Mechanism to Code

For a substantial method change, connect the supplied mechanism or equations to the actual implementation. Record this compactly in code comments, an existing specification, or task context; do not create another architecture document by default.

| Mapping | Resolve for the changed path |
| --- | --- |
| **Objects and state** | Modules, parameters/buffers, initialization, checkpoints, and train/eval state. |
| **Computation** | Inputs/outputs, tensor axes and shapes, masks, normalization, broadcasting, and numerical precision. |
| **Learning signal** | Loss terms and reductions, labels/supervision, weighting, gradient paths, detach/freeze boundaries, optimizer membership, and update timing. |
| **Integration** | Preprocessing, model forward, training loop, evaluation/inference, serialization, and any distributed sharding or communication contract the change affects. |
| **Distinguishing behavior** | What observation shows the mechanism is actually active, and what reference, invariant, or controlled intervention checks it. |

Prefer established extension points, component substitution, and explicit configuration deltas over copying an entire model/trainer. Carry untouched configuration fields through a replacement; a hand-copied constructor can silently reset method details. Detect overlapping overrides or duplicate registrations, and make activation observable through resolved configuration or existing logs. Use deeper structural changes when the mechanism requires them, preserving the relevant surrounding contracts.

Check the path the real entry point uses, not an isolated class that training never instantiates. A feature flag must reach the computation; an added parameter must receive its intended gradient and optimizer update. Verify meaningful changes with a reference computation, limiting case, numerical comparison, or a targeted training step as appropriate. Do not add tests that only repeat the implementation or run an unrelated full suite to validate a local change.

Treat architecture or training optimizations as hypotheses about a measured constraint. Kernel fusion, precision, batching, checkpointing, or parallelization may affect numerics, RNG, normalization, or effective updates; verify those effects where material. Changes to the scientific mechanism or comparison conditions return to `experiment-plan` or `problem-framing` rather than being hidden as implementation details.
