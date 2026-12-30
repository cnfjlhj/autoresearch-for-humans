---
name: pandoc
description: 用 Pandoc 将学习笔记导出为 HTML、DOCX、PDF 或 LaTeX，保留公式、插图和引文。纯内容修改无需转换。
---

# 把笔记带到另一个地方

先看读者在哪里读。手机离线看重点检查图片与公式能否离线显示，交给别人改用 DOCX，需稳定分页则试 PDF。用户选定了格式就沿用。保留源文件，给导出结果一个独立路径。

在源文件所在目录运行 `pandoc --version`，核实所需引擎、字体和资源。若 `pandoc --help` 不含 `--math-method`，旧版本可用 `--mathml` 替代 `--math-method=mathml`。根据目标选一条命令，输出文件名换成可用的新路径。

```bash
pandoc lesson.md --standalone --metadata title="学习笔记" --math-method=mathml -o lesson.html
pandoc lesson.md -o lesson.docx
pandoc lesson.md --pdf-engine=xelatex -V CJKmainfont="Noto Serif CJK SC" -o lesson.pdf
pandoc lesson.md --standalone -t latex -o lesson.tex
```

- HTML 要求单文件时，先确认当前版本支持 `--embed-resources`，且图片等引用都可用。离线打开验证，尤其是数学式。
- PDF 示例需要可用的 XeLaTeX、中文排版组件和指定字体。缺少其中一项就报告具体问题，保留原稿和已完成的产物。
- 有文献时检查引用键，再按需附加 `--citeproc --bibliography=refs.bib --csl=style.csl`。没有自定义样式就省略最后一项。Word 模板用 `--reference-doc=template.docx`。
- 只对可信输入开启过滤器，检查被引用的本地或远程资源。转换前不要自动安装软件或改全局配置。

打开成品，挑一条含图、公式或引文的段落与原文对照。检查长表、脚注、中文缺字和链接。把跑过的命令留给需要重复导出的读者。

命令选项以 [Pandoc 手册](https://pandoc.org/MANUAL.html)及本机帮助为准。版本来源见[记录](../SOURCES.md)。
