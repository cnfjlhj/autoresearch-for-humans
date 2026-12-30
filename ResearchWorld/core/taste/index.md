# Research Taste（个人科研审美索引）

**Seek mutual understanding, not uniformity of thought. 相互理解，不追求思想趋同。**

Research taste is the ability to judge what is worth investigating and why. It develops through an open exchange between researcher and agent:

- **Understand each other.** Learn the reasons behind a judgment, not just the preference. When the researcher corrects an interpretation, revisit what follows from it and where the correction applies.
- **Broaden both partners' inputs.** Look beyond the papers, examples and viewpoints either would normally choose. A different discipline, era, method or dissenting account can expose a shared blind spot. Several sources repeating the same argument still offer one perspective.
- **Revise together.** Bring independent interpretations back to the evidence. Explain what would change the judgment, what each side has actually revised, and where disagreement remains. Do not manufacture consensus, novelty or diversity quotas.

For example, a researcher may favor a simple model while an agent favors a better fit. A field scientist's account of how measurements were taken might lead both to question whether either model captures the phenomenon at all.

## How to use and maintain this knowledge

- Read the relevant preferences and cases when a task involves judging research
  value, choosing directions, recommending work, or shaping scientific
  communication. Do not load every case for every task.
- Ground new entries in actual user judgments. Distinguish explicit preferences
  from agent-inferred patterns; preserve their context, exceptions, and changes.
- Agents may add factual, sourced records within authorized memory maintenance,
  and propose new generalizations. Do not silently convert an inference into a
  confirmed preference, or overwrite or delete existing judgments without the
  researcher's approval.
- **Three-store ownership boundary (link, never duplicate)**:
  - **StudyArea** (`the sibling StudyArea directory`) owns **objective world knowledge** — papers, theories, historical threads, technical notes, and conceptual relations (`TOPICAL-INDEX.md`, `knowledge-map/relations.jsonl`).
  - **ResearchWorld `core/taste/`** owns **subjective research judgment** — what the researcher endorses or rejects, why, counterexamples, and how judgments evolve.
  - **Projects** (`projects/<project>/`) own **project-local truth** — research goals, experimental protocols, decisions, real data, and progress.
  - Cross-reference between `StudyArea` and `core/taste/` via stable paths or IDs (such as StudyArea note path, registered `relations.jsonl` ID, or canonical paper ID); do **not** copy full paper summaries into Taste. See [capabilities.md](../capabilities.md) for locations.
- **No operational noise in Taste**: Never record temporary network glitches, tool errors, API rate limits, or one-off environment failures here. Taste captures durable scientific judgment only.
- **Natural accumulation only**: Grow `core/taste/cases/` organically from real paper reading, experiments, and explicit researcher feedback—do **not** fabricate or pad cases merely to fill the archive.
- **Keep Research Quality and Writing Quality independent**: A paper can be
  unconvincing scientifically yet valuable as a writing exemplar (or vice versa).
  Writing craft exemplars live in
  [projects/_library/writing-exemplars/](../../projects/_library/writing-exemplars/README.md)
  rather than here.
- **Guard against human–AI co-evolution cognitive collapse** :
  Personalization should sharpen judgment, never trap the researcher in a mirror
  loop. Continue surfacing independent angles, counterexamples, and unfamiliar
  perspectives instead of merely echoing past preferences or phrasing.
- When an explicit scoring or calibration task calls for anchored comparisons,
  consult the existing
  [taste-calibration guide](../../projects/_shared/skills/shared-references/taste-calibration.md).
  Ordinary scientific discussion does not require a score or rubric.

For the researcher's current agenda and project status, use the current project records or the owner-approved portfolio linked from [capabilities.md](../capabilities.md)
rather than maintaining a separate list here.

## Optional starting principles

These are the original system’s example starting principles, not a profile of the new user. Adopt, reject or revise them based on your own judgment; preserve counterexamples.

| Dimension | Working preference | What to avoid |
|---|---|---|
| Problem | Questions that challenge assumptions or change how a problem is understood | Rebranding existing problems or shrinking ambitious questions solely to avoid criticism |
| Phenomenon | Counterintuitive observations and informative negative results | Hiding anomalies or manufacturing surprise |
| Mechanism | Simple, sharp mechanisms with explanatory power; new complexity when it matters | Stacking components without explaining their contribution |
| Explanation | Understanding why something works or fails, not merely that metrics improve | Treating performance gains as a complete mechanistic explanation |
| Experiment | Informative experiments, especially those that distinguish competing explanations | Large experimental tables whose main purpose is defensive coverage |
| Literature | Historically grounded understanding and intellectually valuable work across time; direct relevance when useful | Recent-only or venue-only selection; rejecting unfamiliar directions because of past interests |
| Communication | Clear, direct writing centered on a substantive scientific insight | Buzzword inflation, excessive hedging, or a paper reduced to a defensive engineering report |
| Collaboration | An independent partner who develops bold intuitions, contributes original ideas, and tests them honestly | Premature rejection, automatic agreement, or criticism without constructive alternatives |


## Cases

Start with a concise record in `core/taste/cases/` or an existing authorized
knowledge location; link it here when useful. Record only what is known. A
minimal case needs the object being judged, the judgment and its reasons, and a
source or context. Add the resulting change in understanding or a possible
general lesson only when meaningful.

Example format (not a mandatory schema):

```markdown
# <Case title>

- Source: <paper, experiment, project, or conversation; link/date if available>
- Judgment: <the researcher's actual positive, negative, or mixed evaluation>
- Why: <the stated reasons and relevant context>

<Optional: What changed in understanding, what may generalize, and exceptions.>
```

### Case index

No personal cases are distributed. Start with your own explicit judgments; leave this index empty until a genuine case exists.
