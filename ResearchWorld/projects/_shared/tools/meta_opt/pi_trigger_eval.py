#!/usr/bin/env python3
"""Measure Pi skill-trigger opportunities from historical sessions without logging prompts.

Rules are deterministic candidate detectors, not semantic ground truth.  Raw user
text is read only in memory.  Reports contain hashed session references, turn
numbers, matched rule ids, and observed skill reads; they never contain prompts.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pi_session_ingest import (
    DEFAULT_SESSION_ROOTS,
    SCHEMA_VERSION,
    _atomic_json,
    _cwd_in_workspace,
    _file_mentions_scope,
    _json_text,
    _relative_scope,
    _result_failed,
    _session_kind,
    _skill_from_args,
    _user_skill_input,
    _stable_id,
    _timestamp,
    _tool_args,
    _tool_name,
    collect_candidates,
    collect_subagent_terminals,
    discover_skills,
)

_CONTEXT_BLOCKS = re.compile(
    r"<(?:session-history|session-history-since|project-memory|ctx-search-hint|"
    r"memory-updates|new-compartments|new-memories)[^>]*>.*?</(?:session-history|"
    r"session-history-since|project-memory|ctx-search-hint|memory-updates|"
    r"new-compartments|new-memories)>",
    re.I | re.S,
)
_HTML_COMMENTS = re.compile(r"<!--.*?-->", re.S)
_INFRA_TERMINAL_CAUSES = {"timeout", "provider", "rate-limit"}
_UNATTRIBUTED_CAUSES = {None, "unknown", "failed-other"}


def interaction_hint(text: str) -> str:
    """Describe a possible user goal, never action authority or a mandatory workflow."""
    if re.search(r'试一试|先试|试试|试一下|先跑个|小样|最小验证|快速验证|quick probe|sanity check', text, re.I):
        return 'quick-probe'
    if re.search(r'好奇|弄明白|没看懂|没想通|怎么理解|为什么|背后|直觉|what if', text, re.I):
        return 'understanding'
    return 'unspecified'


def _intent_text(content: Any) -> str:
    """Return bounded, context-stripped user text for transient matching only."""
    # Strip injected context before sampling. Keep the final request as well as
    # the opening, without letting a regex join text across the omitted middle.
    text = _json_text(content, 1_048_576)  # same bound as _user_skill_input
    text = _CONTEXT_BLOCKS.sub(" ", text)
    text = _HTML_COMMENTS.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= 6000 else text[:2999] + "\n" + text[-3000:]


def _compile_rules(raw: dict[str, Any], selected: set[str]) -> dict[str, list[dict[str, Any]]]:
    source = raw.get("skills")
    if not isinstance(source, dict):
        raise ValueError("rules file must contain an object field named 'skills'")
    compiled: dict[str, list[dict[str, Any]]] = {}
    for skill, rules in source.items():
        if selected and skill not in selected:
            continue
        if not isinstance(rules, list):
            raise ValueError(f"rules for {skill!r} must be a list")
        out: list[dict[str, Any]] = []
        for index, rule in enumerate(rules):
            if not isinstance(rule, dict):
                raise ValueError(f"rule {skill}[{index}] must be an object")
            rule_id = str(rule.get("id", f"rule-{index + 1}"))
            out.append({
                "id": rule_id,
                "clause": rule.get("clause", False),
                "all": [re.compile(str(x), re.I) for x in rule.get("all", [])],
                "any": [re.compile(str(x), re.I) for x in rule.get("any", [])],
                "exclude": [re.compile(str(x), re.I) for x in rule.get("exclude", [])],
            })
        compiled[str(skill)] = out
    return compiled


def _matched_rule_ids(text: str, rules: list[dict[str, Any]]) -> list[str]:
    matched: list[str] = []
    windows = text.split("\n")
    for rule in rules:
        if not rule["all"] and not rule["any"]:
            continue
        # Opt in for action requests: a prohibition in a separate clause should
        # not veto a different positive request (or supply its missing object).
        parts = re.split(r"[，,。；;！？!?\n]+|但是|而是", text) if rule.get("clause") else windows
        for part in parts:
            if any(pattern.search(part) for pattern in rule["exclude"]):
                continue
            if not all(pattern.search(part) for pattern in rule["all"]):
                continue
            if rule["any"] and not any(pattern.search(part) for pattern in rule["any"]):
                continue
            matched.append(rule["id"])
            break
    return matched


def read_coverage(content: Any, location: str) -> str:
    """Compare returned bytes with the current entry, not installation dates or model claims."""
    if location == '<skill-tool>':
        return 'skill-tool'
    try:
        body = Path(location).read_text(encoding='utf-8').strip()
    except (OSError, UnicodeError):
        return 'unknown'
    text = re.sub(r'^[A-Za-z]{4}│', '', _json_text(content, 200_000), flags=re.M).strip()
    part = re.split(r'\n\s*\[(?:Showing lines|Showing first|Truncated)', text)[0].strip()
    if body and body == part:
        return 'full-current'
    if len(part) > 100 and part in body:
        return 'fragment-compatible'
    return 'unknown'


def _read_turns(candidate, workspace_root: Path, catalog, scope_needles: Sequence[bytes]):
    cwd = str(candidate.header.get("cwd", ""))
    if not _cwd_in_workspace(cwd, workspace_root) and not _file_mentions_scope(candidate.path, scope_needles):
        return None
    before = candidate.path.stat()
    current_turn = 0
    turns: dict[int, dict[str, Any]] = {}
    pending: dict[str, dict[str, Any]] = {}
    session_name = ""

    with candidate.path.open(encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            if obj.get("type") == "session_info":
                if isinstance(obj.get("name"), str):
                    session_name = obj["name"]
                continue
            if obj.get("type") != "message":
                continue
            message = obj.get("message") or {}
            if not isinstance(message, dict):
                continue
            role = message.get("role")
            if role == "user":
                current_turn += 1
                intent, explicit = _user_skill_input(message.get('content'), catalog, cwd)
                turns[current_turn] = {
                    'text': _intent_text(intent),
                    'skills': {explicit[0]} if explicit else set(),
                    'explicit': explicit[0] if explicit else None,
                    'reads': defaultdict(Counter),
                    "timestamp": _timestamp(obj, message),
                }
                continue
            if role == "assistant":
                content = message.get("content")
                if not isinstance(content, list):
                    continue
                for block in content:
                    if not isinstance(block, dict) or block.get("type") not in ("toolCall", "toolUse", "tool_use"):
                        continue
                    call_id = str(block.get("id", ""))
                    if not call_id:
                        continue
                    tool = _tool_name(block.get("name"))
                    args = _tool_args(block)
                    skill = _skill_from_args(args, catalog, cwd) if tool == "read" else None
                    if tool.lower() == "skill":
                        direct = args.get("skill")
                        if isinstance(direct, str) and direct in catalog:
                            skill = (direct, "<skill-tool>")
                    if skill:
                        pending[call_id] = {'turn': current_turn, 'skill': skill[0], 'location': skill[1]}
                continue
            if role != "toolResult":
                continue
            info = pending.pop(str(message.get("toolCallId", "")), None)
            if info is None:
                continue
            if _result_failed(message, _json_text(message.get("content"), 4096)):
                continue
            turn = turns.get(info["turn"])
            if turn is not None:
                turn["skills"].add(info["skill"])
                location = info['location']
                worktree = '/.git/subagents/' in location
                if worktree:
                    location = next((str(p) for p in catalog[info['skill']]
                                     if p.parts[-5:-2] == ('projects', '_shared', 'skills')
                                     and '/.git/subagents/' not in str(p)), '')
                coverage = read_coverage(message.get('content'), location)
                if worktree:
                    coverage = 'worktree-vs-shared:' + coverage
                turn['reads'][info['skill']][coverage] += 1

    after = candidate.path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        return {"unstable": True}
    return {
        "raw_session": candidate.session_id,
        "session": _stable_id(candidate.session_id),
        "kind": _session_kind(candidate.header, cwd, session_name),
        "cwd_scope": _relative_scope(cwd, workspace_root),
        "turns": turns,
    }


def _candidate_pairs(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    buckets: dict[tuple[str, str, str], dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for record in records:
        if record.get("terminal_cause") != "completed":
            continue
        for rule_id in record["rule_ids"]:
            buckets[(record["skill"], rule_id, record["session_kind"])][record["outcome"]].append(record)
    pairs: list[dict[str, Any]] = []
    for (skill, rule_id, kind), outcomes in sorted(buckets.items()):
        if not outcomes.get("trigger") or not outcomes.get("miss"):
            continue
        hit = sorted(outcomes["trigger"], key=lambda r: (r["timestamp"], r["session"], r["turn"]))[0]
        miss = sorted(outcomes["miss"], key=lambda r: (r["timestamp"], r["session"], r["turn"]))[0]
        pairs.append({
            "skill": skill,
            "rule_id": rule_id,
            "session_kind": kind,
            "trigger": {"session": hit["session"], "turn": hit["turn"]},
            "miss": {"session": miss["session"], "turn": miss["turn"]},
        })
    return pairs


def run_eval(
    session_roots: Sequence[Path],
    workspace_root: Path,
    skill_roots: Sequence[Path],
    rules_path: Path,
    output_path: Path,
    selected_skills: set[str] | None = None,
    include_external: bool = False,
) -> dict[str, Any]:
    workspace_root = workspace_root.resolve()
    skill_roots = [path.resolve() for path in skill_roots]
    catalog = discover_skills(skill_roots)
    raw_rules = json.loads(rules_path.read_text(encoding="utf-8"))
    rules = _compile_rules(raw_rules, selected_skills or set())
    unknown = sorted(set(rules) - set(catalog))
    if unknown:
        raise ValueError("rules reference skills absent from supplied catalogs: " + ", ".join(unknown))

    candidates, scan_stats = collect_candidates(session_roots)
    terminals, terminal_stats = collect_subagent_terminals(session_roots)
    needles = [str(workspace_root).encode("utf-8")]
    needles.extend(
        str(path).encode("utf-8")
        for path in skill_roots
        if _cwd_in_workspace(str(path), workspace_root)
    )
    records: list[dict[str, Any]] = []
    actual_turns: dict[str, int] = Counter()
    explicit_turns: Counter[str] = Counter()
    matched_actual_turns: dict[str, int] = Counter()
    relevant_sessions = 0
    hints: Counter[str] = Counter()
    reads: dict[str, Counter] = defaultdict(Counter)
    unstable = 0

    for candidate in candidates:
        if not include_external and not _cwd_in_workspace(str(candidate.header.get('cwd', '')), workspace_root):
            continue
        session = _read_turns(candidate, workspace_root, catalog, needles)
        if session is None:
            continue
        if session.get("unstable"):
            unstable += 1
            continue
        if not include_external and session.get("cwd_scope") == "<external-cwd>":
            continue
        relevant_sessions += 1
        terminal_cause = terminals.get(str(session.get("raw_session")), {}).get("subagent_terminal_cause")
        turns = session.get("turns")
        if not isinstance(turns, dict):
            continue
        prior: set[str] = set()
        for turn_number, turn in turns.items():
            seen_before = prior.copy()
            prior.update(turn['skills'])
            if turn.get('explicit'):
                explicit_turns[turn['explicit']] += 1
            actual_skills = sorted(turn["skills"])
            for actual in actual_skills:
                if actual in rules:
                    actual_turns[actual] += 1
                    reads[actual].update(turn['reads'][actual])
            matched_for_turn: set[str] = set()
            text = turn["text"]
            if not text:
                continue
            hints[interaction_hint(text)] += 1
            for skill, skill_rules in rules.items():
                rule_ids = _matched_rule_ids(text, skill_rules)
                if not rule_ids:
                    continue
                matched_for_turn.add(skill)
                if skill in turn["skills"]:
                    outcome = "trigger"
                elif set(actual_skills) & set(rules):
                    outcome = "overlap"
                else:
                    outcome = "miss"
                records.append({
                    "session": session["session"],
                    "turn": turn_number,
                    "timestamp": turn["timestamp"],
                    "session_kind": session["kind"],
                    "cwd_scope": session["cwd_scope"],
                    "terminal_cause": terminal_cause,
                    "skill": skill,
                    "rule_ids": rule_ids,
                    "outcome": outcome,
                    "actual_skills": actual_skills,
                    'seen_earlier_in_session': skill in seen_before,
                    'interaction_hint': interaction_hint(text),
                    'behavior_verdict': 'not_assessed',
                })
            for actual in set(actual_skills) & matched_for_turn:
                matched_actual_turns[actual] += 1

    by_skill: dict[str, Any] = {}
    for skill in sorted(rules):
        subset = [row for row in records if row["skill"] == skill]
        eligible = [row for row in subset if row.get("terminal_cause") == "completed"]
        outcomes = Counter(row["outcome"] for row in eligible)
        graded = outcomes["trigger"] + outcomes["miss"] + outcomes["overlap"]
        by_skill[skill] = {
            "candidate_opportunities": len(subset),
            'earlier_only_candidates': sum(row['seen_earlier_in_session'] and row['outcome'] != 'trigger'
                                           for row in subset),
            "quality_eligible_opportunities": graded,
            "infrastructure_terminated_candidates": sum(row.get("terminal_cause") in _INFRA_TERMINAL_CAUSES for row in subset),
            "unattributed_candidates": sum(row.get("terminal_cause") in _UNATTRIBUTED_CAUSES for row in subset),
            "excluded_candidates": len(subset) - len(eligible),
            "observed_triggers": sum(row["outcome"] == "trigger" for row in subset),
            "triggers": outcomes["trigger"],
            "misses": outcomes["miss"],
            "overlaps": outcomes["overlap"],
            "any_skill_coverage": round((outcomes["trigger"] + outcomes["overlap"]) / graded, 4) if graded else None,
            "direct_trigger_rate": round(outcomes["trigger"] / graded, 4) if graded else None,
            "actual_activation_turns": actual_turns[skill],
            'explicit_turns': explicit_turns[skill],
            'paired_read_coverage': dict(reads[skill]),
            "actual_activations_matched_by_rules": matched_actual_turns[skill],
            "unmatched_actual_activations": max(0, actual_turns[skill] - matched_actual_turns[skill]),
        }

    records.sort(key=lambda row: (row["timestamp"], row["session"], row["turn"], row["skill"]))
    report = {
        "schema": SCHEMA_VERSION,
        "method": "candidate matches and activations only; not authorization or behavioral evidence; no-read can be reuse or successful direct work; judge action and verification separately",
        'evaluated_skills': len(rules),
        'interaction_hints': dict(hints),
        "privacy": {
            "raw_prompts_persisted": False,
            "assistant_text_persisted": False,
            "tool_arguments_persisted": False,
            "tool_output_persisted": False,
        },
        "include_external": include_external,
        "relevant_sessions": relevant_sessions,
        "unstable_sessions_skipped": unstable,
        **terminal_stats,
        "skills": by_skill,
        "matched_pairs": _candidate_pairs(records),
        "records": records,
        **scan_stats,
    }
    _atomic_json(output_path, report)
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session-root", action="append", default=[], help="Pi session root; repeatable")
    parser.add_argument("--workspace-root", required=True)
    parser.add_argument("--skills-root", action="append", required=True, help="Skill-pack root; repeatable")
    parser.add_argument("--rules", required=True)
    parser.add_argument("--skills", default="", help="Comma-separated subset of rule skills")
    parser.add_argument("--include-external", action="store_true", help="Include sessions whose cwd is outside the workspace")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    selected = {value.strip() for value in args.skills.split(",") if value.strip()}
    roots = [Path(value).expanduser() for value in args.session_root] or list(DEFAULT_SESSION_ROOTS)
    report = run_eval(
        session_roots=roots,
        workspace_root=Path(args.workspace_root).expanduser(),
        skill_roots=[Path(value).expanduser() for value in args.skills_root],
        rules_path=Path(args.rules).expanduser(),
        output_path=Path(args.out).expanduser(),
        selected_skills=selected,
        include_external=args.include_external,
    )
    compact = {
        "relevant_sessions": report["relevant_sessions"],
        "unstable_sessions_skipped": report["unstable_sessions_skipped"],
        "matched_pairs": len(report["matched_pairs"]),
        "skills": report["skills"],
    }
    print(json.dumps(compact, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
