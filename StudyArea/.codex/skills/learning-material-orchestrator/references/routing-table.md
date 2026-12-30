# 先看读者要拿到什么

| 要做的事 | 入口 | 容易丢掉的证据 |
| --- | --- | --- |
| 把讲座、播客、访谈或转录变成讲义 | [media-note-pdf](../../media-note-pdf/SKILL.md) | 时间、说话人、原画面与转述的区别 |
| 校对字幕文件 | [subtitle-refine](../../subtitle-refine/SKILL.md) | 原始编号、拆分边界、疑似误听 |
| 读透一份文档、论文或代码 | [knowledge-absorber](../../knowledge-absorber/SKILL.md) | 版本、原句、表格脚注、具体函数 |
| 把论文做成单文件精读网页 | 已安装的 paper2html 或检查[仓内快照](../../../../tools/skill-snapshots/paper2html/SKILL.md) | 源文件、图号和缺失的附录。快照不代表已安装，导出与发布分开 |
| 理解一个概念的来历 | [idea-history](../../idea-history/SKILL.md) | 原问题、当时的证据和后来的解释 |
| 陪练或拿新情境验证 | [guided-learning](../../guided-learning/SKILL.md) 或 [transfer-check](../../transfer-check/SKILL.md) | 学习者本人的推理、得到过的提示 |
| 画张量运算图 | [tensor-formula-viz](../../tensor-formula-viz/SKILL.md) | 轴、局部形状、重绘标注 |
| 转成文档或排引用 | [pandoc](../../pandoc/SKILL.md) 或已可用的专用文档工具 | 引用、公式、图和分页 |

表格按目标选一行即可。缺少特定工具时，先利用能直接读取的材料，说明少了什么。不要把一条普通提问扩成整套制作流程。

## 回到原文

从读者指定的原段、已有课程或 `TOPICAL-INDEX.md` 找起。获准访问本地关系库时，从 StudyArea 根目录运行 `node knowledge-map/knowledge-relations.mjs suggest --query="关键词"` 或 `node knowledge-map/knowledge-relations.mjs show --id="已有标识"`。索引不是全文；若漏掉了关键段落，在已获准的具体主题下用 [Study Recall](../../../../../ResearchWorld/projects/_shared/skills/research-memory/references/learning-exchange.md) 查原文。只授权读一段就不要搜索整库。

读回原始出处及适用条件，区分同源转述和独立证据。实验结果回到原项目查证；只在获准维护时修订原入口，不能把“对比”边当成撤回记录。
