# Sources and licenses

The root [MIT license](LICENSE) covers the maintainers’ original contributions only. Third-party works retain their own terms. When sharing a skill separately, include the corresponding license texts, attribution and modification notices, even if those files live outside its directory. The `skills/` and `.agents/skills/` links do not change those terms.

## ResearchWorld

Paths below are relative to [ResearchWorld/projects/_shared](ResearchWorld/projects/_shared/). Linked upstream revisions are reference points for attribution, not guarantees that local files are identical.

| Source | Material and adaptations | Terms |
| --- | --- | --- |
| [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/26b95cfa0d8747078e9e43b42e20952709e561b8) | Shared skills, workflows and supporting tools, adapted for ResearchWorld. Additional upstream notices still apply. | [MIT · wanshuiyin](ResearchWorld/projects/_shared/skills/ARIS-UPSTREAM-LICENSE.txt) |
| [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills/tree/1789695887b62e2a04226e26ff5e127ec6212625) | References in literature survey, experiment planning, writing, submission checks and integrity review. | [MIT · Chaoyue Li](ResearchWorld/projects/_shared/skills/research-survey/references/CCFA-LICENSE.txt) |
| [Posterly](https://github.com/Chenruishuo/posterly/tree/ed6d445b8a938b73cf48a9725d7b29dfacd29930) | `skills/paper-poster-html`: historical import via ARIS, including adapted templates and renderer. See [version and changes](ResearchWorld/projects/_shared/skills/paper-poster-html/NOTICE.md). | [Historical MIT · Ruishuo Chen](ResearchWorld/projects/_shared/skills/paper-poster-html/LICENSES/posterly-MIT.txt) |
| [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills/blob/cf1d86a151032053f89089b79f24642240b754cb/skills/statistical-analysis/SKILL.md) | `skills/statistical-analysis`: adapted selection and reporting guidance for the local scientific Python workflow. | [MIT · K-Dense Inc.](LICENSES/K-Dense-MIT.txt) |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent/tree/d4e38ee18016ef4c339ec817c30ee9499d5adc97) | Adapted patterns and review guidance in `skills/shared-references/` (injection hygiene, capture anti-patterns and evidence checks); related tools include `threat_scan.py`, `evidence_check.py` and `provenance.py` under `tools/`. | [MIT · Nous Research](LICENSES/Hermes-MIT.txt) |
| Anthropic’s Claude Science skills, as documented by [AcademicForge](https://github.com/HughYau/AcademicForge/blob/194710623e2e8d4824971b3945839c173c2fc2b1/ATTRIBUTIONS.md#L146-L153) | `literature-review` → `skills/shared-references/citation-discipline.md` (ARIS evidence trail); `compute-env-setup` → `skills/shared-references/compute-env-contract.md` (portable environment checks); `skill-creator` → `tools/meta_opt/trigger_eval.py` (CLI-based evaluation). | [Apache License 2.0](LICENSES/Apache-2.0.txt) |

The integrity workflow references Anti-Autoresearch as a separate tool; the vendor directory is not shipped here. Obtain external tools, datasets, images and conference templates from their authorized sources. A reference to a tool is not a license to redistribute it.

## StudyArea

- The `subtitle-refine` and `tensor-formula-viz` skills are adaptations of [wdkns/wdkns-skills](https://github.com/wdkns/wdkns-skills/tree/22bcf90e53d2126aabe43181ab7503bf684318ed) under [GPLv3](StudyArea/.codex/skills/GPL-3.0.txt). See their individual notices and the [StudyArea source notes](StudyArea/.codex/skills/SOURCES.md).
- The `media-note-pdf` handout layout was rewritten on 2026-12-30 around the previous file interface. The [template history](StudyArea/.codex/skills/SOURCES.md#讲义模板的沿革) credits wdkns’s earlier GPLv3 designs. No upstream work is relicensed here.
- The upstream `knowledge-absorber` collector and dependency list are not included.
- The seven `paper2html` role prompts are quoted from [MIT MAS.S60, Spring 2025, slide 26](https://mit-mi.github.io/how2ai-course/spring2025/schedule/lec1%20-%20introduction.pdf#page=26). See also Alec Jacobson and Colin Raffel, [*Role-Playing Paper-Reading Seminars*](https://colinraffel.com/blog/role-playing-seminar.html), 2021. The [course repository](https://github.com/MIT-MI/how2ai-course/tree/d077f6d0cd3d99ea37592b78f141255326f1f412) [MIT license](LICENSES/MIT-MI.txt) does not establish the rights to underlying third-party quotations.

## Redistribution limits

Attribution is not permission. Rights to redistribute the supplied Guided Learning prompt, the quoted discussion prompts and template assets in `paper2html`, and some earlier StudyArea material remain unconfirmed. Before redistributing these materials, obtain permission, establish another applicable basis or exclude them. Check generated HTML as well: it reproduces the role prompts. When preparing a public repository, review the history and other branches, not just the latest files.
