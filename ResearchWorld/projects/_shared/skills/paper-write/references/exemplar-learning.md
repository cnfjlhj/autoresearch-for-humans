# Writing Exemplar Learning & Problem-Driven Retrieval

<!-- Combines CCFA-Skills exemplar-style-analysis & paper-to-exemplar methodology (MIT License, Copyright (c) 2026 Chaoyue Li) with ResearchWorld local legacy style-imitation and AI Collab Playbook principles. -->

Use this guide when learning narrative structure, argumentation moves, or domain-appropriate exposition from real published papers—either **temporarily** for the current draft or **persistently** via the shared library at `projects/_library/writing-exemplars/`.

## 1. Dual-Axis Evaluation: Research Quality ≠ Writing Quality

Always evaluate a paper on **two independent axes**:

| Axis | What It Judges | Where It Lives |
|---|---|---|
| **Research Quality** | Scientific novelty, depth of insight, validity of evidence | `core/taste/` (Research Taste) & `StudyArea` / project wikis |
| **Writing Quality** | Storyline, motivation arc, problem redefinition, mathematical clarity, reader experience | `projects/_library/writing-exemplars/` |

Admitting a paper into the Writing Exemplar Library **never** implies endorsing its scientific novelty or conclusions. A paper whose idea feels incremental can still be an outstanding exemplar for unified abstraction or exposition.

## 2. Retrieve by Writing Difficulty (Not Keyword Dump)

Query `scripts/exemplar_library.py query` by the **actual writing problem and contribution type** rather than loading the entire library:

| Current Writing Difficulty | Target Exemplar Function / Narrative Type |
|---|---|
| Introduction reads flat or generic | `problem-redefinition`, `motivation` |
| Method feels like a pile of disconnected modules | `unified-abstraction`, `mechanism-to-math`, `method` |
| Experiments read like a metric dump | `phenomenon-driven`, `mechanism-driven`, `evidence` |
| Theory and experiments feel disconnected | `theory-to-evidence`, `reformulation-driven` |
| Paper lacks a cohesive global arc | `story`, `storyline-cohesion` |
| Tone sounds defensive or templated | `direct-argumentation`, `positive-framing` |

## 3. Domain Differences (Preserved from Local Field Experience)

Adapt exemplar selection to the target field without spinning up separate writer skills:

- **ML Theory**: foreground assumptions, approximation quality, convergence/error terms, and what each theorem does *not* prove; state each result in plain prose before symbols.
- **Deep Learning / Methods**: foreground objective mismatch, algorithmic simplification, mechanistic explanation, clean ablations, and crisp contrast against prior work.
- **AI Agent / Self-Evolving Systems**: foreground problem redefinition, capability abstraction, search/adaptation dynamics, and concrete behavioral analyses.
- **Formal Mathematics / Autoformalization**: foreground the paper-facing formal object, judgment/acceptance relation, evaluation unit, trust boundary, and scoped denominator.
- **Systems (OSDI/SOSP/ASPLOS/NSDI)**: foreground system bottleneck, operating point, design trade-offs, resource budgets, throughput/stability, and realistic workloads (see `systems-paper-blueprint.md`).
- **Robotics / VLA / World Models**: foreground interaction cost, simulator vs imagined vs real-robot boundary, rollout source, task visuals, evaluation protocol, and failure modes.

## 4. Section Move Patterns (Quick Reference)

- **Abstract**: `setup → bottleneck/mismatch → core idea/abstraction → mechanism → key evidence → upgraded takeaway`. Make one strong judgment; replace dense hyphenated noun stacks with clean clauses.
- **Introduction**: `field bottleneck → existing workaround & why its premise/objective is mismatched → core redefinition/mechanism → concrete evidence & verifiable contributions`.
- **Related Work**: Contrast by assumptions/objectives/limitations closed—never a flat bibliography dump.
- **Method**: Start with a conceptual bridge (what changes and why) before introducing notation; declare signs/directions of custom objectives explicitly.
- **Theory**: Plain-language significance → formal statement → scope/caveat (what is qualitative vs quantitative vs empirical).
- **Experiments**: Organize around sharp scientific questions (Does it resolve the bottleneck? Does it distinguish competing explanations? Which components matter? Where does it fail?).
- **Limitations**: Define scope directly without apologetic hedging.

## 5. Temporary Learning vs Persistent Registration

- **One-time reference learning**: Read the relevant original passage directly in the current writing session and transfer the observed move; do **not** create a permanent card unless the exemplar is genuinely reusable and desired by the user.
- **Persistent card extraction & registration**:
  1. Extract PDF text (when needed) via `python3 scripts/convert_exemplar.py <pdf> --output-dir <dir> --full-text [--section introduction]`.
  2. Read the actual source text and replace every `[ANALYZE]` placeholder with source-anchored observations (exact section/paragraph/equation locations), distinguishing observed writing moves from adaptation advice, plus explicit `Research Quality` vs `Writing Quality` personal judgment.
  3. Register into the shared library without duplicating PDFs:
     ```bash
     python3 scripts/exemplar_library.py register \
       --id <slug> --card <card.md> --source <source.txt> \
       --source-id <arxiv-or-doi> --source-version <v1/accepted> \
       --location "Section 1" --function problem-redefinition --coverage section
     ```
  4. Query metadata read-only before drafting:
     ```bash
     python3 scripts/exemplar_library.py query --function problem-redefinition
     ```

## 6. Hard Boundaries

- **Do-Not-Copy**: Transfer narrative arcs, rhetorical moves, and pacing only—never copy distinctive sentences, examples, or scientific claims from an exemplar.
- **Review Independence**: Never pass exemplar notes or `--style-ref` caches into independent reviewer/auditor contexts (`../../shared-references/reviewer-independence.md`).
- **Personal Playbook Voice**: Treat `an owner-approved local collaboration guide` as a reference for personal reasoning/collaboration preferences—never copy colloquial blog style directly into formal academic prose.
