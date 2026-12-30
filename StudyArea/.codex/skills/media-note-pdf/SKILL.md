---
name: media-note-pdf
description: 把讲座、视频、播客或会议转录整理成有时间依据的中文讲义，按需制作 PDF。仅需摘要、字幕或互动问答时跳过。
---

# 从一场讲座到一份可查的讲义

先找到听众最想听懂的那次转折。比如讲者在白板上改了一个假设，后面的式子为什么就成立了？从原话或能定位的画面切入。已有生动的故事就沿用，没有也可以从一个具体问题开始。教学类比要标明，别为讲者编故事。

先读已有材料。原字幕足以支持讲解时无需重新转录。只有文字就明确缺哪些画面；无法取得的时段不补说话人、时间或情节。

先按读者要求选交付形式。只想听懂一段就直接解释，区分讲者原话、解释和不确定处。需要讲义时保留关键转折、时间和出处；下面的排版、编译和文件交付要求仅适用于 TeX/PDF 任务。

## Evidence Mode

Choose one mode before writing:

- **Video-first:** meaningful slides, code, diagrams, whiteboards, UI states, or demonstrations exist; use visually inspected source frames.
- **Audio-first:** podcast or audio-only source; preserve cover/metadata and never fabricate video frames.
- **Hybrid:** some source visuals plus official external material or explanatory redraws; label every figure type truthfully.
- **Transcript-only / Meeting-first:** source is ASR, SRT, transcript, or minutes; preserve questions, disagreements, examples, decisions, and uncertain terms.

For research meetings, include both `知识讲解` and `下一步研究/实验设计` when the evidence supports them.

## Platform Routing

For a YouTube URL, read [references/youtube.md](references/youtube.md) before acquisition. For a Bilibili URL or BV id, read [references/bilibili.md](references/bilibili.md). Check availability and authorization before using optional tools. Treat source links as private unless clearly public. Do not give third parties a link or recording without permission.

Podcasts, long audio, interviews, meetings, and transcript-only sources use this entrypoint directly.

## Acquisition and Execution Boundary

1. Collect title, speaker/host/channel, date, duration, chapters, cover, transcript/subtitles, source URL, and available visuals.
2. Preserve timestamps and page/segment boundaries; do not flatten evidence before figure and claim selection.
3. Prefer evidence in this order: provided/official transcript, platform/manual subtitles, trustworthy show notes, then ASR fallback.
4. Keep metadata, cover, timed transcript, selected figures, manifests, `.tex`, PDF, and small validation outputs in the work root when practical.

Heavy-media execution is strict:

```text
local: metadata, lightweight subtitle/storyboard probes, outlining, writing,
       LaTeX/PDF compilation, small validation, delivery
configured media compute host: full audio/video download, ASR/Whisper, OCR, ffmpeg processing,
      dense frame extraction and other long media computation
```

If the configured media compute host is unavailable, report the blocker. Use a different machine only when the user selects it for that task. Continue with the accessible transcript if it is sufficient. Use the bundled remote scripts when they fit the acquisition lane.

## Long-Source Coverage

For material longer than about 20 minutes or 300 timed entries, split by chapters or natural topic turns, otherwise by coherent 5--15 minute windows. Keep small overlaps where arguments cross boundaries.

Maintain a segment evidence record containing:

- time range and teaching goal
- concrete source events, claims, questions, and answers
- examples, anecdotes, formulas/code, objections, and caveats
- candidate frames or official materials with provenance
- uncertain names/terms and whether they need verification
- placement in the main note, close-reading layer, or raw appendix

Write `内容复原` before `学习解释`. Integrate segments into one narrative. Keep the connections between segments.

## Teaching and Writing Contract

- Write in Chinese unless the user requests another language.
- Preserve the speaker's reasoning order when it matters, but reorganize raw chronology into a coherent teaching path.
- Explain motivation and intuition before formalism. A useful section arc is `问题 -> 主张 -> 机制 -> 例子/证据 -> 小结`.
- Preserve host/questioner turns when they constrain or change the answer; omit greetings, sponsorship, platform logistics, filler banter, and routine sign-off.
- Distinguish `来源事实`, `外部核验`, and `解释性综合`. Mark ASR noise and unsupported external claims.
- Use `assets/notes-template.tex` for all handouts. Write content restoration and synthesis as flowing prose with bold lead-in titles; reserve `knowledgebox`, `importantbox`, and `warningbox` for real teaching signals.
- Include the original cover on the first page when available. Use the requested byline or leave it blank. Keep the speaker and the handout author distinct.
- When a formula matters, explain its purpose in plain Chinese, show display math, then define every symbol.
- Explain code's role before a `lstlisting` and give it a descriptive caption.
- Keep figures outside boxes. For a transcript without cover art, leave the cover path empty.
- For long sections, summarize the key inference in the learner's words. Close with what the evidence resolves and what remains open.
- Do not leave placeholder citations such as `[cite]` in the final `.tex`.

