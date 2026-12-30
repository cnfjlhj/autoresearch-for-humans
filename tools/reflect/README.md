# Reflect · 回忆卡

**先读完整回答，再决定要不要练习。** Reflect 不会弹出必须回答的问题。比如，两个分类器在同一批 100 道题里都答对了 80 道，它们的错题可能完全不同吗？先想想，再看选项，最后对照事先写好的解释和依据。

**Read the full answer first. Practice is optional.** If two classifiers each get 80 of the same 100 questions right, could their mistakes be completely different? Try explaining why before you look at the choices. Compare your reasoning with a reference prepared before you answered.

## 直接试用 · Try it offline

下载 [play.html](play.html)，用浏览器打开本地文件。三个中文示例分别是单选、多选和自由回忆。可以只写理由、切换题目、稍后再答，或直接看解释。不需要 Pi、服务器或模型。

Download [play.html](play.html) and open the saved file in a browser, not GitHub's source viewer. The three examples are in Chinese. You can write first, reveal choices, revise your selection, pause or skip to the explanation. No Pi, server or model is needed.

## Pi 扩展 · Optional Pi extension

确认信任本目录代码后，从仓库根目录运行。`-e` 只为这次启动加载扩展，无须全局安装。以下用法在 Pi 1.12.0、Node.js 24 上验证。

Review the code before loading it. From the checkout root, start Pi with the extension for this invocation only. Tested with Pi 1.12.0 and Node.js 24.

```sh
pi -e ./tools/reflect
```

在 Pi 中输入 `/reflect demo`，从列表中复制一条 `/reflect ID` 命令打开题目。`ID` 是卡片实际编号，不是要照打的文字。

In Pi, type `/reflect demo`, then copy a `/reflect ID` command from the list. Replace `ID` below with the actual card identifier.

| 命令 / Command | 用途 / Action |
| --- | --- |
| `/reflect` | 列出本次可用卡片 / List available cards |
| `/reflect ID` | 看题和选项 / View question and choices |
| `/reflect ID 2` or `/reflect ID 1,3` | 按编号核对单选或多选 / Compare one or more choices, numbered from 1 |
| `/reflect ID text 我的解释` | 写完后看参考，自行核对 / Write your explanation, then compare it yourself |
| `/reflect ID hint` or `/reflect ID reveal` | 看提示或直接看参考 / Get a hint if provided, or reveal the reference |
| `/reflect ID export` | 导出单张离线卡到临时目录，手动打开 / Export one offline HTML card to a temporary directory and open it yourself |
| `/reflect ID dismiss` | 移除这张卡 / Dismiss this card |
| `/reflect off` or `/reflect on` | 关闭并清空卡片，或重新开启 / Mute and clear cards, or re-enable them |

要用自己的问题试，可以这样问：**“请解释为什么比较两个方案不能只看成功总数。给出完整答案，并用 `reflect` 留一道换了场景的多选题，不要等我答。”**

For a new card, try: **“Explain why the number of successes alone can mislead. Give me the full answer and use `reflect` to leave a multiple-choice question in a different setting. Don't wait for me.”**

## 边界 · What to expect

- `reflect` 是由模型选择调用的工具，不是每轮自动出题。工具先收下问题、参考和依据，主回答正常结束后才提示。单独调用工具可能多一次模型往返；有效的 `/reflect` 答题命令不发起模型核对。Pi 提供文字命令；可点击选项在 HTML 页面中，不要求 HAPI 或特定网页客户端。
- The model decides whether to propose a card. The tool returns immediately and notifies you only after a completed answer. Proposing a card can add a model round trip. Answering via a recognized `/reflect` command does not call a grader. Pi uses text commands; clickable controls are in the HTML page. RPC clients must support extension commands and notifications.
- 选择题只比较选项，参考也可能有误；文字不自动评分。卡片列表只保留最近 20 张，切换会话或分支、重新加载、退出后不保留。HTML 页面不上传或持久保存作答，刷新会清空草稿。
- Choices are compared with a fallible key, not graded as proof of understanding. Free text is for self-checking. The in-memory list holds up to 20 cards and clears on session or branch changes, reload or exit. The HTML page does not send or persist answers; refreshing clears drafts.
- **隐私 / Privacy:** 题目、参考和依据属于普通模型工具调用记录；客户端也可能记录输入的命令。导出的 HTML 含参考答案，关闭页面不会删除文件。不要填入秘密。工具没有加载时，不要把私人答案作为聊天消息发送。 / Tool arguments, including the reference and evidence, are part of ordinary model and session history. Clients may log commands. Exported files contain the answer key and remain on disk after closing the page. Avoid secrets. If the extension isn't loaded, don't send private answers as chat messages.

## 验证 · Checks

```sh
# From the checkout root; no Pi needed
node --test tools/reflect/test/card.test.mjs

# Optional: point at a trusted local Pi SDK. Synthetic events, no model calls.
node tools/reflect/test/pi-smoke.mjs /absolute/path/to/pi-coding-agent/dist/index.js
```
