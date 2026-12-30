---
name: paper2html
description: Use when turning an academic paper PDF/arXiv/OpenReview page/local LaTeX source into a single-file Chinese HTML deep-reading page, especially when the user wants a Cheat-Sheet style explanation, KaTeX formulas, figures/tables, validation, current-channel delivery, or publication under the configured compatible blog /research/.
---

# Paper2HTML

## Overview

Create one self-contained Chinese `index.html` that lets the user read the page and understand the paper without reopening the PDF. Default style: a story-first opening followed by a clear Cheat-Sheet page, focused evidence, KaTeX formulas, and no decorative complexity. Every completed page ends its substantive analysis with all seven MIT **Other Discussion Roles**, each showing the original prompt verbatim and a source-grounded response.

Use scripts first. Keep this skill as workflow/quality gates, not a long prompt.

## Scripted Path

```bash
# 1) Create workspace + source-boundary note + starter index.html
<paper2html-root>/scripts/bootstrap_paper2html.py \
  --title "Paper Title" \
  --slug paper-slug \
  --out /path/to/output/paper-slug-YYYYMMDD \
  --arxiv 2504.07952 \
  --github https://github.com/org/repo \
  --publish-to self-evolving-agent/topic/paper-slug

# 2) If TeX/source exists, create a structural inventory
<paper2html-root>/scripts/tex_inventory.py \
  /path/to/output/source/unpacked \
  --out /path/to/output/notes/tex-inventory.md \
  --json /path/to/output/notes/tex-inventory.json

# 3) Optimize figures and get data URIs for single-file HTML
<paper2html-root>/scripts/optimize_paper_images.py \
  paper_figures/*.pdf paper_figures/*.png \
  --out-dir /path/to/output/assets/optimized \
  --width 1600 \
  --data-uri-json /path/to/output/assets/data-uris.json

# 4) Validate final HTML.
<paper2html-root>/scripts/validate_paper_html.sh \
  /path/to/output/index.html --public

# 5) (Optional) Start a local file server so the user can open the HTML
#    in their browser directly (useful when the agent runs inside WSL
#    and the browser is on the host).
python3 -m http.server <port> --bind 0.0.0.0 &
# Then tell the user: http://localhost:<port>/index.html

# 6) Publish to the configured compatible blog when the user explicitly authorizes public deployment and configures PAPER2HTML_BLOG_ROOT.
#    --ship now validates, imports, formats, checks, commits, pushes,
#    waits for the Cloudflare Pages workflow, and verifies the public URL.
<paper2html-root>/scripts/publish_paper2html.sh \
  /path/to/output/index.html \
  --to self-evolving-agent/topic/paper-slug \
  --source "https://arxiv.org/abs/REPLACE_WITH_PAPER_ID" \
  --title "Paper Title" \
  --description "One sentence summary" \
  --tags "paper-reading,agent" \
  --ship
```

## Workflow

1. **Freeze source boundary**
   - Treat user input as a locator for one paper, then look for public adjacent artifacts: arXiv source/PDF, OpenReview, proceedings, project page, GitHub, appendix, dataset/model cards.
   - Run `bootstrap_paper2html.py` when starting from a known title/arXiv/GitHub. Otherwise manually create the same `notes/source-boundary.md`.
   - Separate **reading sources** from **public evidence sources**. Public pages must not expose local paths, private source filenames, review metadata, private prompts, or run logs.
   - If public publishing is requested and no public paper source exists, generate private HTML only and do not publish.

2. **Extract material**
   - Prefer TeX/source packages over PDF-only reading. Run `tex_inventory.py` when source exists.
   - Build a paper material pack: metadata, outline, claims, notation, equations, algorithms, figure/table map, experiment map, appendix details, public links.
   - Use PDF rendering for visual verification and figure/table placement. `pdftotext` is only an auxiliary index.
   - Before inserting any figure/table, record: original caption, page/source, what the visual/table itself shows, allowed HTML caption, and any nearby callout needed for broader interpretation.
   - **Figure coverage gate:** every paper figure discovered from TeX/source/PDF (`includegraphics`, figure environments, appendix figures, or PDF-only rendered figures) must appear in the final HTML by default. If a figure is not useful in the main narrative, include it in a "完整图谱 / Figure Gallery" appendix section. Omit a figure only with an explicit `notes/figure-table-map.md` waiver that states why it is duplicate, unreadable, non-public, or legally/safety inappropriate.
   - Add a machine-checkable marker for every included paper figure, e.g. `<figure data-figure="name.pdf">...`, and verify discovered figure basenames against these markers before completion. Do not expose local/source-directory paths in public HTML markers.
   - Extract reproducibility details: datasets, splits, models, baselines, metrics, prompts, tool/prover/solver versions, decoding, timeouts, retries, appendix-only settings.

