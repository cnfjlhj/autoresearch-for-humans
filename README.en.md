# AutoResearch for Humans

[简体中文](README.md) · **English**

Reading OpenAI’s [essay on preserving human understanding in the age of superintelligence](https://openai.com/index/preserving-human-understanding/) left me with a question.

**As we help AI agents get better at doing things for us, can they also help us get better at thinking and understanding?**

![Why AutoResearch for Humans: from environment engineering to human understanding](assets/why-autoresearch.en.png)

When I first started tinkering with skills for automated research, nearly all my attention went to the first half of that question. I wanted to know how much research an AI agent could do on its own.

Earlier this year, we often had to spell out in prompts and skills what years of practice had taught us. That helped models handle complex tasks more reliably. If you’ve used [Superpowers](https://github.com/obra/superpowers), you’ve seen how much software engineering experience can go into a collection of skills.

As the models improved, something surprised me. Sometimes I would take away a skill that had served me well, one I had spent a great deal of time refining, and the agent would find a simpler, more elegant solution that had never occurred to me.

I began to wonder about the “best practices” I had accumulated.

**How many of them reflected something fundamental about the problem? How many were workarounds for the limitations of a particular generation of models?**

And how much of what we know about a model’s capabilities is limited by the reach of our own imagination?

To design a task or an evaluation for a particular capability, we first have to imagine that the model might possess it. Beyond that horizon there may be a great many *unknown unknowns*.

At this rate, many of the skills we labor over today may soon be redundant.

I wonder whether the skills themselves might help bring that about. As more people use, test, and improve them, some of the human experience they embody may find its way, through various forms of feedback, into future models.

In any case, I expect models will eventually be able to do many things on their own that we need skills for today.

What, then, is worth investing in for the long term?

I believe AI will go far beyond what any of us can imagine today.

**Can our own ability to make sense of the world keep pace with the intelligence we are creating?**

That strikes me as the more urgent question.

## Human in the Loop

When an agent comes back with a rather ordinary research direction, we join the discussion and bring our own scientific intuitions to it. When an experiment confounds our expectations, we examine the results together and reconsider our assumptions.

Looking back, I realized that for all the importance I had placed on human participation, I had designed those exchanges with one goal in mind. How could I help the agent do better research?

**People can often help AI do better. Does working with AI help us get better, too?**

In [*An Exhortation to Learning*](https://zh.wikisource.org/zh-hans/荀子/勸學篇), the Chinese philosopher Xunzi wrote,

> Those who travel by horse and carriage can cover a thousand li without being swift of foot. Those who take a boat can cross great rivers without being able to swim. Exemplary people are much like anyone else by nature. They are skilled at making use of what lies beyond themselves.

I used to dwell on the last part, *善假于物*, the art of making good use of what lies beyond us. Reading the passage again, I found myself lingering over four earlier characters, *非能水也* — “without being able to swim.”

Making good use of tools is itself a considerable skill. Yet there is something unusual about the tool we have at our disposal today.

**A boat can carry us across a river. It can hardly teach us to swim.**

AI can extend human intelligence and also play a part in its development.

If the pace at which we create knowledge with AI far outstrips our capacity to understand it, might we gradually lose our ability to shape the course of our own civilization?

For a long time, we’ve been doing what I think of as *environment engineering*. We build knowledge bases for agents, design memory systems, develop tools, improve their working environments, and even change our own habits to work better with them. We keep clearing obstacles out of their way so they can realize their potential.

**We’ve taken such pains to create the conditions for AI to grow. Could we be just as deliberate about asking AI to create the conditions for us to grow?** Perhaps it’s time for some of that care to flow the other way.

## Human Understanding as a Goal

Why do we do research in the first place?

For me, much of the time, it’s to satisfy my curiosity.

Aristotle opens his [*Metaphysics*](https://classics.mit.edu/Aristotle/metaphysics.1.i.html) with a simple observation.

> All men by nature desire to know.

He goes on to trace the beginnings of philosophy to wonder. We puzzle over things close at hand, then turn our attention to the movements of the moon, the sun, and the stars, and eventually to the origins of the universe itself.

Suppose I give an AI agent a scientific question that fascinates me. By the time I wake up the next morning, it has surveyed the literature, devised a method, tested its hypothesis, and even written the paper.

It may be an outstanding piece of research. **But if I understand the problem no better than I did when I went to bed, how much has it meant to me, given what made me ask the question in the first place?**

We might spend months testing an idea we’re particularly fond of, only to disprove it ourselves. Along the way, we come to understand what makes the problem hard, revise our intuitions, and perhaps even discover phenomena we had no idea existed.

For my part, I might value the second experience more.

![Two hypothetical research experiences: scientific outcomes and human understanding](assets/what-counts-as-progress.en.png)

Writing about the labor process in [*Capital*, Volume I](https://www.marxists.org/archive/marx/works/1867-c1/ch07.htm), Karl Marx observed,

> By thus acting on the external world and changing it, he at the same time changes his own nature.

I think the same holds for the practice of research.

**As we automate research, how can we make sure that doing it still helps us grow?**

That is why I want to make human understanding an explicit goal of automated research.

When I revisited the design of ResearchWorld, I wrote this into its [Research Purpose](ResearchWorld/core/purpose.md).

> **We build ResearchWorld to deepen human understanding, nurture curiosity, and expand our ability to explore the unknown on our own terms.**

## Learning and Research

I keep my research projects in [`ResearchWorld/`](ResearchWorld/) and most of my day-to-day reading, study, and exploration in [`StudyArea/`](StudyArea/).

The latter gives me more freedom to wander. AI, mathematics, biology, psychology, philosophy — I’ve dipped into all of them, wherever curiosity has taken me.

When I come across an idea, I like to understand it by tracing how it came about and how it changed over time.

One thing about the history of science has often puzzled me. Why did so many ideas that seem almost self-evident today take such long and winding paths to discover, sometimes over several generations?

How we come to know the world depends profoundly on the society and the time we live in. Many of the concepts, habits of thought, and even scientific intuitions we take for granted are themselves the product of generations of collective human activity.

A couple of days ago I was leafing through Jeff Dean’s annual reviews of AI research at Google.

In 2017, the year the Transformer appeared, what came first under *Core Research* in the [Google Brain team’s annual review](https://research.google/blog/the-google-brain-team-looking-back-on-2017-part-1-of-2/)?

AutoML.

In the first half of that review, *Attention Is All You Need*, a paper that would reshape the technology industry, appears as a hyperlink labeled [attention-based mechanisms](https://research.google/pubs/attention-is-all-you-need/), in a paragraph alongside capsule networks, mixtures of experts, hypernetworks, and several other lines of work. Search that page for “Transformer” and you won’t find the word.

One phrase in Dean’s introduction to *Core Research* caught my eye.

> … pursuing research that advances our understanding and improves our ability to solve new problems in the field of machine learning.

Only then did I notice how closely the words I’d chosen for my own agent’s Research Purpose echoed his, nine years later.

Looking back at the now familiar history of AI from the end of 2026, I’m struck by **how much less clear history is as it unfolds than it seems in retrospect.**

That’s why, when I study a scientific idea, I try to place myself in the moment just before it came into being.

With only the knowledge, tools, and observations available then, what would I have made of the same phenomena? What led researchers to question ideas that had seemed equally obvious to them? With so many possibilities still open, what made them choose one path over the others?

How did anyone first sense the presence of a scientific problem before they even had the concepts to put it into words?

We find ourselves in much the same position when we do research of our own.

**Only this time, we’re standing in a chapter of the history of science that has yet to be written.**

There’s a certain irony in this. When I study the ideas of those who came before me, I go to great lengths to reconstruct their search while the answer was still unknown.

And when I’m fortunate enough to find myself in that very position, I go to great lengths to automate it.

For me, the line between learning and research has always been blurry. A puzzle in my research often sends me back to study a subject afresh. Something I learned out of sheer curiosity may, years later, give me an unexpected lead.

In a sense, **learning lets us trace how people have come to understand the world. Research lets us take part in that continuing effort and in changing the world itself.**

That’s why I decided to share these two workspaces together.

![Learning and research workspaces and their knowledge network](assets/learning-research-workspace.en.png)

## What's Inside

So, what’s in the repository?

These are the two collections of agent skills I’ve written, gathered, and refined for my own research and learning, along with their reference materials, scripts, and tools.

When I first set out to share them, I tried to put together a leaner, more general-purpose collection.

Once I’d finished, I came to a slightly embarrassing realization.

**I probably wouldn’t use that version myself.**

If I’m going to share how I work, the most honest thing I can do is give you what I actually use.

I’ve kept both workspaces as close to their everyday form as I could, with adjustments for privacy, local infrastructure, and third-party licenses. Some parts have been honed through long use. Others are experiments, and a few may well be past their prime.

I hope you’ll take them as a starting point and make a version of your own.

### Research · [`ResearchWorld/`](ResearchWorld/)

If you’re curious about how my agent and I do research together, I suggest starting with the [Research Constitution](ResearchWorld/core/constitution.md).

After many rounds of adding and cutting, I kept just four principles.

- **Preserve Scientific Ambition**
- **Be Loyal to the Goal, Not the Method**
- **Respect Evidence and Intellectual Honesty**
- **Prefer Necessary Simplicity**

Beyond that, I want researchers and agents to have as much freedom as possible to decide how to pursue a question.

This workspace contains [26 shared skills](ResearchWorld/core/skill-architecture.md).

#### Cognitive Layer

The four skills I care most about are here. Each deals with a different aspect of scientific inquiry.

| Skill | Subject of inquiry | What it helps you do |
|---|---|---|
| [research-survey](ResearchWorld/projects/_shared/skills/research-survey/SKILL.md) | Human knowledge to date | Survey the literature, trace the origins of ideas, and understand where researchers disagree. |
| [problem-framing](ResearchWorld/projects/_shared/skills/problem-framing/SKILL.md) | Ideas still taking shape | Develop an intuition, reframe a problem, and propose mechanisms and lines of inquiry. |
| [experiment-diagnosis](ResearchWorld/projects/_shared/skills/experiment-diagnosis/SKILL.md) | Evidence from the world | Identify unexpected results, diagnose anomalies, and compare explanations. |
| [research-memory](ResearchWorld/projects/_shared/skills/research-memory/SKILL.md) | Our changing understanding | Connect findings, recover earlier decisions, and revise them in light of new evidence. |

#### Execution Layer

There are seven other skills for everyday work and fifteen specialists to call on as needed.

| Skill | What it helps you do |
|---|---|
| [experiment-plan](ResearchWorld/projects/_shared/skills/experiment-plan/SKILL.md) | Design experiments, tests of hypotheses, and controls. |
| [research-engineer](ResearchWorld/projects/_shared/skills/research-engineer/SKILL.md) | Implement algorithms and build research software. |
| [run-experiment](ResearchWorld/projects/_shared/skills/run-experiment/SKILL.md) | Deploy, launch, recover, and resume experiments. |
| [monitor-experiment](ResearchWorld/projects/_shared/skills/monitor-experiment/SKILL.md) | Track progress, detect stalls, and collect results. |
| [research-review](ResearchWorld/projects/_shared/skills/research-review/SKILL.md) | Independently assess ideas, scientific arguments, and manuscripts. |
| [paper-write](ResearchWorld/projects/_shared/skills/paper-write/SKILL.md) | Develop, draft, revise, and polish a paper. |
| [paper-compile](ResearchWorld/projects/_shared/skills/paper-compile/SKILL.md) | Compile LaTeX, fix errors, and check the PDF. |

**Specialized Skills**

| Area | Skills |
|---|---|
| Research planning and autonomous exploration | [research-pipeline](ResearchWorld/projects/_shared/skills/research-pipeline/SKILL.md) |
| Statistical analysis | [statistical-analysis](ResearchWorld/projects/_shared/skills/statistical-analysis/SKILL.md) |
| Formula derivation | [formula-derivation](ResearchWorld/projects/_shared/skills/formula-derivation/SKILL.md) |
| Mathematical proofs and verification | [proof-orchestrator](ResearchWorld/projects/_shared/skills/proof-orchestrator/SKILL.md) · [proof-writer](ResearchWorld/projects/_shared/skills/proof-writer/SKILL.md) · [proof-checker](ResearchWorld/projects/_shared/skills/proof-checker/SKILL.md) |
| Research integrity and evidence audits | [integrity-audit](ResearchWorld/projects/_shared/skills/integrity-audit/SKILL.md) |
| Scientific figures and visualization | [scientific-visualization](ResearchWorld/projects/_shared/skills/scientific-visualization/SKILL.md) |
| Conference talks and posters | [academic-presentation](ResearchWorld/projects/_shared/skills/academic-presentation/SKILL.md) · [paper-poster-html](ResearchWorld/projects/_shared/skills/paper-poster-html/SKILL.md) |
| Web rendering for research reports | [render-html](ResearchWorld/projects/_shared/skills/render-html/SKILL.md) |
| Review responses and paper revisions | [rebuttal](ResearchWorld/projects/_shared/skills/rebuttal/SKILL.md) |
| Grant proposals | [grant-proposal](ResearchWorld/projects/_shared/skills/grant-proposal/SKILL.md) |
| Two-way Overleaf sync | [overleaf-sync](ResearchWorld/projects/_shared/skills/overleaf-sync/SKILL.md) |
| Skill evaluation and improvement | [meta-optimize](ResearchWorld/projects/_shared/skills/meta-optimize/SKILL.md) |

For all the emphasis here on human understanding, I’m quite happy to leave a great deal of the work to an agent. Automation is one of our goals. It frees up time and attention to pursue the scientific questions we care about and explore different ways of approaching them.

### Learning · [`StudyArea/`](StudyArea/)

There’s a little more room to wander in StudyArea.

I don’t want everything I learn to have to serve a research agenda.

**Often, learning is an end in itself.**

This workspace contains [nine learning skills](StudyArea/.codex/skills/README.md) and an optional tool for reading papers closely.

| Skill | What it helps you do |
|---|---|
| [idea-history](StudyArea/.codex/skills/idea-history/SKILL.md) | Trace the origins, development, and turning points of an idea. |
| [guided-learning](StudyArea/.codex/skills/guided-learning/SKILL.md) | Work through a question with guidance tailored to your needs and prior knowledge. |
| [transfer-check](StudyArea/.codex/skills/transfer-check/SKILL.md) | Test the limits of your understanding with new contexts and counterexamples. |
| [knowledge-absorber](StudyArea/.codex/skills/knowledge-absorber/SKILL.md) | Read papers, books, and technical material closely. |
| [learning-material-orchestrator](StudyArea/.codex/skills/learning-material-orchestrator/SKILL.md) | Organize, compare, and synthesize multiple sources. |
| [subtitle-refine](StudyArea/.codex/skills/subtitle-refine/SKILL.md) | Correct transcripts and subtitles for courses and lectures. |
| [media-note-pdf](StudyArea/.codex/skills/media-note-pdf/SKILL.md) | Turn video lectures into notes linked to the original footage. |
| [tensor-formula-viz](StudyArea/.codex/skills/tensor-formula-viz/SKILL.md) | Visualize matrix and tensor operations. |
| [pandoc](StudyArea/.codex/skills/pandoc/SKILL.md) | Convert and export learning materials. |
| [paper2html](StudyArea/tools/skill-snapshots/paper2html/SKILL.md) (optional) | Create an interactive reading page for a paper. |

### Knowledge Network

StudyArea also includes [tools for building, searching, and maintaining connections between ideas](StudyArea/knowledge-map/README.md).

One of my favorite moments in learning is coming across an idea in a field that’s entirely new to me and recognizing a close cousin of something I once encountered somewhere else.

Sometimes two fields are asking remarkably similar questions in entirely different languages.

Over time, I hope to build a network of my own that preserves these connections across disciplines and eras, so I can rediscover them as I learn and do research.

In ResearchWorld, [research-memory](ResearchWorld/projects/_shared/skills/research-memory/SKILL.md) can consult that same network for ideas, mechanisms, and methods that might bear on the question at hand.

One of the great pleasures of research for me is seeing something I once learned out of sheer curiosity find its way, quite unexpectedly, into a new discovery.

## Getting Started

If your agent supports Agent Skills, clone this repository.

```bash
git clone https://github.com/cnfjlhj/autoresearch-for-humans.git
cd autoresearch-for-humans
```

Open the repository in your agent and try the following prompt.

> Read AGENTS.md, README.md, and CATALOG.md to get a feel for the ideas behind this repository, how it’s organized, and what it can do.
>
> Let’s talk about how these skills might fit into what I’m learning, my research, and the way I already work.
>
> What can I use right away? What needs setting up? What overlaps with tools I already have? Where would it make sense to adapt things to my needs?
>
> I’d like to build a version of my own over time, keeping the habits that work for me. Let’s talk first. Hold off on making changes.

If you already have projects, notes, or a knowledge base, keep them where they are. Work with your agent to connect them to these workspaces in a way that suits you.

For a new project, you can create a directory under `ResearchWorld/projects/` and use its own `AGENTS.md` to describe the research goals, experimental protocols, computing resources, and permissions.

```text
autoresearch-for-humans/
├── AGENTS.md
├── CATALOG.md
├── ResearchWorld/
│   ├── AGENTS.md
│   ├── core/
│   └── projects/
│       ├── _shared/
│       └── your-project/
│           └── AGENTS.md
└── StudyArea/
    ├── AGENTS.md
    ├── .codex/skills/
    ├── knowledge-map/
    └── notes/
```

Create `your-project/` and `notes/` as you need them.

Most of the cognitive skills require no extra dependencies to get started. Set up remote servers, experiment runners, LaTeX, or video tools when you have a use for them.

- [Setup and configuration](docs/SETUP.md)
- [Tools and resources](ResearchWorld/core/capabilities.md)
- [Full skill catalog](CATALOG.md)

## Make It Your Own

In a way, these skills are a record of what I understood about research, learning, and working with AI at a particular moment. As that understanding changes, I expect the skills to change with it.

Working with an agent over time has given me a new appreciation for an old Chinese expression, *教学相长* — teaching and learning help each other grow.

A passage in the [*Record of Learning*, from the *Book of Rites*](https://zh.wikisource.org/zh-hans/禮記/學記), puts it this way.

> Only through learning do we discover where we fall short. Only through teaching do we discover where we get stuck. Knowing where we fall short, we can reflect on ourselves. Knowing where we get stuck, we can work to improve. That is why teaching and learning help each other grow.

It’s easy to tell an agent how I like something done. But when I try to put the reasons for that judgment into a skill, I have to examine it all over again.

Why did I make that call? Under what conditions does it hold? Could some of the practices I’ve insisted on for years be out of date?

Sometimes I set out to teach my agent something and find, halfway through writing it down, that I haven’t quite figured it out myself.

### Evolving Your Skills

Every so often, I recommend sitting down with your agent to take a fresh look at these skills.

Which choices have actually helped? Which have become redundant as models have improved? Have any of the habits that once served us well begun to limit what we explore? What have we learned lately that we’d like to keep?

You can change any of the following.

| What you want to develop | Where to look |
|---|---|
| Long-term research goals | [Research Purpose](ResearchWorld/core/purpose.md) |
| Principles for conducting research | [Research Constitution](ResearchWorld/core/constitution.md) |
| Your scientific taste and the reasoning behind it | [Research Taste](ResearchWorld/core/taste/index.md) |
| Tools, resources, and computing environment | [Capabilities](ResearchWorld/core/capabilities.md) |
| Specific research and learning practices | Individual [SKILL.md](CATALOG.md) |
| Project experience and research memory | [Research Memory](ResearchWorld/projects/_shared/skills/research-memory/SKILL.md) |
| Your knowledge and connections across fields | [Knowledge Network](StudyArea/knowledge-map/README.md) |
| Skill audits and improvements based on actual usage | [Meta Optimize](ResearchWorld/projects/_shared/skills/meta-optimize/SKILL.md) |

Many of the decisions you see in this repository came out of conversations like these, followed by a bit of reflection and another round of changes.

Once you and your agent have worked together for a while, you might try asking it this.

> Take a fresh look at the skills we use in light of our recent work together.
>
> What problem was each design choice meant to solve? Is it still a problem? Which choices have improved our work, which have we rarely used, and which constraints might the model have outgrown?
>
> Look at how we work together, too. Where have I corrected your judgment? Where have you changed my mind? Have we learned anything worth keeping, or found a capability worth developing further?
>
> Only consult records I’ve authorized you to use. Ground your analysis in what actually happened. Distinguish observations from interpretations and suggestions. Let’s discuss what you find before deciding what to change.

Sometimes a few sentences will do. Sometimes a capability needs rethinking from the ground up. Sometimes you’ll throw out a skill you once spent a great deal of time writing.

That all seems quite natural to me.

### Keeping Up with Updates

I’ll keep updating this repository as my own learning and research evolve.

I wouldn’t try to keep your version perfectly in sync with mine. Over time, our experiences, judgments, working environments, and the problems we want to solve may diverge considerably.

If you use Git, you can create your own branch before making your first change.

```bash
git switch -c my-research
```

When there are updates upstream, inspect the parts you’re interested in.

```bash
# Fetch upstream updates
git fetch origin

# See what changed upstream in problem-framing
git diff HEAD...origin/main -- ResearchWorld/projects/_shared/skills/problem-framing/
```

You can always ask your agent to compare the two versions and bring over just the changes that make sense for your work.

I’d love to learn something from your version one day, too.

Keep personal notes, unpublished research, experimental data, server settings, and private conversations on your own machine or in private storage. A Git branch by itself offers no privacy.

See [Develop Your Own Version](PERSONALIZE.md) for more on customization and selective updates.

### Human–AI Co-Evolution

Looking back, I’ve spent a lot of time trying to improve the agent I work with. All the while, it’s been changing my thinking, my study habits, and the way I do research in ways I never anticipated.

As we come to know each other’s strengths and limitations better, we find new ways of working together.

What intrigues me most is that we can enlist AI itself to speed up that process.

**That’s what I hope human–AI co-evolution might look like.**

![Human–AI co-evolution and the evolution of a personal workspace](assets/human-ai-coevolution.en.png)

## Acknowledgements & License

This repository grew out of the workspaces I use for research and learning. I’ve removed or adapted some material to protect privacy, accommodate different computing environments, and respect third-party licenses.

My personal knowledge base, research memories, experimental data, and unpublished projects aren’t included. Those are things you and your agent will build up through your own work.

I’ve learned a great deal from open-source projects, published research, and other researchers’ accounts of how they work.

Thank you to everyone who shares their knowledge, experience, and tools.

Community: [LINUX DO](https://linux.do/).

Original contributions are licensed under the [MIT License](LICENSE). This project builds on the work of the open-source community. Third-party components retain their respective licenses. See [Third-party licenses](LICENSES/README.md) for acknowledgements, sources, and licensing details.

## An Open Invitation

I’d love for us to get together six months from now and compare what we’ve made.

If a physicist running experiments, a friend studying history, and an AI researcher like me all started with the same skills, what would our versions look like by then?

If you’re willing to share, I’d especially like to hear the stories behind the changes.

I keep coming back to Xunzi’s words about what sets an exemplary person apart — *善假于物*, the art of making good use of what lies beyond ourselves.

Throughout our history, we’ve made tools to extend the reach of our abilities. In making and using those tools, we’ve also shaped ourselves.

Today, as the tools we create begin to possess intelligence of their own, **perhaps the question of how to draw on that intelligence to develop our own is what gives Xunzi’s words new meaning in our time.**
