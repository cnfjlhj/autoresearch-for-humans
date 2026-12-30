# ResearchWorld Projects Bridge

`<ResearchWorld-root>/projects` is the container for concrete
research projects.

This file is intentionally thin. It exists only to bridge the umbrella
`ResearchWorld` layer and the project-local execution layer.

## Role

```text
ResearchWorld
  = umbrella research workspace

ResearchWorld/projects
  = project container layer

ResearchWorld/projects/<project>
  = concrete execution root

ResearchWorld/projects/<domain>/<project>
  = concrete execution root grouped by research domain
```

## What To Keep In Scope

- Shared research skills live at:
  `<ResearchWorld-root>/projects/_shared/skills`
- Shared project-independent tooling lives at:
  `<ResearchWorld-root>/projects/_shared/tools`
- Mutable work should happen inside the concrete target project, not in the
  `projects/` container directory itself.

## Execution Rule

When the user is working on a named project under `ResearchWorld/projects/...`,
including grouped paths such as `projects/autoformalization/...`:

```text
1. switch to that project root
2. read that project's AGENTS.md
3. follow the active project's declared source of truth (e.g. MASTER/CURRENT or native receipts); use .pipeline only where designated
4. treat sibling projects as out of scope unless explicitly requested
```

## Skill Rule

Use the layers below in this order:

```text
1. approved project-local Skills (Pi normally discovers .pi, .agents, then .codex compatibility paths; neutral skills/ as fallback)
2. ResearchWorld/projects/_shared/skills/*
3. user/home global skills
```

Changing shell directories does not reload Pi's prompt. Recheck the target project rules before acting; use a local Skill only in its declared scope.
