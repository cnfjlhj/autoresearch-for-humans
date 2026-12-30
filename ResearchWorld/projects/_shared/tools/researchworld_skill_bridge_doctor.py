#!/usr/bin/env python3
"""Audit and repair ResearchWorld local skill bridges.

The ResearchWorld shared pack lives at `projects/_shared/skills`, but agents are
usually launched from one of three places:

1. the ResearchWorld repo root
2. the `projects/` workspace layer
3. an independent project git root under `projects/`

The legacy inventory is read-only. To plan or create links, name one target
and one client root explicitly. An entrypoint inventory is not a client loader
or model invocation test.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


IGNORE_SKILL_DIRS = {"_archive", "shared-references", "state"}
REQUIRED_SHARED_TOOLS = {
    "capture_filter.py",
    "evidence_check.py",
    "provenance.py",
    "research_wiki.py",
    "run_state.py",
    "threat_scan.py",
    "watchdog.py",
}
DISCOVERY_EXCLUDED_DIRS = {
    ".cc-connect",
    ".git",
    ".venv",
    ".vibeskills",
    "__pycache__",
    "_library",
    "_shared",
    "artifacts",
    "baseline",
    "history",
    "migration",
    "node_modules",
    "outputs",
    "reference",
    "rendered",
    "research-history",
    "runs",
    "upstream",
    "vendor",
}


@dataclass
class BridgeAudit:
    label: str
    target_root: str
    exists: bool
    kind: str
    shared_skill_count: int
    codex_missing: list[str] = field(default_factory=list)
    codex_local_overrides: list[str] = field(default_factory=list)
    codex_mismatched_symlinks: list[str] = field(default_factory=list)
    mirror_missing: list[str] = field(default_factory=list)
    mirror_local_overrides: list[str] = field(default_factory=list)
    mirror_mismatched_symlinks: list[str] = field(default_factory=list)
    agent_bridge_status: str = "missing"
    tool_bridge_status: str = "missing"
    tool_bridge_missing_helpers: list[str] = field(default_factory=list)
    fix_attempted: bool = False
    fix_ok: bool | None = None
    fix_stdout: str = ""
    fix_stderr: str = ""

    @property
    def needs_fix(self) -> bool:
        return bool(
            self.codex_missing
            or self.codex_mismatched_symlinks
            or self.mirror_missing
            or self.mirror_mismatched_symlinks
            or self.agent_bridge_status in {"missing", "mismatched_symlink", "unexpected_path"}
            or self.tool_bridge_status == "missing"
            or self.tool_bridge_status == "incomplete_local_tools"
        )

    @property
    def has_blocker(self) -> bool:
        return bool(
            self.codex_mismatched_symlinks
            or self.mirror_mismatched_symlinks
            or self.agent_bridge_status in {"mismatched_symlink", "unexpected_path"}
            or self.tool_bridge_status in {"mismatched_symlink", "incomplete_local_tools", "unexpected_path"}
        )


def resolve_researchworld_root(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    return Path(__file__).resolve().parents[3]


def shared_skill_names(shared_skills_dir: Path) -> list[str]:
    return sorted(
        path.name
        for path in shared_skills_dir.iterdir()
        if path.is_dir() and path.name not in IGNORE_SKILL_DIRS and (path / "SKILL.md").is_file()
    )


def resolved(path: Path) -> Path | None:
    if not path.exists() and not path.is_symlink():
        return None
    try:
        return path.resolve()
    except FileNotFoundError:
        return None


def same_path(a: Path | None, b: Path) -> bool:
    return a is not None and a == b.resolve()


def classify_codex_entry(target_root: Path, shared_skills_dir: Path, skill: str) -> str:
    entry = target_root / ".codex" / "skills" / skill
    expected = shared_skills_dir / skill
    actual = resolved(entry)
    if actual is None or not (entry / "SKILL.md").exists():
        return "missing"
    if same_path(actual, expected):
        return "shared"
    if entry.is_symlink():
        return "mismatched_symlink"
    return "local_override"


def classify_mirror_entry(target_root: Path, skill: str) -> str:
    entry = target_root / "skills" / skill
    expected = target_root / ".codex" / "skills" / skill
    actual = resolved(entry)
    expected_actual = resolved(expected)
    if actual is None or not (entry / "SKILL.md").exists():
        return "missing"
    if expected_actual is not None and actual == expected_actual:
        return "shared"
    if entry.is_symlink():
        return "mismatched_symlink"
    return "local_override"


def classify_agent_bridge(target_root: Path) -> str:
    agent_skills = target_root / ".agents" / "skills"
    codex_skills = target_root / ".codex" / "skills"
    actual = resolved(agent_skills)
    expected = resolved(codex_skills)
    if actual is None:
        return "missing"
    if agent_skills.is_symlink():
        if expected is not None and actual == expected:
            return "linked_to_codex"
        return "mismatched_symlink"
    if agent_skills.is_dir():
        return "preserved_local_agents"
    return "unexpected_path"


def classify_tool_bridge(target_root: Path, shared_tools_dir: Path) -> tuple[str, list[str]]:
    tool_bridge = target_root / ".aris" / "tools"
    actual = resolved(tool_bridge)
    if actual is None:
        return "missing", sorted(REQUIRED_SHARED_TOOLS)
    if tool_bridge.is_symlink():
        if same_path(actual, shared_tools_dir):
            return "linked_to_shared", []
        return "mismatched_symlink", sorted(REQUIRED_SHARED_TOOLS)
    if tool_bridge.is_dir():
        missing = sorted(name for name in REQUIRED_SHARED_TOOLS if not (tool_bridge / name).is_file())
        if missing:
            return "incomplete_local_tools", missing
        return "preserved_local_tools", []
    return "unexpected_path", sorted(REQUIRED_SHARED_TOOLS)


def audit_target(
    label: str,
    kind: str,
    target_root: Path,
    shared_skills_dir: Path,
    shared_tools_dir: Path,
    skills: list[str],
) -> BridgeAudit:
    audit = BridgeAudit(
        label=label,
        target_root=str(target_root),
        exists=target_root.exists(),
        kind=kind,
        shared_skill_count=len(skills),
    )
    if not target_root.exists():
        return audit

    for skill in skills:
        codex_state = classify_codex_entry(target_root, shared_skills_dir, skill)
        if codex_state == "missing":
            audit.codex_missing.append(skill)
        elif codex_state == "local_override":
            audit.codex_local_overrides.append(skill)
        elif codex_state == "mismatched_symlink":
            audit.codex_mismatched_symlinks.append(skill)

        mirror_state = classify_mirror_entry(target_root, skill)
        if mirror_state == "missing":
            audit.mirror_missing.append(skill)
        elif mirror_state == "local_override":
            audit.mirror_local_overrides.append(skill)
        elif mirror_state == "mismatched_symlink":
            audit.mirror_mismatched_symlinks.append(skill)

    audit.agent_bridge_status = classify_agent_bridge(target_root)
    audit.tool_bridge_status, audit.tool_bridge_missing_helpers = classify_tool_bridge(
        target_root, shared_tools_dir
    )
    return audit


def git_toplevel(path: Path) -> Path | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--show-toplevel"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
    except subprocess.CalledProcessError:
        return None
    return Path(proc.stdout.strip()).resolve()


def discover_git_roots(projects_root: Path, researchworld_root: Path, max_depth: int) -> list[Path]:
    roots: set[Path] = set()
    base_depth = len(projects_root.parts)
    for current, dirs, files in os.walk(projects_root):
        current_path = Path(current)
        rel_depth = len(current_path.parts) - base_depth
        has_git_marker = ".git" in dirs or ".git" in files
        dirs[:] = [d for d in dirs if d not in DISCOVERY_EXCLUDED_DIRS]
        if rel_depth >= max_depth:
            dirs[:] = []
        if has_git_marker:
            root = git_toplevel(current_path)
            if root and root != researchworld_root and root.is_relative_to(projects_root):
                roots.add(root)
                dirs[:] = []
    return sorted(roots)


def build_targets(args: argparse.Namespace, researchworld_root: Path) -> list[tuple[str, str, Path]]:
    projects_root = Path(args.projects_root).expanduser().resolve() if args.projects_root else researchworld_root / "projects"
    targets: list[tuple[str, str, Path]] = []

    if args.include_researchworld_root:
        targets.append(("researchworld-root", "researchworld-root", researchworld_root))

    if not args.no_projects_root:
        targets.append(("projects-root", "projects-root", projects_root))

    if args.discover_git_roots:
        for root in discover_git_roots(projects_root, researchworld_root, args.max_depth):
            label = root.relative_to(researchworld_root).as_posix()
            targets.append((label, "independent-git-root", root))

    for raw_target in args.target:
        path = Path(raw_target).expanduser().resolve()
        label = path.name or str(path)
        targets.append((label, "explicit-target", path))

    seen: set[Path] = set()
    deduped: list[tuple[str, str, Path]] = []
    for label, kind, path in targets:
        if path not in seen:
            seen.add(path)
            deduped.append((label, kind, path))
    return deduped


CLIENT_ROOTS = {"codex": ".codex/skills", "agents": ".agents/skills",
                "claude": ".claude/skills", "neutral": "skills", "tools": ".aris/tools"}


def scoped_bridge(target: Path, client: str, shared_skills: Path, shared_tools: Path,
                  skills: list[str], *, fix: bool) -> dict:
    """Plan first; only create absent links in the selected real directory."""
    relative = Path(CLIENT_ROOTS[client])
    root = target / relative
    report = {"target_root": str(target), "client": client, "entrypoint": str(root),
              "missing": [], "preserved": {}, "linked": [], "blockers": {},
              "dangling_legacy": [], "created": []}
    if not target.is_dir():
        report["blockers"][str(target)] = "target must be an existing directory"
        return report
    for parent in reversed(relative.parents):
        candidate = target / parent
        if candidate.is_symlink() or (candidate.exists() and not candidate.is_dir()):
            report["blockers"][str(candidate)] = "refusing to traverse a non-directory or symlink parent"
            return report

    if client == "tools":
        entries = {root: shared_tools}
        if not shared_tools.is_dir():
            report["blockers"][str(shared_tools)] = "shared tools directory is missing"
            return report
    else:
        if root.exists() and not root.is_dir():
            report["blockers"][str(root)] = "entrypoint is not a directory"
            return report
        # Audit existing aliases, but never create entries through their destination.
        entries = {root / name: shared_skills / name for name in skills}
        if root.is_dir():
            known_names = set(shared_skill_names(shared_skills))
            report["dangling_legacy"] = sorted(
                p.name for p in root.iterdir()
                if p.name not in known_names and p.is_symlink() and not p.exists()
            )

    to_create = {}
    for entry, expected in entries.items():
        name = entry.name
        valid = entry.is_dir() and (
            all((entry / name).is_file() for name in REQUIRED_SHARED_TOOLS)
            if client == "tools" else (entry / "SKILL.md").is_file()
        )
        # Claude legacy commands share a slash name with skills. Do not add a
        # competing entry for a local command; the report distinguishes it from coverage.
        command = target / ".claude" / "commands" / f"{name}.md"
        if entry.is_symlink() and valid and entry.resolve() == expected.resolve():
            report["linked"].append(name)
        elif valid:
            report["preserved"][name] = "local_tools" if client == "tools" else "local_skill"
        elif entry.is_symlink() or entry.exists():
            report["blockers"][str(entry)] = "occupied path without a valid entry; left unchanged"
        elif client == "claude" and command.is_file():
            report["preserved"][name] = "local_command"
        else:
            report["missing"].append(name)
            to_create[entry] = expected

    if client != "tools" and root.is_symlink() and (to_create or not root.is_dir()):
        report["blockers"][str(root)] = "entrypoint is a symlink; select its local owner explicitly or review the alias separately"
    if fix and not report["blockers"]:
        for entry, expected in to_create.items():
            entry.parent.mkdir(parents=True, exist_ok=True)
            entry.symlink_to(os.path.relpath(expected, entry.parent), target_is_directory=True)
            report["created"].append(entry.name)
            report["linked"].append(entry.name)
            report["missing"].remove(entry.name)
    return report


def render_text(audits: list[BridgeAudit]) -> str:
    lines: list[str] = []
    for audit in audits:
        status = "ok"
        if audit.has_blocker:
            status = "blocked"
        elif audit.needs_fix:
            status = "needs-fix"
        if audit.fix_attempted:
            status = "fixed" if audit.fix_ok else "fix-failed"

        lines.append(f"[{status}] {audit.label}")
        lines.append(f"  kind={audit.kind}")
        lines.append(f"  target_root={audit.target_root}")
        lines.append(f"  shared_skill_count={audit.shared_skill_count}")
        lines.append(f"  codex_missing={len(audit.codex_missing)}")
        lines.append(f"  codex_local_overrides={len(audit.codex_local_overrides)}")
        lines.append(f"  codex_mismatched_symlinks={len(audit.codex_mismatched_symlinks)}")
        lines.append(f"  mirror_missing={len(audit.mirror_missing)}")
        lines.append(f"  mirror_local_overrides={len(audit.mirror_local_overrides)}")
        lines.append(f"  mirror_mismatched_symlinks={len(audit.mirror_mismatched_symlinks)}")
        lines.append(f"  agent_bridge_status={audit.agent_bridge_status}")
        lines.append(f"  tool_bridge_status={audit.tool_bridge_status}")
        if audit.tool_bridge_missing_helpers:
            lines.append(
                f"  tool_bridge_missing_helpers={','.join(audit.tool_bridge_missing_helpers)}"
            )
        if audit.codex_missing:
            lines.append(f"  codex_missing_names={','.join(audit.codex_missing[:20])}")
        if audit.codex_local_overrides:
            lines.append(f"  codex_local_override_names={','.join(audit.codex_local_overrides[:20])}")
        if audit.fix_stdout:
            for line in audit.fix_stdout.splitlines():
                lines.append(f"  fix_stdout: {line}")
        if audit.fix_stderr:
            for line in audit.fix_stderr.splitlines():
                lines.append(f"  fix_stderr: {line}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--researchworld-root", help="ResearchWorld repo root. Defaults to this script's repo.")
    parser.add_argument("--projects-root", help="Projects workspace root. Defaults to <ResearchWorld>/projects.")
    parser.add_argument("--target", action="append", default=[], help="Additional explicit target root to audit/fix.")
    parser.add_argument("--max-depth", type=int, default=4, help="Max depth under projects root when --discover-git-roots is enabled.")
    parser.add_argument(
        "--discover-git-roots",
        action="store_true",
        help=(
            "Opt in to nested independent Git-root discovery. Reference, vendor, "
            "upstream, artifact, migration, rendered, and history trees remain excluded."
        ),
    )
    parser.add_argument("--include-researchworld-root", action="store_true", help="Also audit the ResearchWorld repo root.")
    parser.add_argument("--no-projects-root", action="store_true", help="Do not include the projects workspace root in the legacy audit.")
    parser.add_argument("--client", choices=CLIENT_ROOTS, help="Inspect only this entrypoint at one explicit --target.")
    parser.add_argument("--skill", action="append", default=[], help="Limit a client plan to the named shared Skill (repeatable).")
    parser.add_argument("--fix", action="store_true", help="Create only missing links at one explicit --target and --client.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero when any target still needs repair or is blocked.")
    args = parser.parse_args()

    if args.fix and not args.client:
        parser.error("--fix requires --client and one explicit --target")
    if args.skill and (not args.client or args.client == "tools"):
        parser.error("--skill requires a Skill client root")
    if args.client and (len(args.target) != 1 or args.include_researchworld_root
                        or args.discover_git_roots or args.projects_root):
        parser.error("--client requires one explicit --target, without root/discovery options")

    researchworld_root = resolve_researchworld_root(args.researchworld_root)
    shared_skills_dir = researchworld_root / "projects" / "_shared" / "skills"
    shared_tools_dir = researchworld_root / "projects" / "_shared" / "tools"

    if not shared_skills_dir.is_dir():
        print(f"ERROR: shared skills dir not found: {shared_skills_dir}", file=sys.stderr)
        return 2
    skills = shared_skill_names(shared_skills_dir)
    if args.client:
        target = Path(args.target[0]).expanduser().absolute()
        if args.fix and target != target.resolve():
            parser.error("use the canonical target path (no symlink ancestors or '..')")
        if unknown := set(args.skill) - set(skills):
            parser.error(f"unknown shared Skill: {', '.join(sorted(unknown))}")
        try:
            report = scoped_bridge(target, args.client, shared_skills_dir, shared_tools_dir,
                                   sorted(set(args.skill)) if args.skill else skills, fix=args.fix)
        except (OSError, RuntimeError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        if args.as_json:
            print(json.dumps(report, indent=2, sort_keys=True))
        else:
            for key, value in report.items():
                print(f"{key}={value}")
        return int(bool(report["blockers"] or (args.strict and report["missing"])))

    targets = build_targets(args, researchworld_root)
    audits = [
        audit_target(label, kind, path, shared_skills_dir, shared_tools_dir, skills)
        for label, kind, path in targets
    ]


    if args.as_json:
        print(json.dumps([asdict(audit) for audit in audits], indent=2, sort_keys=True))
    else:
        print(render_text(audits))

    if args.strict and any(audit.needs_fix or audit.has_blocker for audit in audits):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