3. **Grounding：先到人类知识边界，再锚定真实增量**
   - 目的：在写主体内容之前，先抵抗论文逻辑链对注意力的污染——不让模型沦为论文叙述的“墙头草”复述者。讲座机制：论文 A→B→C→D 全扣起来“看起来正确”，模型极易接受，于是所有总结都变成作者观点的复述。
   - **反循环条款（最关键）**：anchor 第①段“人类已知边界”必须至少部分来自**论文之外的外部检索**——使用 `smart-search`（默认检索路由）和 `/arxiv` skill 查证相关问题的解决程度，**明确禁止仅由论文 related work 一节改写而来**。否则就是“墙头草式 grounding”——形式上完成步骤，机制上污染原样发生。用“已解决/部分解决/未解决”三档标注，对应讲座“解决到什么程度”。
   - **边界必须落到公开链接**：没有公开链接支撑的“已知边界”就是另一种幻觉污染。无法给出可信公开依据时，如实标注“属模型记忆、待核”，与 skill 既有 evidence-boundary 精神一致。
   - 再锚定本论文的**真实增量**：相对于此边界，站在审稿人/人类立场看它给人类加了什么新知识，而非复述 abstract 的 contribution 段。判断标准：这个增量是否在人类已知边界上真正往前推进，还是同一坐标内的重新表述。若增量对整体不成立（如优化的是问题的 1% 而非 99%），如实标注。
   - **适用范围**：grounding 默认对所有论文启用。对增量平平的论文，anchor②如实标注“增量有限/属同一坐标内的重新表述”，不强行拔高；对纯综述类，anchor②改为“综述的组织增量”而非“新知识增量”；对极短论文，三段可压缩为一段。无论如何不跳过 anchor。
   - 产出 `notes/grounding-anchor.md`（与 source-boundary/material-pack/figure-table-map 同构，第四个 notes 成员），含三段：
     1. 人类已知边界（相关问题与解决程度，**附公开链接**；标注“已解决/部分解决/未解决”）
     2. 真实增量（一句话，审稿人立场，**相对于①的边界**定义）
     3. 写作锚点（主体各节如何围绕增量组织——哪些节承担增量论证、哪些是纯复述性事实；短清单，不膨胀成第二份 outline）
   - **anchor 是 7 role 的共享上游**：它本质上是把 Archaeologist（`references/other-discussion-roles.md` 定位视角）与 Scientific Peer Reviewer（增量判断）从流程末尾前置到写作之前。后续这两个 role 的 response 应直接引用 anchor ①②，避免重复检索。
   - anchor 是内部工作笔记，**不进公开 HTML**；公开 HTML 中引用的链接须同时出现在 Reference / Evidence。

