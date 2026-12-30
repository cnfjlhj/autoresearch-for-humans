# AutoResearch for Humans

**简体中文** · [English](README.en.md)

受 OpenAI [《在超级智能时代保有人类的理解能力》](https://openai.com/zh-Hans-CN/index/preserving-human-understanding/) 一文启发，我最近正在探索这样一个问题——

**在帮助 AI Agent 更好地为我们办事的同时，我们能否也借助它提升自身的认知与理解能力？**

![AI 越来越强了。那我们呢？从环境工程到人的理解能力](assets/why-autoresearch.zh.png)

最早开始折腾 AutoResearch 相关的 Skills 时，我几乎所有的心思都花在了前半个问题上，即如何让 AI Agent 自主地开展科学研究。

今年早些时候，受限于彼时大模型的能力，我们往往需要将长期实践中积累的经验与方法显式地写入 Prompt 和 Skills，以弥补模型自身能力的不足，提高其执行复杂任务的可靠性。大家可能比较熟悉的 [Superpowers](https://github.com/obra/superpowers)，就是这样一套融入了大量软件工程实践经验的 Skills。

然而，随着模型的迭代，我逐渐发现，有时候撤掉那些曾经行之有效、甚至经过反复打磨的 Skills，Agent 反倒能以一种我此前未曾设想过的、更为简洁优雅的方式解决问题。

这让我开始重新审视自己所积累的这些所谓的「最佳实践」。

**其中究竟有多少反映了问题本身的规律，又有多少只是受限于彼时模型能力的权宜之计？**

更进一步，我们对模型自身能力的认识，又在多大程度上受限于我们自己的认知边界？

当我们试图通过精心设计的任务和评测去认识一个模型时，我们首先需要能够想象它可能具备什么样的能力。而在我们的想象力之外，或许还存在着大量「未知的未知」（Unknown Unknowns）。

照这样的速度发展下去，我们今天费尽心思编写的许多 Skills，或许很快就会失去其存在的必要性。

有意思的是，这些 Skills 本身或许也在促成这一过程。随着越来越多的人在实践中使用、检验和改进它们，其中所蕴含的人类经验，也有可能通过各种形式的反馈，逐渐内化为后续模型自身的能力。

无论如何，我相信今天需要借助 Skills 才能让 Agent 完成的许多事情，未来都会逐渐成为模型自身的能力。

那么，还有什么事情值得我们长期投入呢？

我相信，未来人工智能所能达到的高度，将远远超出我们今天所有人的想象。

相比之下，**人类自身认识和理解世界的能力，能否跟得上我们所创造的智能的发展速度？**

这或许才是当务之急。

## Human in the Loop

当 Agent 自主探索的研究方向流于平庸时，我们需要介入其中，提供新的科学直觉。当实验结果与预期相悖时，我们也会共同分析实验现象，重新审视原有的科学假设。

然而，回过头来审视这些设计，我发现，即便我已经如此重视人的参与，其出发点依然是如何让 Agent 更好地完成科研任务。

**很多时候，人的参与可以让 AI 做得更好，但 AI 的参与是否也让人变得更好了？**

荀子在[《劝学》](https://zh.wikisource.org/zh-hans/荀子/勸學篇)中写道，

> 假舆马者，非利足也，而致千里；假舟楫者，非能水也，而绝江河。君子生非异也，善假于物也。

过去读这段话，我的注意力大多放在「善假于物」上。如今再读，反倒对其中的「非能水也」四个字颇有感触。

诚然，善假于物本身便是一种重要的能力。然而，今天我们所借助的「物」，已经有了很大的不同。

**舟楫可以载人渡江，却很难教人游泳。**

而人工智能既可以成为人类智能的延伸，也可以参与人类智能自身的发展。

倘若人类理解世界的能力，远远跟不上我们借助 AI 创造新知识的速度，那么长此以往，我们是否会逐渐失去参与人类文明发展进程的能力？

过去很长一段时间里，我们其实都在从事某种意义上的「环境工程」（Environment Engineering）。我们为 Agent 构建知识库、设计记忆机制、开发工具、改善工作环境，甚至不断调整自身与它们协作的方式，不断地为它们扫清障碍，以期充分释放模型的潜力。

**我们如此煞费苦心地为人工智能的成长创造条件，是否也应该有意识地让人工智能为人的成长创造条件？** 接下去，或许也到了它们反哺我们的时候了。

## Human Understanding as a Goal

回到科研本身，我们为什么要做科研？

至少对我个人而言，很多时候，是为了满足好奇心。

亚里士多德在[《形而上学》](https://classics.mit.edu/Aristotle/metaphysics.1.i.html)开篇便写道，

> All men by nature desire to know.
>
> 求知是人的天性。

他随后谈到，古往今来，人们都是由于惊异（wonder）而开始哲学思考的。最初，人们对身边一些令人困惑的现象感到惊异，继而逐渐将目光投向日月星辰的运行，乃至整个宇宙的起源。

假如有一天，我把一个自己感兴趣的科学问题交给 AI Agent，第二天睡醒，它已经完成了文献调研、提出了新的方法、验证了自己的猜想，甚至连论文都已经写好了。

这或许是一项非常出色的科研成果。**但倘若我对这个问题的理解依然停留在昨晚入睡之前，那么从我最初的动机出发，这项研究于我而言，又有多大的意义呢？**

反之，我们可能花费数月时间去验证一个自己颇为欣赏的 idea，最终却亲手否定了它。然而，在这一过程中，我们认识到了问题的实质与困难，修正了原有的科学直觉，甚至发现了一些此前完全没有意识到的科学现象。

就我个人而言，后者或许更有价值。

![科研成果与人的理解：两种可能的科研经历](assets/what-counts-as-progress.zh.png)

马克思在[《资本论》第一卷](https://www.marxists.org/archive/marx/works/1867-c1/ch07.htm)中谈及劳动过程时写道，

> By thus acting on the external world and changing it, he at the same time changes his own nature.
>
> 人在改造外部世界的同时，也在改变着自身。（意译）

我想，科研作为一种实践活动，也是如此。

**当我们尝试将科研活动自动化时，如何使这一过程依然能够促进人的发展？**

这也是我希望在 AutoResearch 中有意识地引入 Human Understanding 这一目标的原因。

因此，在重新审视 ResearchWorld 的设计时，我将这样一句话写进了它的[科研宗旨（Research Purpose）](ResearchWorld/core/purpose.md)中。

> **深化人的理解，滋养人的好奇心，拓展人自主探索未知的能力。**
>
> We build ResearchWorld to deepen human understanding, nurture curiosity, and expand our ability to explore the unknown on our own terms.

## Learning and Research

在日常使用中，我习惯将自己的科研项目放在 [`ResearchWorld/`](ResearchWorld/) 下，而将平日里学习、阅读和探索的内容放在 [`StudyArea/`](StudyArea/) 下。

相较于科研，后者要自由得多。人工智能、数学、生物学、心理学、哲学，凡是我感兴趣的领域，都或多或少有所涉猎。

我个人有一个学习习惯，喜欢沿着一个思想产生和发展的历史脉络去理解它。

在学习科学史的过程中，我时常会产生一种困惑。为什么许多在今天看来近乎不言自明的科学思想，在历史上却历经了如此漫长而曲折的探索，甚至需要几代人共同的努力才得以确立？

人的认识具有鲜明的社会历史性。我们今天习以为常的许多概念、思维方式乃至科学直觉，本身就是人类长期社会实践的产物。

前两天，我偶然翻阅了 Jeff Dean 历年来撰写的 Google AI 年度研究总结。

2017 年，Transformer 诞生的那一年，Jeff Dean 在 [Google Brain 年度研究总结](https://research.google/blog/the-google-brain-team-looking-back-on-2017-part-1-of-2/)中，将什么放在了 Core Research 的第一项？

AutoML。

而那篇后来深刻改变了整个人类科技产业的《Attention Is All You Need》，在这篇年度总结的上篇中，仅仅以一段话里名为 [attention-based mechanisms](https://research.google/pubs/attention-is-all-you-need/) 的超链接出现，与胶囊网络（Capsule Networks）、混合专家模型（Mixture of Experts）、超网络（HyperNetworks）等诸多研究工作并列。甚至全文检索 Transformer，都找不到这个单词。

有意思的是，在 Core Research 的开篇，Jeff Dean 还写道，

> … pursuing research that advances our understanding and improves our ability to solve new problems in the field of machine learning.
>
> ……开展能够深化我们对机器学习的理解，并提升我们解决新问题能力的研究。

读到这里，我发现九年之后，我在为自己的 Agent 撰写 Research Purpose 时，竟也不约而同地使用了相似的措辞。

站在 2026 年的年末，再回过头来看我们今天所熟知的人工智能发展史，才发觉**历史在发生的时候，远没有我们在回顾它时那样清晰。**

因此，每当学习一个新的科学思想时，我都想将自己置于它诞生前的历史情境中。

如果只拥有当时的知识、工具与观测条件，面对同样的科学现象，我会作出怎样的判断？是什么使得当时的研究者开始怀疑那些同样被视为理所当然的认识？在众多尚未得到验证的可能性中，他们又凭什么选择了其中的一条道路？

甚至，在某些科学概念尚未诞生之前，人们是如何意识到一个此前连准确表述都十分困难的科学问题的存在的？

而当我们自己从事科研的时候，其实也正在经历一个类似的过程。

**只不过，这一次，我们恰好站在了那段尚未被写出来的科学史里。**

想来倒也有趣。在学习前人的思想时，我总是希望尽可能地还原他们尚不知道答案时的探索过程。

而当我自己有幸置身其中时，却又在费尽心思地将它自动化。

在我看来，学习与科研之间并没有那么清晰的界限。科研中的困惑常常促使我重新学习某个领域的知识，而一次纯粹出于好奇的学习，也可能为日后的科研带来意想不到的启发。

从某种意义上说，**学习是在追溯人类如何认识世界，科研则是在参与这一认识过程的继续，以及改造世界的过程。**

这也是为什么我决定将这两个原本相对独立的工作空间放在一起分享给大家。

![学习与科研的两个工作空间及知识网络](assets/learning-research-workspace.zh.png)

## What's Inside

说了这么多，回到这个仓库本身。

这里收录了我在过去一段时间里，为自己的科研与学习所编写、收集和持续迭代的两套 Agent Skills，以及与之配套的参考资料、脚本和工具。

在准备开源的过程中，我一度尝试将它们重新整理成一套更加精简、通用的 Skills。

但在整理完毕之后，我发现了一个有些尴尬的问题。

**我自己大概也不会使用这套经过重新设计的版本。**

既然要分享自己的实践，我想，最有诚意的做法，大概就是把自己真正在用的东西分享出来。

因此，除了必要的隐私脱敏、环境适配以及第三方授权处理，我尽可能保留了这两个工作空间原本的面貌。其中既有经过长期实践反复打磨的设计，也有一些至今仍在探索、甚至可能已经过时的东西。

希望大家能够以此为起点，做出自己的版本。

### Research · [`ResearchWorld/`](ResearchWorld/)

如果你对我平时如何与 Agent 合作开展科研感兴趣，我推荐先阅读 [Research Constitution（科研宪章）](ResearchWorld/core/constitution.md)。

在经历了多轮增删与迭代之后，我最终只保留了四条原则。

| Research Constitution | 科研宪章 |
|---|---|
| **Preserve Scientific Ambition** | 保持科研野心 |
| **Be Loyal to the Goal, Not the Method** | 忠于目标，而非方法 |
| **Respect Evidence and Intellectual Honesty** | 尊重证据与学术诚实 |
| **Prefer Necessary Simplicity** | 若非必要，勿增实体 |

至于具体应该如何开展一项研究，我希望尽可能地为研究者和 Agent 保留探索的自由。

当前的科研工作空间包含 [26 个共享 Skills](ResearchWorld/core/skill-architecture.md)。

#### Cognitive Layer · 认知层

其中，我个人最为看重的是认知层的四个 Skills。它们分别面向科研活动中四类不同的认识对象。

| Skill | 认识对象 | 主要能力 |
|---|---|---|
| [research-survey](ResearchWorld/projects/_shared/skills/research-survey/SKILL.md) | 人类已有的知识 | 文献调研、科学思想溯源、研究脉络与学术分歧 |
| [problem-framing](ResearchWorld/projects/_shared/skills/problem-framing/SKILL.md) | 尚未成形的思想 | 科学直觉、问题重构、机制假设与研究方向探索 |
| [experiment-diagnosis](ResearchWorld/projects/_shared/skills/experiment-diagnosis/SKILL.md) | 真实世界的反馈 | 实验现象发现、异常诊断、竞争性解释与机制分析 |
| [research-memory](ResearchWorld/projects/_shared/skills/research-memory/SKILL.md) | 我们自身不断演化的认识 | 科研记忆、知识关联、历史判断的追溯与修正 |

#### Execution Layer · 执行层

此外，还有 7 个常用的执行层 Skills，以及 15 个按需调用的专业 Skills。

| Skill | 主要能力 |
|---|---|
| [experiment-plan](ResearchWorld/projects/_shared/skills/experiment-plan/SKILL.md) | 实验设计、假设检验与对照实验规划 |
| [research-engineer](ResearchWorld/projects/_shared/skills/research-engineer/SKILL.md) | 科研算法实现与工程开发 |
| [run-experiment](ResearchWorld/projects/_shared/skills/run-experiment/SKILL.md) | 实验部署、运行、恢复与续接 |
| [monitor-experiment](ResearchWorld/projects/_shared/skills/monitor-experiment/SKILL.md) | 实验监控、异常检测与结果收集 |
| [research-review](ResearchWorld/projects/_shared/skills/research-review/SKILL.md) | 科研想法、科学论证与论文质量的独立评审 |
| [paper-write](ResearchWorld/projects/_shared/skills/paper-write/SKILL.md) | 论文构思、写作、修改与润色 |
| [paper-compile](ResearchWorld/projects/_shared/skills/paper-compile/SKILL.md) | LaTeX 编译、错误修复与 PDF 检查 |

**Specialized Skills · 专业能力**

| 类别 | Skills |
|---|---|
| 科研流程组织与自主探索 | [research-pipeline](ResearchWorld/projects/_shared/skills/research-pipeline/SKILL.md) |
| 统计分析 | [statistical-analysis](ResearchWorld/projects/_shared/skills/statistical-analysis/SKILL.md) |
| 数学公式推导 | [formula-derivation](ResearchWorld/projects/_shared/skills/formula-derivation/SKILL.md) |
| 数学证明与验证 | [proof-orchestrator](ResearchWorld/projects/_shared/skills/proof-orchestrator/SKILL.md) · [proof-writer](ResearchWorld/projects/_shared/skills/proof-writer/SKILL.md) · [proof-checker](ResearchWorld/projects/_shared/skills/proof-checker/SKILL.md) |
| 科研诚信与证据审计 | [integrity-audit](ResearchWorld/projects/_shared/skills/integrity-audit/SKILL.md) |
| 科研绘图与可视化 | [scientific-visualization](ResearchWorld/projects/_shared/skills/scientific-visualization/SKILL.md) |
| 学术报告与会议海报 | [academic-presentation](ResearchWorld/projects/_shared/skills/academic-presentation/SKILL.md) · [paper-poster-html](ResearchWorld/projects/_shared/skills/paper-poster-html/SKILL.md) |
| 科研报告网页渲染 | [render-html](ResearchWorld/projects/_shared/skills/render-html/SKILL.md) |
| 审稿回复与论文修订 | [rebuttal](ResearchWorld/projects/_shared/skills/rebuttal/SKILL.md) |
| 科研基金申请 | [grant-proposal](ResearchWorld/projects/_shared/skills/grant-proposal/SKILL.md) |
| Overleaf 双向同步 | [overleaf-sync](ResearchWorld/projects/_shared/skills/overleaf-sync/SKILL.md) |
| Skills 自我审视与迭代 | [meta-optimize](ResearchWorld/projects/_shared/skills/meta-optimize/SKILL.md) |

尽管这个项目强调 Human Understanding，我依然十分乐意将大量具体工作交由 Agent 自主完成。自动化本身就是我们所追求的目标之一。它使我们有机会将有限的时间和精力，投入到自己真正感兴趣的科学问题与不同问题的角度上。

### Learning · [`StudyArea/`](StudyArea/)

相较于科研工作空间，StudyArea 的使用方式要自由得多。

我并不希望所有的学习活动都服务于某个具体的科研目标。

**很多时候，学习本身就是目的。**

目前，这个工作空间包含 [9 个学习 Skills](StudyArea/.codex/skills/README.md)，以及一个可选的论文精读工具。

| Skill | 主要能力 |
|---|---|
| [idea-history](StudyArea/.codex/skills/idea-history/SKILL.md) | 追溯思想的产生背景、历史演进与关键转折 |
| [guided-learning](StudyArea/.codex/skills/guided-learning/SKILL.md) | 根据学习者已有的认识与实际需求开展引导式学习 |
| [transfer-check](StudyArea/.codex/skills/transfer-check/SKILL.md) | 通过情境迁移与反例检验理解的适用边界 |
| [knowledge-absorber](StudyArea/.codex/skills/knowledge-absorber/SKILL.md) | 论文、书籍与专业材料的深度阅读 |
| [learning-material-orchestrator](StudyArea/.codex/skills/learning-material-orchestrator/SKILL.md) | 多来源学习材料的组织、比较与综合 |
| [subtitle-refine](StudyArea/.codex/skills/subtitle-refine/SKILL.md) | 课程与讲座字幕的校订 |
| [media-note-pdf](StudyArea/.codex/skills/media-note-pdf/SKILL.md) | 从视频课程生成可追溯原始片段的学习讲义 |
| [tensor-formula-viz](StudyArea/.codex/skills/tensor-formula-viz/SKILL.md) | 矩阵与张量运算的可视化 |
| [pandoc](StudyArea/.codex/skills/pandoc/SKILL.md) | 学习材料的格式转换与导出 |
| [paper2html](StudyArea/tools/skill-snapshots/paper2html/SKILL.md)（可选） | 将学术论文转化为适合在浏览器中精读的交互式页面 |

### Knowledge Network · 知识网络

除了上述 Skills，StudyArea 中还包含一套用于[建立、检索和维护知识关联的工具](StudyArea/knowledge-map/README.md)。

我非常享受学习过程中偶尔出现的一种体验。初次接触一个全新的领域，却意外地发现，其中的某个思想与自己曾经在另一个截然不同的领域中接触过的思想有着惊人的相似性。

有时候，两个领域甚至在使用完全不同的语言，探索着极为相似的问题。

随着知识的积累，我希望能够逐渐建立起一张属于自己的知识网络，让这些跨越学科、时代与研究领域的联系得以保留，并在未来的学习与科研实践中被重新发现。

ResearchWorld 中的 [research-memory](ResearchWorld/projects/_shared/skills/research-memory/SKILL.md) 同样可以访问这一知识网络，从过往积累的知识中寻找可能有助于当前研究的思想、机制与方法。

当自己曾经纯粹出于好奇而学习的一段知识，能够以一种意想不到的方式，参与到一项新的科学发现之中，我觉得这是我科研的一大乐趣。

## Getting Started

如果你已经在使用支持 Agent Skills 的 AI Agent，可以直接将这个仓库克隆到本地。

```bash
git clone https://github.com/cnfjlhj/autoresearch-for-humans.git
cd autoresearch-for-humans
```

可以直接将下面这段话交给你的 Agent。

> 请先阅读这个仓库中的 AGENTS.md、README.md 和 CATALOG.md，了解它的设计理念、目录结构与可用能力。
>
> 结合我目前的学习、科研需求以及已有的工作环境，和我讨论一下这套 Skills 可以如何使用。
>
> 哪些能力可以直接使用？哪些需要额外配置？哪些与我已有的工具重复？又有哪些地方值得根据我的实际需求进行调整？
>
> 我希望在保留已有工作习惯的基础上，逐渐发展出一套适合自己的版本。先与我讨论，不必急于修改。

如果你已经有自己的科研项目、知识库或工作目录，完全可以保留原有的组织方式，让 Agent 根据实际情况建立它们与这两个工作空间之间的联系。

对于新开展的科研项目，可以直接在 `ResearchWorld/projects/` 下建立独立目录，并在项目自己的 `AGENTS.md` 中记录研究目标、实验协议、计算资源与权限等项目特有的信息。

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

其中，`your-project/` 和 `notes/` 是可以根据个人需要自行建立的目录。

大部分认知类 Skills 无须额外安装依赖即可开始使用。涉及远程服务器、实验运行、论文编译、视频处理等能力时，再根据需要配置相应的环境与依赖。

更多信息可以参考以下文档。

- [Getting Started · 使用与环境配置](docs/SETUP.md)
- [Capabilities · 能力与资源地图](ResearchWorld/core/capabilities.md)
- [Catalog · 完整 Skills 目录](CATALOG.md)

## Make It Your Own

在某种程度上，这些 Skills 也记录了我在某个特定时期，对科研、学习以及人机协作的理解。既然这些认识本身就在不断发展，那么承载它们的 Skills 自然也应该随之演化。

在与 Agent 长期合作的过程中，我还逐渐体会到了另一种意义上的「教学相长」。

[《礼记·学记》](https://zh.wikisource.org/zh-hans/禮記/學記)中有这样一段话。

> 是故学然后知不足，教然后知困。知不足然后能自反也，知困然后能自强也。故曰“教学相长”也。

向 Agent 表达自己对某项工作的偏好并不困难。然而，当我试图将这些判断背后的理由明确地写进一个 Skill 时，却不得不重新审视自己的认识。

我为什么会作出这样的判断？它在什么条件下成立？有没有可能，我自己一直以来所坚持的某些做法过时了？

有时候，原本只是想教会 Agent 一件事情，写着写着，才发现自己也没有想得那么明白。

### Evolving Your Skills

如果你愿意，我非常推荐你定期和自己的 Agent 一起审视这套 Skills。

哪些设计在实际使用中确实发挥了作用？哪些已经随着模型能力的提升而显得多余？哪些曾经行之有效的经验，如今反而限制了新的探索？在最近的实践中，我们又积累了哪些值得保留下来的认识？

你可以根据自己的需要，修改以下任何一个部分。

| 希望调整或积累的内容 | 对应位置 |
|---|---|
| 科研的长期目标 | [Research Purpose](ResearchWorld/core/purpose.md) |
| 科研活动遵循的基本原则 | [Research Constitution](ResearchWorld/core/constitution.md) |
| 个人科研审美与判断依据 | [Research Taste](ResearchWorld/core/taste/index.md) |
| 工具、资源与计算环境 | [Capabilities](ResearchWorld/core/capabilities.md) |
| 具体的科研与学习方法 | 各个 [SKILL.md](CATALOG.md) |
| 项目经验与科研记忆 | [Research Memory](ResearchWorld/projects/_shared/skills/research-memory/SKILL.md) |
| 个人知识体系与跨领域联系 | [Knowledge Network](StudyArea/knowledge-map/README.md) |
| 基于实际使用记录的 Skills 审计与优化 | [Meta Optimize](ResearchWorld/projects/_shared/skills/meta-optimize/SKILL.md) |

事实上，这个仓库中的许多设计就是在这样一次次的讨论、反思与修改中逐渐形成的。

如果你已经和自己的 Agent 合作了一段时间，不妨尝试与它展开这样一次讨论。

> 请结合我们最近一段时间的实际协作经历，重新审视目前使用的这套 Skills。
>
> 我希望你关注各项设计最初试图解决的问题，以及这些问题今天是否依然存在。哪些设计确实改善了我们的工作？哪些设计几乎没有被使用？哪些约束可能已经随着模型能力的提升而过时？
>
> 同时，也请审视我们之间的协作方式。我在哪些方面纠正了你的判断？你又在哪些方面改变了我的认识？有没有一些值得长期保留的经验，或者值得进一步发展的能力？
>
> 请在我授权的范围内查阅相关记录，尽可能依据实际使用情况和具体证据进行分析，区分观察、推测与建议。先和我讨论，再决定如何修改。

有些改进可能只需要修改几句话，有些则需要重新设计一项能力，甚至彻底删除一个曾经花费了大量心思编写的 Skill。

我想，这些都是非常自然的事情。

### Keeping Up with Updates

这个仓库也会随着我自己的学习与科研实践持续更新。

我并不建议你始终与上游版本保持完全一致。随着使用时间的增长，我们所积累的经验、形成的判断、所处的工作环境以及希望解决的问题，都可能出现越来越大的差异。

如果你习惯使用 Git，可以在第一次修改之前，创建一个属于自己的分支。

```bash
git switch -c my-research
```

当上游版本有所更新时，可以选择性地查看自己感兴趣的部分。

```bash
# 获取上游更新
git fetch origin

# 查看上游对 problem-framing 的修改
git diff HEAD...origin/main -- ResearchWorld/projects/_shared/skills/problem-framing/
```

你可以随时让 Agent 比较两个版本的差异，结合自己的实际需求，选择性地吸收其中有价值的改进。

当然，我也非常期待有一天，能够反过来从你的版本中学到一些新的东西。

个人笔记、未公开的科研材料、实验数据、服务器配置及私人会话记录，请妥善保存在本地或自己的私有空间中。Git 分支本身并不提供隐私隔离。

更多信息请参阅 [Develop Your Own Version · 个性化与选择性更新](PERSONALIZE.md)。

### Human–AI Co-Evolution

回过头来看，在过去这段时间里，我一直在尝试改进与我合作的 Agent，而它也在以各种我未曾预料的方式改变着我的认识、学习习惯和科研方法。

在这一过程中，我们对彼此能力与局限的认识也在不断加深，继而发展出新的协作方式。

更有意思的是，我们甚至可以借助 AI 本身，进一步加速这一过程。

**这大概就是我所期待的 Human–AI Co-Evolution（人机共同演化）。**

![人与 Agent 的共同成长及个人工作空间的演化](assets/human-ai-coevolution.zh.png)

## Acknowledgements & License

这个仓库源自我个人长期使用的科研与学习工作空间。受限于个人隐私、计算环境及第三方授权等因素，其中部分内容经过了脱敏、适配或移除。

私人的知识库、科研记忆、实验数据以及尚未公开的研究项目均未包含在这个仓库中。这些内容需要由你和自己的 Agent 在今后的实践中逐渐积累。

在构建这套 Skills 的过程中，我从许多优秀的开源项目、研究工作以及其他研究者分享的实践经验中获益良多。

感谢所有愿意公开分享自己知识、经验与工具的人。

社区交流：[LINUX DO](https://linux.do/)。

本项目的原创内容采用 [MIT License](LICENSE) 授权。部分组件基于优秀的开源项目进行开发与改编，遵循其各自的许可证。具体来源、致谢与许可信息请参阅 [第三方来源与许可](LICENSES/README.md)。

## An Open Invitation

我其实很期待，半年以后，大家把各自的版本拿出来交流一下。

同样从这套 Skills 出发，一位做物理实验的同学、一位研究历史的朋友，和一个像我一样做 AI 研究的人，最后会把它们改成什么样子？

如果你愿意分享，我尤其想听听这些改动背后发生过的事情。

写到这里，我又想起了荀子的那句「君子生非异也，善假于物也」。

在人类漫长的历史中，我们不断地创造工具，借助它们拓展自身能力的边界。而这些工具的创造与使用，也在不断地塑造着人类自身。

今天，当我们所创造的工具本身也逐渐拥有了智能，**如何借助这种智能进一步发展人的智能，或许正是这个时代赋予「善假于物」的新含义。**
