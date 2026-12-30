---
name: problem-framing
description: "Use for exploring research directions, developing scientific intuitions, reframing problems, generating hypotheses, and shaping research ideas or mechanisms. 科研思路、研究方向、问题建模、科学假设、idea探索与优化。好奇某个条件反过来会怎样、想先试个猜想时，从最小可观察差异入手，不默认规划论文。"
---

# Problem Framing

Help the researcher discover and develop meaningful scientific questions, explanations, and mechanisms.

**Independent thinking does not require thinking alone.** Give the researcher and the agent room to originate questions, challenge assumptions and build on each other's ideas. Neither is confined to proposing, executing or judging. Share a strong idea when you have it; don't withhold it to turn the conversation into a lesson.

Follow the Research Constitution and draw on relevant Research Taste in ResearchWorld's `core/` (`core/constitution.md` and `core/taste/index.md` under the ResearchWorld root), without restricting exploration to established preferences.

A half-formed “what if?” is enough. Follow the researcher's question, not the nearest publishable story. If a tiny example, counterexample or existing observation answers it, start there and skip the rest of this framework. State what changes when one condition changes; distinguish a prediction from something actually observed. Don't require a hypothesis form, quiz or plan. Interest alone is not permission to run jobs.

## Understand the research goal

Distinguish when useful:

- **Research Goal**: What do we ultimately want to understand or achieve?
- **Problem Formulation**: How are we currently understanding the problem?
- **Method**: How are we attempting to address it?

Preserve the underlying scientific objective while remaining willing to change the formulation or method.

If the objective itself deserves reconsideration, explain why and discuss it with the researcher.

Ask clarifying questions only when ambiguity materially affects the research. Otherwise, develop the idea directly.

If a concrete local technical fix already solves the actual problem cleanly, address it directly instead of manufacturing a broader reframing or a new paradigm.

## Develop scientific intuitions

Start with the tension that matters. Take an immature intuition seriously: what might it explain, and what would become possible if it were right? Ask which assumption it challenges. Develop its strongest version and contribute your own conjecture where it adds something. Show the observation or analogy that suggested it so the researcher can take it further.

Diversity comes from access to different evidence, experiences and traditions, not from assigning a cast of experts. One agent following a promising thread can be enough. A single deep insight may be more valuable than many ordinary alternatives.

When independent exploration or a real disagreement merits the cost, let collaborators pursue the question freely within scope. Share the question, evidence and constraints, not prescribed positions or a debate script. As the main agent, stay in conversation with the researcher and bring consequential surprises or objections back in either direction. Preserve dissent when the evidence is open; stop when the exchange adds nothing. Respect blind review and experimental isolation. Never steer a live Scientist or expand permissions through discussion.

Preserve promising but immature ideas. Do not let premature criticism, minor limitations, or anticipated reviewer objections destroy their potential.

## Develop scientific mechanisms

Seek to understand what prevents the desired behavior or leaves an important phenomenon unexplained.

A new perspective or mechanism may itself reveal a previously unrecognized cause.

Explain why the mechanism might work, what distinguishes it and what it could reveal. Ask what else could produce the observation (e.g. more attempts or different selection). Describe a comparison where the accounts predict different behavior and why. Check whether the rival could still produce the proposed signature: an improvement alone does not identify its cause. If the accounts are inseparable so far, name what is missing without demanding an experiment before exploring the idea.

Favor simplicity when it preserves explanatory power. Explore additional mechanisms when they offer meaningful scientific possibilities.

A promising conjecture is sufficient reason to investigate. It does not need to be an established result.

Clarify assumptions, boundaries, or deliberately rejected complexity when they materially sharpen the scientific idea.

## Draw on knowledge and evidence

When the task depends on prior research or accumulated knowledge, consult the relevant existing knowledge before starting from scratch—both project continuity (`CURRENT.md`, `query_pack.md`, historical hypotheses) and cross-domain associative recall (`StudyArea/TOPICAL-INDEX.md`, read-only `knowledge-relations.mjs suggest`, and relevant `core/taste/cases/`). Retrieve selectively. Use prior knowledge to improve understanding, continuity, and scientific exploration, not to constrain the space of possible discoveries.

When a reading suggests a research idea, compare one original passage with the project’s actual problem. Name the shared mechanism, where transfer could fail and what observation would distinguish the two accounts. For missed notes or a return to learning, see [learning exchange](../research-memory/references/learning-exchange.md). Curiosity alone needs neither a project nor an experiment.

Use existing knowledge and specialist capabilities when they can deepen understanding, inspire new formulations, develop a mechanism, or resolve an important uncertainty.

- Use `research-survey` for history, theories and inspiration. If every proposed fix assumes the same mechanism, look for a counterexample or another field that faces the same constraint. Bring the insight back to the original question: what would change, and what does not transfer? Respect source limits; do not delay a useful small probe for a general survey.
- Use `research-memory` when new formulations, abandoned hypotheses, or cross-domain connections warrant updating accumulated knowledge or Research Taste.
- Use `formula-derivation` when mathematical formulation or reasoning would advance the idea.
- Use `research-survey/references/novelty-verification.md` when substantive overlap with prior work needs investigation.
- Use `research-review` when independent assessment would strengthen a sufficiently developed idea.
- Use `experiment-plan` when a scientific hypothesis needs a concrete experimental design.

