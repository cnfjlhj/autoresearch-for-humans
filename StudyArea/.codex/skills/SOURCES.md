# 学习工具的来源与许可

根目录的 [MIT 许可](../../../LICENSE)只覆盖原创贡献。分发前请同时查阅[第三方声明](../../../NOTICE.md)和下面各组件的说明。

## 学习方法

- [guided-learning](guided-learning/SKILL.md) 改编自维护者提供的英文 Guided Learning 提示词。未核实原文作者或再分发许可；它不代表任何产品的官方提示词。
- [九种学习方法](guided-learning/references/methods.md)分别附上对应论文的 DOI。例子和[对话](guided-learning/references/dialogues.md)为本项目编写，论文实验与实际聊天的条件有差异。
- [idea-history](idea-history/SKILL.md) 和 [transfer-check](transfer-check/SKILL.md) 是为这里写的两个练习入口。前者的评分案例来自 [Thorndike 1920 年的论文](https://doi.org/10.1037/h0071663)，后者的两块试验田是教学假设。

## 阅读与材料整理

- [knowledge-absorber](knowledge-absorber/SKILL.md) 参考了 [YangYuHou/StudyAnalysis-Skills](https://github.com/YangYuHou/StudyAnalysis-Skills/tree/b950af5f7c60145c8322b4a5ccbd530ba791dc69/knowledge-absorber)。上游[中文](https://github.com/YangYuHou/StudyAnalysis-Skills/blob/b950af5f7c60145c8322b4a5ccbd530ba791dc69/README.md#L5)和[英文](https://github.com/YangYuHou/StudyAnalysis-Skills/blob/b950af5f7c60145c8322b4a5ccbd530ba791dc69/README_EN.md#L5)说明均标注 MIT，但该提交没有单独的许可证文件。这里不分发原采集脚本和依赖清单；如需引入，应先核实权利人和适用声明。
- [learning-material-orchestrator](learning-material-orchestrator/SKILL.md)、[media-note-pdf](media-note-pdf/SKILL.md) 和 [pandoc](pandoc/SKILL.md) 沿用 StudyArea 的工作方法，部分早期来源尚待核实。[Pandoc 手册](https://pandoc.org/MANUAL.html)仅作命令参考。

### 讲义模板的沿革

旧版讲义与 wdkns 的 [lecture.tex](https://github.com/wdkns/wdkns-skills/blob/22bcf90e53d2126aabe43181ab7503bf684318ed/templates/tex/lecture.tex) 和[视频笔记模板](https://github.com/wdkns/wdkns-skills/blob/22bcf90e53d2126aabe43181ab7503bf684318ed/skills/bilibili-render-pdf/assets/notes-template.tex)（[GPLv3](GPL-3.0.txt)）有相同的排版片段和提示框设计。感谢 wdkns 的工作。2026-12-30 依照旧版接口重写了[讲义模板](media-note-pdf/assets/notes-template.tex)：保留元数据、三种提示框及 HTML 转换器所需的扉页边界，重新实现封面、来源栏、跨页批注和代码排版。历史版本中来自上游的部分仍按上游许可处理。

### 论文讨论角色

[paper2html](../../tools/skill-snapshots/paper2html/SKILL.md) 的七段英文任务引自 [MIT MAS.S60 课程讲义第 26 页](https://mit-mi.github.io/how2ai-course/spring2025/schedule/lec1%20-%20introduction.pdf#page=26)。更早的角色研读法和任务文本见 Alec Jacobson 与 Colin Raffel 的 [Role-Playing Paper-Reading Seminars](https://colinraffel.com/blog/role-playing-seminar.html)（2021）。[原文和出处](../../tools/skill-snapshots/paper2html/references/other-discussion-roles.md)保留在工具旁；引用不等于获得再分发授权。

## 字幕精修与张量图

来自 [wdkns/wdkns-skills](https://github.com/wdkns/wdkns-skills/tree/22bcf90e53d2126aabe43181ab7503bf684318ed)，沿用上游 [GPL-3.0 许可全文](GPL-3.0.txt)。

- [subtitle-refine 上游](https://github.com/wdkns/wdkns-skills/tree/22bcf90e53d2126aabe43181ab7503bf684318ed/skills/subtitle-refine) · [本地改编说明](subtitle-refine/SKILL.md)
- [tensor-formula-viz 上游](https://github.com/wdkns/wdkns-skills/tree/22bcf90e53d2126aabe43181ab7503bf684318ed/skills/tensor-formula-viz) · [本地改编说明](tensor-formula-viz/SKILL.md)

技能组织参考 [OpenAI 关于精简技能的说明](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)和[本地目录发现说明](https://learn.chatgpt.com/docs/build-skills)。模型版本不写进触发条件。
