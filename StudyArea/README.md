# StudyArea

我读东西的时候，最容易被两句话骗过。一句是“这我早就知道了”，另一句是“嗯，讲得很清楚”。

比如晕轮效应。说一个人长得好看，别人就觉得他聪明，听上去没什么新鲜的。可如果把体格、智力、领导力和品格分成四栏，还特意提醒评分者每次只看一栏，为什么打出来的分数仍然会一起升降？又怎么知道这些能力原本就没有关系？

[从 1920 年那张评分表读起](.codex/skills/idea-history/SKILL.md#示例)，这个概念就值得再想一会儿了。

## 今天想怎么学？

可以直接说下面任意一句。只想听讲、查一个事实，或者想停在这里，都可以。

| 现在的想法 | 在对话里这样说 |
| --- | --- |
| 我想自己想通 | [`$guided-learning`](.codex/skills/guided-learning/SKILL.md) 我在学条件概率。先听我怎么算，卡住再给一个提示。 |
| 这不就是常识吗 | [`$idea-history`](.codex/skills/idea-history/SKILL.md) 既然今天看起来这么显然，当年的人到底被什么难住了？先给原话，再讲你怎么理解。 |
| 讲得我好像懂了 | [`$transfer-check`](.codex/skills/transfer-check/SKILL.md) 把背景换掉，别告诉我考什么。只给一个能区分真懂和眼熟的例子。 |
| 这一段我看了三遍 | [`$knowledge-absorber`](.codex/skills/knowledge-absorber/SKILL.md) 对着原文，帮我找出作者从这句话跳到下一句时省略的那一步。 |
| 论文和演讲好像说反了 | [`$learning-material-orchestrator`](.codex/skills/learning-material-orchestrator/SKILL.md) 把两段话放在一起，看看定义、条件和证据分别有什么不同。 |

引导式学习沿用五部分提示词。想自己做题时，助手把答案留给你。说“退出练习，直接讲”就切回讲解。想看它怎么接住“我猜的”“太简单了”或“今天别考我”，翻[这几段对话](.codex/skills/guided-learning/references/dialogues.md)。

[九种学习方法](.codex/skills/guided-learning/references/methods.md)按卡住的原因来选。每种都配了一个可以当场试的小例子和研究原文。聊天里通常只会用到一个。

## 一张图能省掉多少解释？

看矩阵乘法时，先盯住结果里那一格。蓝色的一行和橙色的一列配对相乘，再把四个数加起来，得到的就是它。

![矩阵 X 的第二行和 W 的第一列决定 Y 的第二行第一列](.codex/skills/tensor-formula-viz/assets/minimal-matmul.png)

[看图的源文件](.codex/skills/tensor-formula-viz/assets/minimal-matmul.tex) · [画一张自己的图](.codex/skills/tensor-formula-viz/SKILL.md) · [校字幕](.codex/skills/subtitle-refine/SKILL.md) · [把讲座做成讲义](.codex/skills/media-note-pdf/SKILL.md) · [导出笔记](.codex/skills/pandoc/SKILL.md)

## 在本地用

[技能目录](.codex/skills/README.md)里是实际的指令和例子。从 StudyArea 目录或组合仓库根目录打开支持项目技能的客户端。这里保留 `.codex/skills/` 作为原件，在 [Codex 识别的目录](https://learn.chatgpt.com/docs/build-skills) `.agents/skills/` 下用相对符号链接指回原件。

如果 Windows 检出后链接变成了一行文本，或者客户端没有显示技能名，可以直接说“请按 `.codex/skills/guided-learning/SKILL.md` 带我学”。有旧版同名技能时，先确认客户端实际读的是哪一份。

对话练习无需安装依赖。文档、字幕和图示工具按需使用。[知识地图工具](knowledge-map/)和 [paper2html 快照](tools/skill-snapshots/paper2html/)保留在原处。快照不随九个技能自动加载。

[来源与许可](.codex/skills/SOURCES.md) · [检查这些技能是否按预期工作](.codex/skills/CHECKS.md)
