# Get started / 使用与环境适配

## 1. Conversation first

From the checkout root, ask a real question. Project-aware clients can load the root AGENTS.md and follow the catalog. Root `.agents/skills/` contains relative links for the original default research skills plus nine learning skills. The other research specialists and paper2html are available explicitly from `skills/` and the canonical paths in [the catalog](../CATALOG.md). On a Windows checkout where links are plain files, read the canonical path directly; do not guess that a skill was discovered.

No dependency installation, remote access, background process or model subscription is required for the instructions themselves. Client-specific tools and model access are your own. You do not have to enable all skills or follow stages.

## 2. Add a research project when needed

Create a directory under ResearchWorld/projects and describe the question, authoritative protocol, evidence and scope in your own AGENTS.md. The original project-specific data is not shipped. Read ResearchWorld/AGENTS.md. Keep results, current state and run receipts under the project’s own policy.

For professional tasks, read the relevant skill and reference first. Verify available tools, dependencies and permissions. Use a project-native launcher and evaluator rather than installing another pipeline. Do not silently replace omitted styles, datasets or services.

## 3. Build knowledge and judgment

Start with StudyArea/AGENTS.md and TOPICAL-INDEX.md. Keep your source notes local (StudyArea/notes/ or another approved home). Use Node.js for the preserved knowledge-map CLI:

```sh
cd StudyArea
node knowledge-map/knowledge-relations.mjs suggest --query="a topic"
```

No existing store is needed for a read-only suggestion. Register/link only after identifying the evidence. The store uses its original format and is ignored by Git. For a separate store set STUDYAREA_KNOWLEDGE_STORE. For public export, configure a separate compatible blog checkout using STUDYAREA_BLOG_ROOT; do not point the store inside that checkout.

ResearchWorld/core/taste/index.md supplies the original reasoning and case format; personal cases start empty. Follow the owner’s local storage permissions. Git ignore is not encryption and does not protect files already tracked.

## 4. Optional tools

Use ResearchWorld/core/capabilities.md as the portable registry. Write your own machines and paths in an ignored capabilities.local.md; do not add secrets. Examples that refer to <ResearchWorld-root>, <StudyArea-root> or <paper2html-root> require substitution using the actual checkout.

- [Reflect · 回忆卡](../tools/reflect/README.md): try single choice, multiple choice or free recall in a standalone offline page, or load the optional Pi extension with `pi -e ./tools/reflect` from the checkout root. Practice never requires the agent to wait for your reply.
- Research tools in projects/_shared/tools: check Python version, source requirements, dependencies and policy. External retrieval needs a network route and respected privacy limits.
- Remote experiment work: establish a host-specific policy, scheduler/launcher, resources and budget. Do not create a queue or watcher merely because one exists.
- Media: set MEDIA_REMOTE_HOST to an explicitly approved SSH alias, or supply --host. Provisioning is an explicit separate action. Optional CC_CONNECT_ROOT points to a compatible delivery bridge; ordinary native delivery is preferable.
- Paper2HTML: read the optional snapshot; local HTML is the default. PAPER2HTML_BLOG_ROOT is required for its optional compatible-blog publisher, which must not be assumed configured or authorized.
- LaTeX, plotting, presentation, poster and external-review helpers may need different tools, official venue templates, fonts, public sources or third-party services. Fetch from the verified official/upstream source if not bundled. Do not install automatically.
- Historical meta-optimization: opt in to the exact session scope (ARIS_APPROVED_SESSION_ROOT). No discovery of other historical roots by default. Inspect the data policy and tool before use. The preserved parsers are client-specific, not a universal telemetry collector.

## 5. Check a real behavior

Compare one task with and without a relevant skill (same question, data, model and resources); inspect meaningful differences, unexpected costs, and a boundary case. A better answer or more documents is not proof of human learning. Review proposed changes before applying them.
