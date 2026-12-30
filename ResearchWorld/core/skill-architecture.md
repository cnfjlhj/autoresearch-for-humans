# ResearchWorld Skill Architecture

**Maintainer document — not a required runtime instruction or research preflight.**

For the current roster use [capabilities](capabilities.md) and [exposure policy](skill-exposure.json).

## Workspace maintenance (on demand only)

Keep only current, shared decisions and essential boundaries in the root `AGENTS.md`. Remove obsolete assumptions rather than moving them. Check actual startup context for accidental duplication.

- New projects normally live under `projects/`. Keep project-specific protocols local. `projects/_shared/skills/` owns shared skills; `.agents/skills/`, `.codex/skills/` and `skills/` are views, not copies to edit independently. Do not promote project skills to global scope.
- A client with project-scoped discovery loads global guidance, then approved workspace and project rules in ancestor order, only within their scope. Reading instructions does not grant trust to extensions, packages, settings or executable skills.
- For a separate Git root, verify the bridge from that target with `tools="<ResearchWorld-root>/projects/_shared/tools"` and `python3 "$tools/researchworld_skill_bridge_doctor.py" --no-projects-root --target "$PWD"`. Preview the chosen client with `bash "$tools/materialize_researchworld_skill_bridge.sh" "$PWD" --client agents --json`. Get explicit approval for the target and client before `--fix`. Never write through aliases, bulk-delete or bulk-overwrite skills. Preserve callers and verify client loading, not just links.

## Research layers

Research Core holds [purpose](purpose.md), [principles](constitution.md),
[research taste](taste/index.md), and the [capability map](capabilities.md).
The Cognitive Layer contains four research capabilities; the Execution Layer
contains reusable specialists and tools. These are logical groupings, not
mandatory call layers.

## Feedback in both directions

Keep the existing work product. Change what the exchange makes possible:

| Existing interaction | What the researcher can now do | Boundary |
|---|---|---|
| Choose a route | Inspect the comparison that would reverse the recommendation; propose a different question. | Do not transfer routine choices back to the user. |
| Review a result | Trace the decisive observation to its source; vary an assumption or inspect a counterexample. | A replay is not a new experiment. Keep independent evaluation isolated. |
| Correct the agent | See which inference changed and whether the correction applies elsewhere. | No inferred preference, permission or learner profile. |
| Receive a progress update | Revisit an informative surprise at the agreed time without supervising each run. | No extra notifications, approval bypass or change to the Scientist's inputs. |

This is a design test, not a runtime checklist. Keep consent, safety and publication approvals intact. A request for status, a file or a direct answer can end there.

## Current shared capability surface

The 26 entries in [skill-exposure.json](skill-exposure.json) are authoritative for the starting research pack: 11 default entries and 15 on-demand specialists. Preserve the four cognitive entries (research-survey, problem-framing, experiment-diagnosis, research-memory), and use execution specialists as needed. Exposure is a client configuration, never a required sequence. Refer to the [shared skills](../projects/_shared/skills/) for the original instructions and [StudyArea](../../StudyArea/README.md) for learning capabilities.

The original project-root bridge doctor is optional. In the combined checkout, use the actual ResearchWorld root rather than assuming a path in the home directory. Read its help and preview before requesting an explicitly authorized fix; the top-level .agents/skills links already point to the canonical originals.
