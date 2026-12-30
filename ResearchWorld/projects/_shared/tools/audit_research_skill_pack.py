#!/usr/bin/env python3
"""Audit a ResearchWorld-style shared research skill pack.

This script is intentionally narrower than a generic skill inventory audit.
It verifies three layers separately:

1. canonical shared pack health under `projects/_shared/skills`
2. runtime root health under `.codex/skills` and root `skills/`
3. same-name shadow overrides in a live project root

Use it after broad inventory counting, not instead of it.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


IGNORE_DIRS = {"_archive", "shared-references", "state"}
LEGACY_PATTERNS = {
    "legacy_inno": re.compile(r"\binno-[a-z0-9-]+\b"),
    "legacy_viewerleaf": re.compile(r"\.viewerleaf\b"),
    "legacy_claude_skill_root": re.compile(r"~/.claude/skills/"),
    "legacy_codex_skill_root": re.compile(r"~/.codex/skills/"),
    "old_openworld": re.compile(r"\bopenworld\b", re.IGNORECASE),
}
LOCAL_RESOURCE_PATTERN = re.compile(
    r"(?<![A-Za-z0-9_./-])"
    r"((?:assets|references|templates|scripts)/[A-Za-z0-9._/-]+\.(?:md|txt|csv|json|ya?ml|tex|cls|sty|bst|py|sh|mjs|js))"
)
SHARED_TOOL_PATTERN = re.compile(r"projects/_shared/tools/([A-Za-z0-9._/-]+)")


def resolve_researchworld_root(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    here = Path(__file__).resolve()
    return here.parents[3]


def iter_shared_skills(shared_dir: Path):
    for path in sorted(shared_dir.iterdir()):
        if path.is_dir() and path.name not in IGNORE_DIRS:
            yield path


def realpath_or_none(path: Path) -> Path | None:
    if not path.exists() and not path.is_symlink():
        return None
    try:
        return path.resolve()
    except FileNotFoundError:
        return None


def audit_runtime_root(shared_dir: Path, runtime_root: Path):
    report = {
        "path": str(runtime_root),
        "missing_skills": [],
        "shadow_overrides": [],
    }
    for skill_dir in iter_shared_skills(shared_dir):
        runtime_skill = runtime_root / skill_dir.name
        resolved = realpath_or_none(runtime_skill)
        if resolved is None or not (runtime_skill / "SKILL.md").exists():
            report["missing_skills"].append(skill_dir.name)
            continue
        if resolved != skill_dir.resolve():
            report["shadow_overrides"].append(skill_dir.name)
    return report


def audit_shared_skill(shared_root: Path, tool_root: Path, skill_dir: Path):
    skill_md = skill_dir / "SKILL.md"
    report = {
        "skill": skill_dir.name,
        "issues": [],
        "flags": [],
        "local_resource_gaps": [],
        "shared_tool_gaps": [],
    }
    if not skill_md.exists():
        report["issues"].append("missing_SKILL_md")
        return report

    text = skill_md.read_text(errors="replace")
    for label, pattern in LEGACY_PATTERNS.items():
        if pattern.search(text):
            report["flags"].append(label)

    local_resources = sorted(set(match.group(1).rstrip(".,)") for match in LOCAL_RESOURCE_PATTERN.finditer(text)))
    for relpath in local_resources:
        if not (skill_dir / relpath).exists():
            report["local_resource_gaps"].append(relpath)

    shared_tools = sorted(set(match.group(1).rstrip(".,)") for match in SHARED_TOOL_PATTERN.finditer(text)))
    for relpath in shared_tools:
        if not (tool_root / relpath).exists():
            report["shared_tool_gaps"].append(relpath)

    return report


def summarize_pack(shared_reports, runtime_reports):
    summary = {
        "shared_skill_count": len(shared_reports),
        "shared_fail_count": 0,
        "shared_flag_count": 0,
        "runtime_missing_count": 0,
        "shadow_override_count": 0,
    }
    for report in shared_reports:
        if report["issues"] or report["flags"] or report["local_resource_gaps"] or report["shared_tool_gaps"]:
            summary["shared_fail_count"] += 1
        summary["shared_flag_count"] += len(report["flags"])
    for report in runtime_reports:
        summary["runtime_missing_count"] += len(report["missing_skills"])
        summary["shadow_override_count"] += len(report["shadow_overrides"])
    return summary


def build_report(researchworld_root: Path, project_root: Path | None):
    shared_dir = researchworld_root / "projects" / "_shared" / "skills"
    tool_root = researchworld_root / "projects" / "_shared" / "tools"

    shared_reports = [
        audit_shared_skill(shared_dir, tool_root, skill_dir)
        for skill_dir in iter_shared_skills(shared_dir)
    ]

    runtime_reports = [
        {
            "label": "researchworld_codex",
            **audit_runtime_root(shared_dir, researchworld_root / ".codex" / "skills"),
        },
        {
            "label": "researchworld_public",
            **audit_runtime_root(shared_dir, researchworld_root / "skills"),
        },
    ]

    if project_root:
        runtime_reports.extend(
            [
                {
                    "label": "project_codex",
                    **audit_runtime_root(shared_dir, project_root / ".codex" / "skills"),
                },
                {
                    "label": "project_public",
                    **audit_runtime_root(shared_dir, project_root / "skills"),
                },
            ]
        )

    return {
        "researchworld_root": str(researchworld_root),
        "project_root": str(project_root) if project_root else None,
        "summary": summarize_pack(shared_reports, runtime_reports),
        "shared_pack": shared_reports,
        "runtime_roots": runtime_reports,
    }


def render_text(report):
    lines = [
        f"researchworld_root={report['researchworld_root']}",
        f"project_root={report['project_root'] or '-'}",
    ]
    for key, value in sorted(report["summary"].items()):
        lines.append(f"{key}={value}")

    flagged = [
        item for item in report["shared_pack"]
        if item["issues"] or item["flags"] or item["local_resource_gaps"] or item["shared_tool_gaps"]
    ]
    if flagged:
        lines.append("")
        lines.append("[shared_pack_failures]")
        for item in flagged:
            lines.append(f"- {item['skill']}")
            if item["issues"]:
                lines.append(f"  issues={','.join(item['issues'])}")
            if item["flags"]:
                lines.append(f"  flags={','.join(item['flags'])}")
            if item["local_resource_gaps"]:
                lines.append(f"  local_resource_gaps={','.join(item['local_resource_gaps'])}")
            if item["shared_tool_gaps"]:
                lines.append(f"  shared_tool_gaps={','.join(item['shared_tool_gaps'])}")

    shadowed = [root for root in report["runtime_roots"] if root["missing_skills"] or root["shadow_overrides"]]
    if shadowed:
        lines.append("")
        lines.append("[runtime_root_findings]")
        for root in shadowed:
            lines.append(f"- {root['label']} ({root['path']})")
            if root["missing_skills"]:
                lines.append(f"  missing={','.join(root['missing_skills'])}")
            if root["shadow_overrides"]:
                lines.append(f"  shadow_overrides={','.join(root['shadow_overrides'])}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--researchworld-root",
        help="Path to the ResearchWorld repo root. Defaults to the script's own repo.",
    )
    parser.add_argument(
        "--project-root",
        help="Optional live project root to audit in addition to the umbrella repo root.",
    )
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args()

    researchworld_root = resolve_researchworld_root(args.researchworld_root)
    project_root = Path(args.project_root).resolve() if args.project_root else None
    report = build_report(researchworld_root, project_root)

    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_text(report))


if __name__ == "__main__":
    main()
