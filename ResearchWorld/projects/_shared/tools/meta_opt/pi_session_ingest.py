#!/usr/bin/env python3
"""Derive privacy-preserving ARIS events from local Pi session JSONL.

Raw Pi sessions remain read-only.  The derived files intentionally exclude user
prompts, assistant prose/thinking, tool arguments, command lines, and tool output.
Only bounded metadata needed for harness-quality analysis is persisted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
DEFAULT_SESSION_ROOTS = (
    Path.home() / ".pi/agent/sessions",
    Path.home() / ".local/share/pi-agent-candidate/current/agent/sessions",
)

_CORRECTION_PATTERNS = {
    "negation": re.compile(
        r"(?:\b(?:no|wrong|incorrect|not what i|you missed|you didn't|you did not)\b|"
        r"不对|不是这个|你没(?:有)?|漏了|错了|并不是)", re.I
    ),
    "scope": re.compile(
        r"(?:\b(?:actually|instead|only|do not|don't|stop|wait)\b|"
        r"其实|改成|只要|不要|先停|等等|范围)", re.I
    ),
    "evidence": re.compile(
        r"(?:\b(?:verify|evidence|prove|did you run|why didn't you check)\b|"
        r"验证|证据|核对|为什么不查|有没有跑)", re.I
    ),
}

_VERIFY_PATTERNS = (
    ("test", re.compile(r"(?:^|[\s/])(?:pytest|unittest|cargo test|go test|npm test|bun test|pnpm test)(?:\s|$)", re.I)),
    ("static", re.compile(r"(?:git diff --check|bash -n|py_compile|compileall|shellcheck)", re.I)),
    ("lint", re.compile(r"(?:^|[\s/])(?:ruff|mypy|eslint|biome|tsc)(?:\s|$)", re.I)),
    ("build", re.compile(r"(?:^|[\s/])(?:make|cmake|cargo build|npm run build|bun run build|pnpm build)(?:\s|$)", re.I)),
    ("paper-compile", re.compile(r"(?:latexmk|pdflatex|xelatex|lualatex|tectonic)", re.I)),
    ("canary", re.compile(r"(?:get_commands|--mode\s+rpc|canary)", re.I)),
)

_ERROR_PATTERNS = (
    ("timeout", re.compile(r"timed?\s*out|timeout", re.I)),
    ("permission", re.compile(r"permission denied|not permitted|unauthori[sz]ed", re.I)),
    ("rate-limit", re.compile(r"rate.?limit|too many requests|\b429\b", re.I)),
    ("oom", re.compile(r"out of memory|\boom\b|cuda.*memory", re.I)),
    ("network", re.compile(r"connection refused|network is unreachable|dns|name resolution|http 5\d\d", re.I)),
    ("not-found", re.compile(r"command not found|no such file|module not found|modulenotfounderror", re.I)),
    ("stale-anchor", re.compile(r"stale.anchor|e_stale_anchor", re.I)),
    ("syntax", re.compile(r"syntaxerror|parse error|invalid syntax", re.I)),
    ("test-failure", re.compile(r"(?:tests? failed|assertionerror|failures?=)", re.I)),
)


@dataclass(frozen=True)
class SessionCandidate:
    session_id: str
    path: Path
    root_label: str
    root_index: int
    header: dict[str, Any]
    size: int
    mtime_ns: int


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _stable_id(value: str) -> str:
    return hashlib.sha256(("aris-pi-session-v1\0" + value).encode("utf-8")).hexdigest()[:20]



def _subagent_terminal_cause(status: str, error: str) -> str:
    normalized_status = status.strip().lower()
    normalized_error = error.strip().lower()
    if normalized_status == "completed" and not normalized_error:
        return "completed"
    if "timed out" in normalized_error or "timeout" in normalized_error:
        return "timeout"
    if "rate limit" in normalized_error or "too many requests" in normalized_error or "429" in normalized_error:
        return "rate-limit"
    if "no available provider" in normalized_error or "api error (503)" in normalized_error or "service unavailable" in normalized_error:
        return "provider"
    if "cancel" in normalized_error or normalized_status == "cancelled":
        return "cancelled"
    if normalized_status == "aborted":
        return "aborted"
    if normalized_status == "running":
        return "running"
    if normalized_status == "failed":
        return "failed-other"
    return normalized_status or "unknown"


def collect_subagent_terminals(session_roots: Sequence[Path]) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    """Index privacy-safe subagent terminal metadata by native Pi session id."""
    terminals: dict[str, dict[str, Any]] = {}
    scanned = 0
    invalid = 0
    tasks = 0
    duplicates = 0
    for root in session_roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*.subagents.json")):
            scanned += 1
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                invalid += 1
                continue
            if not isinstance(payload, list):
                invalid += 1
                continue
            for run in payload:
                if not isinstance(run, dict) or not isinstance(run.get("tasks"), list):
                    continue
                for task in run["tasks"]:
                    if not isinstance(task, dict):
                        continue
                    session_id = task.get("sessionId")
                    if not isinstance(session_id, str) or not session_id:
                        continue
                    tasks += 1
                    status = str(task.get("status") or "")
                    error = str(task.get("error") or "")
                    started_at = task.get("startedAt")
                    ended_at = task.get("endedAt")
                    runtime_seconds = None
                    if isinstance(started_at, (int, float)) and isinstance(ended_at, (int, float)):
                        runtime_seconds = round(max(0.0, float(ended_at) - float(started_at)) / 1000.0, 3)
                    timeout_match = re.search(r"timed out after\s+(\d+)ms", error, re.IGNORECASE)
                    record = {
                        "subagent_metadata_present": True,
                        "subagent_terminal_status": status or None,
                        "subagent_terminal_cause": _subagent_terminal_cause(status, error),
                        "subagent_runtime_seconds": runtime_seconds,
                        "subagent_timeout_ms": int(timeout_match.group(1)) if timeout_match else None,
                        "_ended_at": float(ended_at) if isinstance(ended_at, (int, float)) else -1.0,
                    }
                    previous = terminals.get(session_id)
                    if previous is not None:
                        duplicates += 1
                        if previous.get("_ended_at", -1.0) > record["_ended_at"]:
                            continue
                    terminals[session_id] = record
    for record in terminals.values():
        record.pop("_ended_at", None)
    return terminals, {
        "subagent_sidecars_scanned": scanned,
        "invalid_subagent_sidecars": invalid,
        "subagent_tasks_indexed": tasks,
        "duplicate_subagent_session_ids": duplicates,
    }

def _json_text(content: Any, limit: int = 4096) -> str:
    """Extract bounded text transiently; callers must never persist the result."""
    if isinstance(content, str):
        return content[:limit]
    if not isinstance(content, list):
        return ""
    chunks: list[str] = []
    total = 0
    for block in content:
        text = ""
        if isinstance(block, str):
            text = block
        elif isinstance(block, dict) and isinstance(block.get("text"), str):
            text = block["text"]
        if not text:
            continue
        remaining = limit - total
        if remaining <= 0:
            break
        chunks.append(text[:remaining])
        total += min(len(text), remaining)
    return "\n".join(chunks)


def _tool_name(value: Any) -> str:
    name = str(value or "")
    return name.rsplit(".", 1)[-1]


def _tool_args(block: dict[str, Any]) -> dict[str, Any]:
    args = block.get("arguments", block.get("input", {}))
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            return {}
    return args if isinstance(args, dict) else {}


def _timestamp(obj: dict[str, Any], message: dict[str, Any] | None = None) -> str:
    if message and isinstance(message.get("timestamp"), str):
        return message["timestamp"]
    if isinstance(obj.get("timestamp"), str):
        return obj["timestamp"]
    return ""


def _parse_iso_seconds(value: str) -> float | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _atomic_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    count = 0
    with tmp.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            count += 1
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    os.chmod(path, 0o600)
    return count


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(value, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    os.chmod(path, 0o600)


def discover_skills(roots: Sequence[Path]) -> dict[str, list[Path]]:
    catalog: dict[str, list[Path]] = defaultdict(list)
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.glob("*/SKILL.md")):
            if "_archive" in path.parts or "shared-references" in path.parts:
                continue
            catalog[path.parent.name].append(path.resolve())
    return dict(catalog)


def _skill_from_args(args: dict[str, Any], catalog: dict[str, list[Path]], cwd: str = "") -> tuple[str, str] | None:
    raw = args.get("path", args.get("file_path", ""))
    if not isinstance(raw, str):
        return None
    normalized = raw.replace("\\", "/")
    if not normalized.endswith('/SKILL.md'):
        return None
    path = Path(normalized)
    name = path.parent.name
    if name not in catalog or (not path.is_absolute() and not cwd):
        return None
    try:
        resolved = (Path(cwd) / path).resolve()
    except (OSError, ValueError, RuntimeError):
        return None
    if resolved in catalog[name]:
        return name, str(resolved)
    # Retired Pi worktrees no longer resolve their compatibility links. Keep their
    # owner distinct; a successful call is evidence of a read, not version parity.
    original = Path(cwd) / path
    if '..' in original.parts or '/.git/subagents/' not in cwd:
        return None
    for known in catalog[name]:
        if known.parts[-5:-2] != ('projects', '_shared', 'skills'):
            continue
        anchor = known.parents[4] / '.git/subagents'
        if not original.is_relative_to(anchor) or not Path(cwd).is_relative_to(anchor):
            continue
        parts = original.relative_to(anchor).parts
        home = Path(cwd).relative_to(anchor).parts
        if len(parts) < 6 or parts[:2] != home[:2]:
            continue
        if parts[2:-2] in (('.agents', 'skills'), ('.codex', 'skills'),
                            ('projects', '.agents', 'skills'), ('projects', '.codex', 'skills'),
                            ('projects', '_shared', 'skills'), ('skills',), ('projects', 'skills')):
            return name, str(original)
    return None


def _user_skill_input(content: Any, catalog: dict[str, list[Path]], cwd: str):
    """Pi expands /skill:name before logging. Keep the suffix, never score the instructions."""
    text = _json_text(content, 1_048_576)
    header = re.match(r'^<skill name="([^"\n]+)" location="([^"\n]+)">\n', text)
    if not header:
        return text, None
    body, end, suffix = text[header.end():].partition('\n</skill>')
    if not end or (suffix and not suffix.startswith('\n\n')):
        return '', None
    skill = _skill_from_args({'path': header[2]}, catalog, cwd)
    return suffix.strip(), skill if skill and skill[0] == header[1] else None


def _owner_for_path(path: str, workspace_root: Path, shared_skills_root: Path | None) -> str:
    normalized = path.replace("\\", "/")
    workspace = str(workspace_root).replace("\\", "/").rstrip("/")
    if shared_skills_root:
        shared = str(shared_skills_root).replace("\\", "/").rstrip("/")
        if normalized.startswith(shared + "/"):
            return "researchworld-shared"
    if normalized.startswith(workspace + "/"):
        if "/.git/subagents/" in normalized:
            return "researchworld-worktree"
        return "researchworld-project-local"
    if "/fronts/" in normalized or "/.local/share/pi-skills/" in normalized or "/.codex/skills/" in normalized:
        return "user-global"
    return "other"


def _cwd_in_workspace(cwd: str, workspace_root: Path) -> bool:
    normalized = cwd.replace("\\", "/").rstrip("/")
    root = str(workspace_root).replace("\\", "/").rstrip("/")
    return normalized == root or normalized.startswith(root + "/")


def _file_mentions_scope(path: Path, needles: Sequence[bytes]) -> bool:
    if not needles:
        return False
    overlap = max(len(x) for x in needles) - 1
    tail = b""
    try:
        with path.open("rb") as fh:
            while True:
                chunk = fh.read(1024 * 1024)
                if not chunk:
                    return False
                data = tail + chunk
                if any(needle in data for needle in needles):
                    return True
                tail = data[-overlap:] if overlap > 0 else b""
    except OSError:
        return False


def _relative_scope(cwd: str, workspace_root: Path) -> str:
    if not _cwd_in_workspace(cwd, workspace_root):
        return "<external-cwd>"
    normalized = cwd.replace("\\", "/")
    root = str(workspace_root).replace("\\", "/").rstrip("/")
    rel = normalized[len(root):].lstrip("/") or "."
    if rel.startswith(".git/subagents/") and "/projects/" in rel:
        rel = "projects/" + rel.split("/projects/", 1)[1]
    return rel


def _session_kind(header: dict[str, Any], cwd: str, session_name: str) -> str:
    lowered = session_name.lower()
    if "/.git/subagents/" in cwd.replace("\\", "/") or lowered.startswith("subagent:"):
        return "subagent"
    if header.get("parentSession"):
        return "linked"
    return "main"


def _correction_classes(text: str, turn: int) -> list[str]:
    if turn <= 1:
        return []
    return [name for name, pattern in _CORRECTION_PATTERNS.items() if pattern.search(text)]


def _verification_class(tool: str, args: dict[str, Any]) -> str | None:
    if tool == "lsp_diagnostics":
        return "diagnostics"
    if tool != "bash":
        return None
    command = args.get("command")
    if not isinstance(command, str):
        return None
    for name, pattern in _VERIFY_PATTERNS:
        if pattern.search(command):
            return name
    return None


def _result_failed(message: dict[str, Any], text: str) -> bool:
    if bool(message.get("isError")):
        return True
    match = re.search(r"Command exited with code\s+(-?\d+)", text, re.I)
    return bool(match and int(match.group(1)) != 0)


def _error_class(text: str, is_error: bool) -> str:
    for name, pattern in _ERROR_PATTERNS:
        if pattern.search(text):
            return name
    match = re.search(r"Command exited with code\s+(-?\d+)", text, re.I)
    if match and int(match.group(1)) != 0:
        return "nonzero-exit"
    return "tool-error" if is_error else "unknown-failure"


def _model_from_entry(obj: dict[str, Any]) -> str:
    for key in ("modelId", "model", "model_id"):
        value = obj.get(key)
        if isinstance(value, str) and value:
            return value
    return ""


def collect_candidates(session_roots: Sequence[Path]) -> tuple[list[SessionCandidate], dict[str, int]]:
    """Return one stable candidate per Pi session id, preferring the larger copy."""
    selected: dict[str, SessionCandidate] = {}
    scanned = 0
    invalid = 0
    duplicates = 0
    for root_index, root in enumerate(session_roots):
        if not root.is_dir():
            continue
        label = f"root-{root_index + 1}"
        for path in root.rglob("*.jsonl"):
            scanned += 1
            try:
                stat = path.stat()
                with path.open(encoding="utf-8", errors="replace") as fh:
                    header = json.loads(next(fh))
            except (OSError, StopIteration, json.JSONDecodeError):
                invalid += 1
                continue
            if header.get("type") != "session" or not isinstance(header.get("id"), str):
                invalid += 1
                continue
            candidate = SessionCandidate(
                session_id=header["id"], path=path, root_label=label,
                root_index=root_index, header=header, size=stat.st_size,
                mtime_ns=stat.st_mtime_ns,
            )
            previous = selected.get(candidate.session_id)
            if previous is not None:
                duplicates += 1
            if previous is None or (candidate.size, candidate.mtime_ns, -candidate.root_index) > (
                previous.size, previous.mtime_ns, -previous.root_index
            ):
                selected[candidate.session_id] = candidate
    rows = sorted(selected.values(), key=lambda c: (str(c.header.get("timestamp", "")), c.session_id))
    return rows, {"scanned_files": scanned, "invalid_files": invalid, "duplicate_session_ids": duplicates}


def _iter_objects(path: Path) -> Iterator[dict[str, Any]]:
    with path.open(encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                yield obj


def parse_candidate(
    candidate: SessionCandidate,
    workspace_root: Path,
    skill_catalog: dict[str, list[Path]],
    shared_skills_root: Path | None,
    scope_needles: Sequence[bytes],
) -> tuple[dict[str, Any], list[dict[str, Any]]] | None:
    header = candidate.header
    cwd = str(header.get("cwd", ""))
    if not _cwd_in_workspace(cwd, workspace_root) and not _file_mentions_scope(candidate.path, scope_needles):
        return None

    try:
        before = candidate.path.stat()
    except OSError:
        return None

    session_ref = _stable_id(candidate.session_id)
    current_turn = 0
    user_turns = 0
    assistant_turns = 0
    tool_calls = 0
    final_assistant_present = False
    session_name = ""
    model = ""
    first_ts = str(header.get("timestamp", ""))
    last_ts = first_ts
    pending: dict[str, dict[str, Any]] = {}
    events: list[dict[str, Any]] = []

    try:
        for obj in _iter_objects(candidate.path):
            obj_type = obj.get("type")
            if obj_type == "session_info":
                if isinstance(obj.get("name"), str):
                    session_name = obj["name"]
                continue
            if obj_type == "model_change":
                model = _model_from_entry(obj) or model
                continue
            if obj_type != "message":
                continue
            message = obj.get("message") or {}
            if not isinstance(message, dict):
                continue
            role = message.get("role")
            ts = _timestamp(obj, message)
            if ts:
                last_ts = ts
            if role == "user":
                current_turn += 1
                user_turns += 1
                text, explicit = _user_skill_input(message.get('content'), skill_catalog, cwd)
                text = text[:8192]
                if explicit:
                    events.append({'ts': ts, 'session': session_ref, 'event': 'skill_invoke',
                                   'turn': current_turn, 'skill': explicit[0], 'mechanism': 'pi-explicit',
                                   'owner': _owner_for_path(explicit[1], workspace_root, shared_skills_root)})
                for category in _correction_classes(text, current_turn):
                    events.append({
                        "ts": ts, "session": session_ref, "event": "manual_correction",
                        "turn": current_turn, "category": category,
                    })
                continue
            if role == "assistant":
                assistant_turns += 1
                content = message.get("content")
                final_assistant_present = bool(
                    isinstance(content, list)
                    and any(
                        isinstance(block, dict)
                        and block.get("type") == "text"
                        and isinstance(block.get("text"), str)
                        and block["text"].strip()
                        for block in content
                    )
                )
                if not isinstance(content, list):
                    continue
                for block in content:
                    if not isinstance(block, dict) or block.get("type") not in ("toolCall", "toolUse", "tool_use"):
                        continue
                    tool_calls += 1
                    call_id = str(block.get("id", ""))
                    if not call_id:
                        continue
                    tool = _tool_name(block.get("name"))
                    args = _tool_args(block)
                    skill = _skill_from_args(args, skill_catalog, cwd) if tool == "read" else None
                    if tool.lower() == "skill":
                        direct = args.get("skill")
                        if isinstance(direct, str) and direct in skill_catalog:
                            skill = (direct, "<skill-tool>")
                    pending[call_id] = {
                        "tool": tool,
                        "turn": current_turn,
                        "ts": ts,
                        "skill": skill,
                        "verification": _verification_class(tool, args),
                        "spawn_count": len(args.get("tasks", [])) if tool == "subagent" and isinstance(args.get("tasks"), list) else (1 if tool == "subagent" else 0),
                    }
                continue
            if role != "toolResult":
                continue
            call_id = str(message.get("toolCallId", ""))
            info = pending.pop(call_id, None)
            if info is None:
                continue
            result_text = _json_text(message.get("content"), 4096)
            failed = _result_failed(message, result_text)
            if failed:
                events.append({
                    "ts": ts, "session": session_ref, "event": "tool_failure",
                    "turn": info["turn"], "tool": info["tool"],
                    "error_class": _error_class(result_text, bool(message.get("isError"))),
                })
                continue
            if info["skill"]:
                skill_name, skill_path = info["skill"]
                events.append({
                    "ts": ts, "session": session_ref, "event": "skill_invoke",
                    "turn": info["turn"], "skill": skill_name,
                    "owner": _owner_for_path(skill_path, workspace_root, shared_skills_root),
                    "mechanism": "skill-tool" if skill_path == "<skill-tool>" else "skill-read",
                })
            if info["verification"]:
                events.append({
                    "ts": ts, "session": session_ref, "event": "verification",
                    "turn": info["turn"], "verification_class": info["verification"],
                })
            if info["spawn_count"]:
                events.append({
                    "ts": ts, "session": session_ref, "event": "spawn_agent",
                    "turn": info["turn"], "count": info["spawn_count"],
                })
    except OSError:
        return None

    try:
        after = candidate.path.stat()
    except OSError:
        return None
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        return {"unstable": True, "session": session_ref}, []

    kind = _session_kind(header, cwd, session_name)
    scope = _relative_scope(cwd, workspace_root)
    start_event = {
        "ts": first_ts, "session": session_ref, "event": "session_start",
        "session_kind": kind, "cwd_scope": scope, "model": model,
        "source": "pi",
    }
    all_events = [start_event, *events]
    for seq, event in enumerate(all_events):
        event["seq"] = seq
        event["schema"] = SCHEMA_VERSION
        event["source"] = "pi"

    counts = Counter(event["event"] for event in events)
    skills = Counter(event["skill"] for event in events if event["event"] == "skill_invoke")
    failures = Counter(event["error_class"] for event in events if event["event"] == "tool_failure")
    first_epoch = _parse_iso_seconds(first_ts)
    last_epoch = _parse_iso_seconds(last_ts)
    duration_seconds = round(last_epoch - first_epoch, 3) if first_epoch is not None and last_epoch is not None else None
    summary = {
        "schema": SCHEMA_VERSION,
        "session": session_ref,
        "timestamp": first_ts,
        "last_timestamp": last_ts,
        "duration_seconds": duration_seconds,
        "cwd_scope": scope,
        "session_kind": kind,
        "model": model,
        "user_turns": user_turns,
        "assistant_turns": assistant_turns,
        "tool_calls": tool_calls,
        "tool_failures": counts.get("tool_failure", 0),
        "verification_events": counts.get("verification", 0),
        "manual_correction_signals": counts.get("manual_correction", 0),
        "final_assistant_present": final_assistant_present,
        "skill_invocations": dict(sorted(skills.items())),
        "event_counts": dict(sorted(counts.items())),
        "failure_classes": dict(sorted(failures.items())),
        "source_root": candidate.root_label,
    }
    return summary, all_events


def run_ingest(
    session_roots: Sequence[Path],
    workspace_root: Path,
    skill_roots: Sequence[Path],
    output_dir: Path,
    shared_skills_root: Path | None = None,
) -> dict[str, Any]:
    workspace_root = workspace_root.resolve()
    skill_roots = [path.resolve() for path in skill_roots]
    shared_skills_root = shared_skills_root.resolve() if shared_skills_root else None
    catalog = discover_skills(skill_roots)
    candidates, scan_stats = collect_candidates(session_roots)
    terminals, terminal_stats = collect_subagent_terminals(session_roots)
    needles = [str(workspace_root).encode("utf-8")]
    needles.extend(
        str(path).encode("utf-8")
        for path in skill_roots
        if _cwd_in_workspace(str(path), workspace_root)
    )

    summaries: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    source_index: dict[str, dict[str, str]] = {}
    unstable = 0
    for candidate in candidates:
        parsed = parse_candidate(candidate, workspace_root, catalog, shared_skills_root, needles)
        if parsed is None:
            continue
        summary, session_events = parsed
        if summary.get("unstable"):
            unstable += 1
            continue
        terminal = terminals.get(candidate.session_id)
        if terminal is not None:
            summary.update(terminal)
        else:
            summary.update({
                "subagent_metadata_present": False,
                "subagent_terminal_status": None,
                "subagent_terminal_cause": None,
                "subagent_runtime_seconds": None,
                "subagent_timeout_ms": None,
            })
        summaries.append(summary)
        source_index[summary["session"]] = {
            "path": str(candidate.path),
            "source_root": candidate.root_label,
        }
        events.extend(session_events)

    summaries.sort(key=lambda row: (row["timestamp"], row["session"]))
    events.sort(key=lambda row: (row.get("ts", ""), row["session"], row["seq"]))
    session_count = _atomic_jsonl(output_dir / "pi_sessions.jsonl", summaries)
    event_count = _atomic_jsonl(output_dir / "pi_events.jsonl", events)
    _atomic_json(output_dir / "pi_source_index.json", source_index)
    event_counts = Counter(row["event"] for row in events)
    terminal_causes = Counter(
        row["subagent_terminal_cause"]
        for row in summaries
        if row.get("subagent_terminal_cause")
    )
    summary = {
        "schema": SCHEMA_VERSION,
        "generated_at": _utc_now(),
        "workspace": workspace_root.name,
        "session_roots": len(session_roots),
        "skill_roots": len(skill_roots),
        "skill_catalog_size": len(catalog),
        "sessions": session_count,
        "events": event_count,
        "event_counts": dict(sorted(event_counts.items())),
        "unstable_sessions_skipped": unstable,
        "sessions_with_subagent_metadata": sum(1 for row in summaries if row.get("subagent_metadata_present")),
        "subagent_terminal_causes": dict(sorted(terminal_causes.items())),
        **terminal_stats,
        **scan_stats,
        "privacy": {
            "raw_prompts_persisted": False,
            "assistant_text_persisted": False,
            "thinking_persisted": False,
            "tool_arguments_persisted": False,
            "tool_output_persisted": False,
            "private_source_index_contains_paths": True,
        },
    }
    _atomic_json(output_dir / "pi_ingest_manifest.json", summary)
    return summary


def _paths(values: Sequence[str] | None, defaults: Sequence[Path]) -> list[Path]:
    return [Path(value).expanduser() for value in values] if values else list(defaults)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session-root", action="append", default=[], help="Pi session root; repeatable")
    parser.add_argument("--workspace-root", required=True)
    parser.add_argument("--skills-root", action="append", required=True, help="Skill-pack root; repeatable")
    parser.add_argument("--shared-skills-root", default="", help="Canonical ResearchWorld shared skill root")
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args(argv)

    summary = run_ingest(
        session_roots=_paths(args.session_root, DEFAULT_SESSION_ROOTS),
        workspace_root=Path(args.workspace_root).expanduser(),
        skill_roots=[Path(value).expanduser() for value in args.skills_root],
        output_dir=Path(args.output_dir).expanduser(),
        shared_skills_root=Path(args.shared_skills_root).expanduser() if args.shared_skills_root else None,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
