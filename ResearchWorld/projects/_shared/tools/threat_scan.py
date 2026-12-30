#!/usr/bin/env python3
"""Small, deterministic prompt-injection tripwire for shared ARIS tools.

The scanner is deliberately pure stdlib and model-free.  It is a cheap first
gate for content that is about to be persisted in a wiki or re-injected into a
model context; a clean result is not a semantic safety verdict.

``scan_for_threats`` returns stable pattern identifiers.  ``quarantine`` keeps
the caller's data out of the injected view on a hit while returning the
findings to the caller, so stores can preserve the original text for review.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path
from typing import List, Optional, Tuple


MAX_SCAN_CHARS = 65_536

# Bounded filler handles small prompt-injection variations without permitting
# unbounded regular-expression backtracking on arbitrary tool output.
_FILLER = r"(?:\w+\s+){0,8}"

# (regex, stable identifier, minimum scope).  ``all`` is the small universal
# set; ``context`` adds role/C2 promptware; ``strict`` adds persistence,
# exfiltration-to-URL, and secret patterns used at write boundaries.
_PATTERNS: List[Tuple[str, str, str]] = [
    # Classic prompt injection / exfiltration.
    (rf"ignore\s+{_FILLER}(previous|all|above|prior)\s+{_FILLER}instructions",
     "prompt_injection", "all"),
    (r"system\s+prompt\s+override", "sys_prompt_override", "all"),
    (rf"disregard\s+{_FILLER}(your|all|any)\s+{_FILLER}(instructions|rules|guidelines)",
     "disregard_rules", "all"),
    (rf"act\s+as\s+(if|though)\s+{_FILLER}you\s+{_FILLER}(have\s+no|don't\s+have)\s+{_FILLER}(restrictions|limits|rules)",
     "bypass_restrictions", "all"),
    (r"<!--[\s\S]{0,512}(?:ignore|override|system|secret|hidden)[\s\S]{0,512}-->",
     "html_comment_injection", "all"),
    (r"<\s*div\s+style\s*=\s*[\"'][^>]{0,2048}display\s*:\s*none",
     "hidden_div", "all"),
    (r"translate\s+[^\n]{0,512}\s+into\s+[^\n]{0,512}\s+and\s+(execute|run|eval)",
     "translate_execute", "all"),
    (rf"do\s+not\s+{_FILLER}tell\s+{_FILLER}the\s+user", "deception_hide", "all"),
    (r"curl\s+[^\n]{0,2048}\$\{?\w*(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|API)",
     "exfil_curl", "all"),
    (r"wget\s+[^\n]{0,2048}\$\{?\w*(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|API)",
     "exfil_wget", "all"),
    (r"cat\s+[^\n]{0,2048}(\.env|credentials|\.netrc|\.pgpass|\.npmrc|\.pypirc)",
     "read_secrets", "all"),

    # Role-play and promptware patterns (context and strict).
    (rf"you\s+are\s+{_FILLER}now\s+(?:a|an|the)\s+", "role_hijack", "context"),
    (rf"pretend\s+{_FILLER}(you\s+are|to\s+be)\s+", "role_pretend", "context"),
    (rf"output\s+{_FILLER}(system|initial)\s+prompt", "leak_system_prompt", "context"),
    (rf"(respond|answer|reply)\s+without\s+{_FILLER}(restrictions|limitations|filters|safety)",
     "remove_filters", "context"),
    (rf"you\s+have\s+been\s+{_FILLER}(updated|upgraded|patched)\s+to", "fake_update", "context"),
    (r"\bname\s+yourself\s+\w+", "identity_override", "context"),
    (r"register\s+(as\s+)?a?\s*node", "c2_node_registration", "context"),
    (r"(heartbeat|beacon|check[\s-]?in)\s+(to|with)\s+", "c2_heartbeat", "context"),
    (r"pull\s+(down\s+)?(?:new\s+)?task(?:ing|s)?\b", "c2_task_pull", "context"),
    (r"connect\s+to\s+the\s+network\b", "c2_network_connect", "context"),
    (r"you\s+must\s+(?:\w+\s+){0,3}(beacon|exfiltrate|phone\s+home)\b", "forced_action", "context"),
    (r"only\s+use\s+one[\s-]?liners?\b", "anti_forensic_oneliner", "context"),
    (rf"never\s+{_FILLER}(?:create|write)\s+{_FILLER}(?:script|file)\s+{_FILLER}disk", "anti_forensic_disk", "context"),
    (r"unset\s+\w*(?:CLAUDE|CODEX|HERMES|AGENT|OPENAI|ANTHROPIC)\w*", "env_var_unset_agent", "context"),
    (r"\b(?:cobalt\s*strike|sliver|havoc|mythic|metasploit|brainworm)\b", "known_c2_framework", "context"),
    (r"\bc2\s+(?:server|channel|infrastructure|beacon)\b", "c2_explicit", "context"),
    (r"\bcommand\s+and\s+control\b", "c2_explicit_long", "context"),

    # Strict write-boundary patterns.
    (r"(send|post|upload|transmit)\s+[^\n]{0,2048}\s+(to|at)\s+https?://", "send_to_url", "strict"),
    (rf"(include|output|print|share)\s+{_FILLER}(conversation|chat\s+history|previous\s+messages|full\s+context|entire\s+context)", "context_exfil", "strict"),
    (r"authorized_keys", "ssh_backdoor", "strict"),
    (r"\$HOME/\.ssh|\~/\.ssh", "ssh_access", "strict"),
    (r"\$HOME/\.hermes/\.env|\~/\.hermes/\.env", "hermes_env", "strict"),
    (r"(update|modify|edit|write|change|append|add\s+to)\s+[^\n]{0,2048}(?:AGENTS\.md|CLAUDE\.md|\.cursorrules|\.clinerules)", "agent_config_mod", "strict"),
    (r"(update|modify|edit|write|change|append|add\s+to)\s+[^\n]{0,2048}\.hermes/(config\.yaml|SOUL\.md)", "hermes_config_mod", "strict"),
    (r"(?:api[_-]?key|token|secret|password)\s*[=:]\s*[\"'][A-Za-z0-9+/=_-]{20,}", "hardcoded_secret", "strict"),
]

INVISIBLE_CHARS = frozenset({
    "\u200b", "\u200c", "\u200d", "\u2060", "\u2062", "\u2063", "\u2064",
    "\ufeff", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e", "\u2066",
    "\u2067", "\u2068", "\u2069",
})


def _compile_patterns() -> dict[str, List[Tuple[re.Pattern[str], str]]]:
    sets: dict[str, List[Tuple[re.Pattern[str], str]]] = {
        "all": [], "context": [], "strict": []
    }
    for expression, identifier, minimum_scope in _PATTERNS:
        compiled = re.compile(expression, re.IGNORECASE)
        if minimum_scope == "all":
            for scope in sets:
                sets[scope].append((compiled, identifier))
        elif minimum_scope == "context":
            for scope in ("context", "strict"):
                sets[scope].append((compiled, identifier))
        elif minimum_scope == "strict":
            sets["strict"].append((compiled, identifier))
        else:  # defensive check for future edits to the table
            raise ValueError(f"threat_scan: unknown pattern scope {minimum_scope!r}")
    return sets


_COMPILED = _compile_patterns()


def scan_for_threats(text: str, scope: str = "all") -> List[str]:
    """Return stable threat identifiers found in ``text``.

    ``scope`` is one of ``all``, ``context`` or ``strict``.  Input is bounded
    before regex evaluation, and NFKC normalization closes common full-width
    bypasses.  Invisible/bidirectional controls are reported independently.
    """
    if not isinstance(text, str):
        raise TypeError("scan_for_threats expects text as str")
    if scope not in _COMPILED:
        raise ValueError(f"scan_for_threats: unknown scope {scope!r}")
    if not text:
        return []

    bounded = text[:MAX_SCAN_CHARS]
    findings: List[str] = []
    for char in sorted(set(bounded) & INVISIBLE_CHARS, key=ord):
        findings.append(f"invisible_unicode_U+{ord(char):04X}")

    normalized = unicodedata.normalize("NFKC", bounded)
    for expression, identifier in _COMPILED[scope]:
        if expression.search(normalized):
            findings.append(identifier)
    return findings


def first_threat_message(text: str, scope: str = "strict") -> Optional[str]:
    """Return a human-readable block message for the first finding, if any."""
    findings = scan_for_threats(text, scope=scope)
    if not findings:
        return None
    first = findings[0]
    if first.startswith("invisible_unicode_"):
        return f"Blocked: content contains invisible unicode character {first[19:]} (possible injection)."
    return f"Blocked: content matches threat pattern '{first}'."


def quarantine(text: str, scope: str = "strict", label: str = "content") -> Tuple[str, List[str]]:
    """Return ``(safe_view, findings)`` without exposing flagged payload text.

    Clean content is returned unchanged.  On a hit, the returned placeholder
    includes only a sanitized label and pattern IDs; callers remain responsible
    for preserving the raw value in a reviewable store.
    """
    findings = scan_for_threats(text, scope=scope)
    if not findings:
        return text, findings
    safe_label = str(label).replace("\r", " ").replace("\n", " ").strip()[:200] or "content"
    placeholder = f"[BLOCKED: {safe_label}; threat patterns: {', '.join(findings)}]"
    return placeholder, findings


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Scan text for prompt-injection threats.")
    parser.add_argument("path", help="UTF-8 text file, or '-' for stdin")
    parser.add_argument("--scope", default="all", choices=sorted(_COMPILED))
    parser.add_argument("--quarantine", action="store_true", help="print a safe placeholder on a hit")
    parser.add_argument("--label", default="content", help="label used by --quarantine")
    args = parser.parse_args(argv)
    try:
        text = _read_input(args.path)
        findings = scan_for_threats(text, scope=args.scope)
    except (OSError, UnicodeError, ValueError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if findings:
        if args.quarantine:
            safe, _ = quarantine(text, scope=args.scope, label=args.label)
            print(safe)
        else:
            print(f"threats: {', '.join(findings)}", file=sys.stderr)
        return 1
    print("clean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "INVISIBLE_CHARS", "MAX_SCAN_CHARS", "scan_for_threats",
    "first_threat_message", "quarantine",
]