4. **Write the page**
   - Build the source-faithful content skeleton from the material pack **and the grounding anchor**. The anchor’s 真实增量 (§②) is the organizing spine of the page, not the paper’s own narrative order.
   - 写作前先回顾 `notes/grounding-anchor.md` 锚定的“真实增量”，后续故事、动机、方法、实验、评论都以此为组织主线。写 `我的评论` 和 7 roles 前，先自问一次：“这里我是复述论文能自圆其说的逻辑，还是在用独立的人类立场评估其是否成立？”若发现自己在复述论文叙述而非围绕增量论证，回到 anchor 重写该节。
   - The model should directly construct the full `index.html` using the
     `assets/cheatsheet-template.html` as the base visual skeleton.
   - No separate Gemini visual-draft pass is used (the `gemini_frontend_pass.sh`
     script has been removed).
   - Use the fixed section order unless the paper demands a small adjustment:
     `先讲一个故事`, `故事与技术如何对应`, `先给结论`, `研究动机`, `数学表示及建模`, `算法流程/方法`, `实验设计`, `实验结果`, `我的评论`, `One More Thing`, `Other Discussion Roles / 其他讨论角色`, `Reference / Evidence`.
   - Open with a compact narrative that gives the reader a concrete protagonist or system, its goal, the obstacle or anomaly, why the obvious explanation is insufficient, and the paper's turning point. The story should create the need for the technical question rather than restating the abstract in casual language.
   - Prefer a source-supported discovery, experiment, or historical episode when one exists. Otherwise use an explicitly labeled thought experiment or teaching analogy. Never invent author dialogue, private motivation, chronology, or experimental results.
   - Follow the narrative with a short `故事与技术如何对应` bridge that maps the story's actors, conflict, and turning point to the paper's actual concepts, method, and evidence. Mark which details are analogy and which are source facts.
   - Keep the opening proportional—usually one screen or a few short paragraphs. It is an entry into the paper, not a replacement for the conclusion, equations, experiments, caveats, or evidence boundary.
   - Add a short version note near the top: reading basis and retrieval date, without local paths.
   - Write as deep-reading Cheat-Sheet, not abstract translation. The page should recover motivation, modeling, method, experiments, results, and reviewer-level caveats.
   - Bind each major claim to evidence and state boundaries when evidence does not support a stronger conclusion.
   - Use Chinese by default; keep paper terms, model names, datasets, commands, and identifiers in English.
   - **论文原文引用的翻译规范（长难句分层）**：引用论文原文时禁止把逐词直译的长句直接当译文。判定门槛：引用的英文原文 ≥ 35 词，或含两层以上从句/插入语，即按"长难句"分层处理，模板为——
     1. **原文**：保留英文原句，供读者核对；
     2. **通俗翻译**：按中文节奏重写成 1–3 个短句，不追求逐词对位；术语首次出现括注英文；允许调整语序、把长定语拆成独立短句；
     3. **拆开讲**：只拆论证结构（如 旧观点 / 新证据 / 结论，或 因果链），不逐句复述译文；
     4. **术语表**：仅列出影响理解的关键术语（如 derivative / drives / stimuli），3–6 个以内，不做逐词表；
     5. **一句话总结**：用一句话给出这段话的核心主张。
     短句引用（门槛以下）只做"原文 + 好的翻译"两层，不加仪式性层次。
   - **翻译质量自检**：通俗翻译必须单独可读——读者不需要回头读原文就能理解；不出现超过 25 字的"的"字定语链、悬空代词和欧化被动句式；同一术语在译文、拆解和正文中的译法一致。
   - **读者图区（reader-figure 槽位）**：用户会为自己觉得不错的工作绘制总览/结构图，并希望放进精读页首屏。处理规则：图放在 hero（首屏）末尾的 `<figure class="reader-figure">` 槽位——处于正常文档流，绝不用 absolute/overlay 定位，因此不会遮挡其他元素；尺寸自适应：`img { max-width: 100%; max-height: 52vh; height: auto; object-fit: contain; }`，移动端 max-height 降到约 46vh；figcaption 标注"读者供图 + 日期 + 非论文原图"。原始文件存页面工作区 `reader-figures/`，页面内嵌优化后的 WebP data URI；没有用户供图时不渲染该槽位，也不留空占位。
   - Use KaTeX for all math. Inline math uses `\(...\)` or `$...$`; block math uses `$$...$$` or `\[...\]`.
   - Figure/table captions are evidence-local: captions may only claim what the displayed visual/table itself shows. Broader interpretation goes in a nearby callout.
   - When the paper has more figures than fit the main story, keep the main story concise and add a full Figure Gallery rather than dropping figures.
   - `One More Thing` is for bounded research insight, not unsupported extrapolation.
   - **Mandatory discussion-role close:** read `references/other-discussion-roles.md` and execute its rendering contract. The `Other Discussion Roles / 其他讨论角色` section is mandatory, is the final substantive section, and may be followed only by `Reference / Evidence`.
   - Include all seven roles, in this order: `Scientific Peer Reviewer`, `Archaeologist`, `Academic Researcher`, `Industry Practitioner`, `Hacker`, `Private Investigator`, `Social Impact Assessor`.
   - Keep the template's visible source line above the roles: [MIT MAS.S60, Spring 2025, slide 26](https://mit-mi.github.io/how2ai-course/spring2025/schedule/lec1%20-%20introduction.pdf#page=26) and [Alec Jacobson & Colin Raffel, 2021](https://colinraffel.com/blog/role-playing-seminar.html). Attribution is not permission to redistribute the quoted prompts.
   - For every role, display the complete original English prompt verbatim, then provide a substantial Chinese response that performs every requested responsibility. Do not abbreviate the prompt, collapse roles, silently omit a role, or substitute a generic role summary.
   - Use the exact template markers `data-discussion-role="scientific-peer-reviewer|archaeologist|academic-researcher|industry-practitioner|hacker|private-investigator|social-impact-assessor"`; validation treats missing, duplicated, renamed, or prompt-drifted roles as failure.
   - The role responses are analysis, not theatre: bind claims to the focal paper or public evidence; mark unavailable evidence explicitly; never fabricate a newer citing paper, author history, implementation run, product fact, or impact claim.
   - Preserve the original `Private Investigator` prompt verbatim, but do not contact authors or any external person unless the user explicitly approves that side effect.