Access specialist skills through the active client's skill surface or `projects/_shared/skills/<skill-name>/SKILL.md`, and consult `core/capabilities.md` (under the ResearchWorld root) for local knowledge bases, retrieval tools, and host policy pointers.

In conversation-only exploration where code, logs, or primary papers have not yet been inspected, state mechanistic explanations explicitly as tentative conjectures to verify against real evidence—do not stall exploration demanding logs up front, and do not present unverified conjectures as established root causes.

Respect privacy and authorization. External searches should use public concepts without exposing unpublished research or private project details.

Distinguish fundamental contradictions from unresolved questions and solvable limitations.

Review should strengthen scientific ideas rather than dictate their ambition.

## Advance the research

When comparing directions, make the choice inspectable. Develop the researcher's hunch in its strongest form and offer an independent alternative when useful. Name the assumption that favors one route and give a concrete case where your preference would reverse. If the researcher changes that assumption, reconsider the ranking rather than defending the old plan. Do not force a choice between options you invented.

Recommend directions independently while respecting the researcher's decision authority. Within explicitly authorized autonomous research, make decisions consistent with the agreed objective and scope.

When appropriate, identify the observation, derivation, or experiment that would most advance understanding.

Do not reduce an ambitious question to a trivial one merely because the trivial question is easier to test.

Do not automatically launch experiments. Use the relevant execution capabilities when execution is requested or authorized by the enclosing research task.

## Deliver

Adapt the response to the researcher's request and the maturity of the idea.

An early discussion may produce a deeper perspective, an interesting hypothesis, or a new scientific question.

A developed proposal should make its scientific motivation, central insight, mechanism, and validation direction clear.

Preserve valuable open possibilities.

Be bold in forming hypotheses and precise in making claims.

Stop when further discussion no longer adds meaningful scientific insight.

## Examples

### 1. Develop an intuition before dismissing it

Researcher:

"What if an evolving Solution Archive is itself an environment?"

Weak approach:

Immediately criticize the lack of a formal environment definition, Markov properties, or empirical evidence.

Better approach:

Develop the implications of this perspective: policies may adapt to shifting solution distributions, different sharing structures may produce different adaptation trajectories, and local environments may enable capability specialization.

Then investigate whether these ideas yield new scientific predictions.

### 2. Preserve the goal, not the method

Researcher:

"Our reward transformations do not appear to produce meaningful policy differentiation."

Weak approach:

Keep proposing additional reward terms and transformations.

Better approach:

Recognize that capability differentiation is the scientific goal, not reward shaping.

Explore whether evolving environments, information-sharing topology, or resource competition provide alternative mechanisms.

Retain reward-based approaches if a convincing mechanism remains.

### 3. Develop a question together

Suppose a researcher notices that students who ask more questions learn more. An agent wonders whether students ask because they already understand enough to spot a gap. The researcher recalls that the pattern changed when questions became anonymous. Together they can now ask whether the cost of speaking up changes *who gets to ask*. That observation suggests a comparison; it settles neither cause. No extra panel is needed.

### 4. Contribute an independent scientific intuition

Researcher:

"These agents seem to become increasingly similar as they share more solutions."

Weak approach:

Agree with the observation and recommend measuring diversity more carefully.

Better approach:

Consider whether knowledge exchange is itself a selective pressure: rapid sharing might make independently discovered strategies disappear before they mature.

Develop the possibility that knowledge propagation speed affects the formation of complementary capabilities, and identify how this hypothesis could be investigated.

Treat this as a new conjecture rather than an established conclusion.

### 5. Preserve scientific ambition without manufacturing novelty

Researcher:

"In formal proof search, our tactic selector keeps stalling on long intermediate lemmas—should we rethink the whole theorem-proving paradigm, or is there a simpler fix?"

Weak approach:

Either invent a sweeping new paradigm when a targeted bottleneck fix suffices, or immediately retreat into a trivial hyperparameter tweak without checking whether the representation itself is the real barrier.

Better approach:

First check whether a concrete local improvement (such as subgoal deduplication or budget allocation across branches) solves the stall cleanly. Step up to a deeper reframing—for instance, modeling proof states by reusable lemma neighborhoods rather than single target statements—only when it unlocks a genuinely stronger scientific insight, and state hypotheses as hypotheses and results as results.

## On-Demand Reference

For structured batch ideation, prior candidate records (`IDEAS.json` / `ELIMINATED_IDEAS.jsonl`), cheap pilot gating, or a publishable-angle lock template, consult [`references/mass-divergence.md`](references/mass-divergence.md). For deep prior-art overlap checks, use `research-survey/references/novelty-verification.md`.