## Figures and Provenance

Every figure must say what it is and why it belongs. Valid types are source frame/crop, official external screenshot/slide, cover art, or explicitly labeled explanatory redraw/chart.

- Inspect candidate frames and crops visually with an available image viewer; OCR and nearby subtitles may locate a frame but cannot establish what it shows.
- Compare nearby candidates with contact sheets. Prefer the final fully revealed readable state for progressive slides, animations, whiteboards, and dashboards.
- Use neutral timestamp names before inspection; assign semantic names only after visual confirmation.
- Treat source screenshots and explanatory redraws as complementary: the first preserves evidence, the second clarifies mechanism. Include either or both based on their distinct roles, never mislabel one as the other.
- For audio-only material, never fabricate a source frame. Use cover art, official linked visuals, or a clearly labeled redraw only when it teaches.
- Put the concrete video-frame or audio-discussion interval on the same page as the figure when practical. Maintain a selected-frame/source manifest when frames are used.
- Prefer TikZ/PGFPlots or vector PDF for explanatory diagrams and charts. Do not add decorative graphics.

## Workspace Layout

A handout project lives under `StudyArea/handouts/` with this fixed shape:

```text
handouts/<theme>/<platform>-<topic>-<YYYYMMDD>/
├── source/             # raw media metadata, subtitles, transcript, cover
├── segments/           # timed segment evidence (when used)
├── figures/            # source frames, redraws, charts
├── _scripts/           # processing helpers (subtitle cleanup, etc.)
├── _build/             # LaTeX intermediate products (.aux/.log/.toc/.out/.fls)
├── _archive/           # older versions
├── lecture_notes.tex   # canonical handout source (this skill's product)
└── lecture_notes.pdf   # compiled deliverable
```

- For a PDF handout, keep the compatible names `lecture_notes.tex` and `lecture_notes.pdf` unless the user specifies a different target.
- Intermediate products go to `_build/`, never the project root; processing scripts go to `_scripts/`.
- Project directory name follows `<platform>-<topic>-<YYYYMMDD>`. Platforms: `bilibili` / `youtube` / `xyzfm` (小宇宙) / `podcast`, or a speaker/course name (`jeff-clune`, `liyi`, `lee-hung-yi`). The date is mandatory.
- Link a reusable handout in a local `TOPICAL-INDEX.md` only if authorized. Do not infer permission to write or publish from reading access.
- Legacy `handouts/<slug>` paths may be compatibility symlinks. Create new projects at the themed canonical path; inventory scans must not follow aliases and count a project twice. Existing projects with older output filenames remain readable and need not be renamed for a new task.

## Verification and Delivery

Before claiming completion, verify:

- source coverage and the evidence boundary are visible
- any opening example is tied to technical content and labeled accurately
- the `.tex` is complete from `\documentclass` through `\end{document}` and derives from the selected template
- cover, figures, captions, and time provenance are correct
- the final synthesis addresses the original learning question
- direct LaTeX compilation succeeds; use `scripts/render_pdf.sh` when appropriate
- `pdfinfo` and `pdf-verify` pass when available, and representative rendered pages are visually inspected for clipping, overflow, blank pages, and unreadable figures

Return the PDF in the current conversation if supported, or give its verified workspace path. Never send it to an external service unless requested. Also retain the `.tex`, cover, referenced figures, timed transcript/SRT when created, manifests, and local artifact path. A local file or successful compile is not a delivery receipt.

## Resources

- `references/youtube.md`: YouTube-only acquisition and storyboard rules
- `references/bilibili.md`: Bilibili URL, 分P, subtitle, login, and storyboard rules
- `assets/notes-template.tex`: canonical handout template (knowledgebox / importantbox / warningbox)
- `scripts/render_pdf.sh`: XeLaTeX build helper
- `scripts/provision_3070_media.sh`: idempotent the configured media compute host media-workbench provisioner
- `scripts/remote_faster_whisper_asr.sh`: strict the configured media compute host GPU ASR lane
- `scripts/remote_faster_whisper_runner.py`: remote ASR runner and receipt metadata
- `scripts/feiyudo_subtitle_extract.mjs`: subtitle acquisition helper
- `scripts/send_cc_connect_artifact.sh`: compatibility delivery wrapper when CC Connect is the active interface