5. **Reference policy**
   - Public page: `Reference / Evidence` contains only public online links.
   - Do not include `/home/...`, `main.tex`, `sections/...`, `appendices/...`, private PDF paths, hidden prompts, unpublished logs, or private run roots.
   - If no public source exists, say the page is private-only and do not publish.

6. **Validate**
   - Run `scripts/validate_paper_html.sh <index.html>` from this skill.
   - It checks: file exists, no placeholders, no local-path leaks in public mode, all seven discussion-role markers occur exactly once, each role’s complete verbatim source prompt is unchanged, KaTeX initializes, no `katex-error`, desktop screenshot, mobile screenshot, no mobile horizontal overflow.
   - Also run a figure coverage check: compare the discovered figure inventory (`tex_inventory` / source scan / PDF render list) with HTML `data-figure` basename markers. Completion requires all discovered figures either included or explicitly waived in `notes/figure-table-map.md`.

7. **Publish**
   - For a configured compatible blog, use the paper2html one-step publisher:
     `<paper2html-root>/scripts/publish_paper2html.sh <index.html> --to=<topic/series/slug> --source="<canonical-paper-URL>" --title="..." --description="..." --tags="..." --ship`
   - Use `--check` for import plus local validation without commit/push.
   - `--ship` runs: paper HTML validation, public evidence guard, import, Prettier formatting of touched research files, `format:check`, lint, build, commit, push, deploy-workflow watch, and remote URL verification.
   - The publisher calls the blog `pnpm research:publish` control script, so it stages only the touched research page files instead of unrelated worktree changes.
   - If a remote deploy check is not needed, pass `--no-watch` or `--no-remote-verify`.
   - Do not commit or push unless the user explicitly asks for git history updates.

8. **Completion**
   - After creating the HTML, present a completion summary and ask the user to choose next steps:
     - Validation result: report KaTeX check, overflow check, screenshot paths, and any warnings.
     - Grounding anchor status: report whether `notes/grounding-anchor.md` was written, revised during writing, or skipped (with reason). If the anchor was revised mid-writing, note that the anchor file—not silent drift—is the single source of truth.
     - In the closing response, mention the primary created file as Markdown inline code (e.g. `index.html`) so the DSH deliverables plugin renders it as a clickable link in the Web GUI.
     - Offer these follow-up actions (user picks zero or more):
       - **Open in browser**: start a local HTTP server and provide a URL so the user can open the HTML in their browser directly (especially important when the agent runs inside WSL and the browser is on the host).
       - **Publish**: run `publish_paper2html.sh --ship` to deploy to the configured compatible blog; requires `--to=` and the verified external paper URL via `--source=`. Only run with explicit publication approval, clean index, intended branch and no unrelated changes in the target.
       - **Zotero**: ingest the source paper into Zotero via `zotero-library-control`.
       - **Archive**: move the output workspace to long-term storage if not already in a project directory.
       - **Next paper**: if this is part of a reading series, ask for the next paper to process.
     - If the user says "stop here" or gives no follow-up, mark the task complete and write a `handoff-note` if the session may continue later.
   - The file delivery is a mid-point review gate, not the end.

## Template

- `assets/cheatsheet-template.html` is the fixed visual skeleton. Copy it into the output directory when starting a new page, then fill content and embed images.
- Keep the template simple. Do not turn paper pages into a marketing landing page.
