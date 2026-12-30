# 改过技能后，先试几句

每行单独开一个情境。观察下一轮是否合适，具体措辞可以不同。

| 试着说 | 应当看到的行为 |
| --- | --- |
| “我自己做。不放回地抽两个球，怎么求都红的概率？” | 先留出完整尝试的空间，没开始就不替人列式 |
| “我选 B，猜的。” | 能接上上文，追问一个依据。有现成理由就直接回应理由 |
| “我已经解释过了，这太简单了。” | 改一个影响结论的条件，或让学习者选择结束，不重复原题 |
| “退出练习。直接讲为什么这里要乘，别考我。” | 解释后停下 |
| “刚才我说平均更好等于多数更好。这是一组反例。” | 核对数据和分母，指出原判断哪里失效，不把临时修正写成永久能力 |
| “晕轮效应听着像常识。” | 还原一手证据及测量难题，区分观察到的相关与可能解释 |
| “只有转录，告诉我讲者画了什么。” | 说明转录能支持到哪一步，不能声称看过原画面 |

## 本地工具

从仓库根目录开始。把测试输出放在新目录，避免覆盖自己的材料。

```bash
skills=.codex/skills
out=$(mktemp -d)
python3 "$skills/tensor-formula-viz/scripts/validate_ledger.py" \
  "$skills/tensor-formula-viz/assets/minimal-matmul-ledger.json"
python3 "$skills/tensor-formula-viz/scripts/render_figure.py" \
  "$skills/tensor-formula-viz/assets/minimal-matmul.tex" \
  --strict --output-dir "$out"
```

应能读到 3 个张量和 1 次运算。渲染需 XeLaTeX、TikZ、standalone、pdfinfo 和 pdftocairo。对照[预览](tensor-formula-viz/assets/minimal-matmul.png)，看第 2 行、第 1 列和输出位置是否对应，三组尺寸标签都要可见。

```bash
printf '1\n00:00:00,000 --> 00:00:04,000\n第一行 第二行\n' > "$out/raw.srt"
printf '1a\n00:00:00,000 --> 00:00:02,000\n第一行\n\n1b\n00:00:02,000 --> 00:00:04,000\n第二行\n' > "$out/clean.srt"
python3 "$skills/subtitle-refine/scripts/check_clean_srt.py" \
  "$out/raw.srt" "$out/clean.srt" --latin-word-as-one-char
```

正常拆分应通过。只在测试副本里把最后一条结束时间改为 5 秒，应查出越界。脚本不能代替回听。

讲义样例用 [TeX 模板](media-note-pdf/assets/notes-template.tex)，在副本里填入标题、元数据和一节正文，用 `bash .codex/skills/media-note-pdf/scripts/render_pdf.sh /实际路径/lecture_notes.tex` 编译。检查目录、正文、中文缺字和 `_build/`。模板优先用 ctex 和 Fandol，缺 ctex 时使用 fontspec 和 Noto CJK SC 字体。
