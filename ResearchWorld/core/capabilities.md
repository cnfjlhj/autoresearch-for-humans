# Capability Registry（能力与资源地图）

Reuse a known route before surveying the environment. Look up the task, follow the project's own instructions first, then check only the dependency that matters. A listing grants no permission. Keep this map private.

**What belongs here.** Save stable, reusable answers: *when to use it → preferred tool or command → smallest useful check → limitations or fallback*. Link to the owner rather than copying its manual. Keep live availability, credentials, transient failures and per-run state out. Verify live host, client and resource state before relying on them.

**Maintain during use, not on a schedule.** When a useful tool is missing, a command has gone stale, or a better route emerges, check the symptom and compare on a representative input within existing read-only permissions. Tell the researcher what happened, what would change, the evidence and trade-offs. Ask at the next natural point; don't block unrelated work or wait for a weekly review. No change without approval. Approval to edit a pointer is not approval to install, upgrade, remove or change defaults.

Before replacing a route, check its callers, unique capabilities and fallback role. If still useful or uncertain, keep it and explain when to choose each option. Age, low usage or a newer version alone never justify retirement. After approval, change only the agreed scope, rerun the check and report what was verified.

---

## Knowledge & Memory

| Knowledge type | Canonical location / configurable route |
| --- | --- |
| Objective world knowledge | [StudyArea](../../StudyArea/AGENTS.md), its local `TOPICAL-INDEX.md`, `knowledge-map/relations.jsonl` and `knowledge-map/knowledge-relations.mjs`. Use read-only `suggest` or `show` for associative recall. |
| Project-local truth | Each project's own AGENTS.md, protocol, run receipts, current records and optional research wiki. |
| Research taste | [core/taste/index.md](taste/index.md); personal cases grow locally with permission. |
| Reference discovery | [research-survey](../projects/_shared/skills/research-survey/SKILL.md), including available arXiv, OpenAlex, Semantic Scholar and citation helpers. |
| Skill improvement | [meta-optimize](../projects/_shared/skills/meta-optimize/SKILL.md); explicit scoped session roots only. |
| Learning materials | [StudyArea skills](../../StudyArea/.codex/skills/README.md); paper2html is an optional snapshot. |

## Local environment (fill in only what you actually use)

This map deliberately starts empty of hostnames, accounts, paths, access tokens and personal project names. A reader can use the conversation-only skills without a GPU or any service subscription.

- Local workspace / project roots: follow actual project instructions.
- Compute: register approved hosts, access method, capacity, scheduler, budget and artifact locations in a private local file such as `core/capabilities.local.md`. Use the existing compute contracts and project-native launcher; never infer access from a listing.
- Media: set `MEDIA_REMOTE_HOST` or provide `--host` when remote ASR is explicitly requested and authorized. No host is selected by default.
- Knowledge map: optional `STUDYAREA_KNOWLEDGE_STORE` overrides the local store. Set `STUDYAREA_BLOG_ROOT` only for a compatible independently authorized public projection.
- External review, paper sources and publishing: use your own approved account/tool and scope. Do not store credentials here.
- Optional Overleaf, visualization, LaTeX and review helpers keep their original contracts; inspect dependencies and upstream templates before using them.

See [setup](../../docs/SETUP.md). This is a starting map, not a prerequisite to conversation.
