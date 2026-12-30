#!/usr/bin/env python3
"""run_gates - canonical gate orchestrator for HTML academic posters.

Runs the five poster gates in their fixed canonical order and writes a
single ``GATE_REPORT.json`` that the SKILL workflow (and any reviewer)
reads to decide pass/fail and find the full fix surface in one shot::

    preflight -> style -> asset -> measure -> polish

WHY an orchestrator instead of calling each gate by hand:

  - The order is load-bearing. ``preflight`` is a cheap static lint that
    catches the bugs (LaTeX residue, missing images, broken roles) that
    would otherwise burn an expensive render cycle in ``measure`` /
    ``polish``; ``style`` and ``asset`` source-gate the design before we
    pay for rendering at all. Putting that order in one script keeps it
    from drifting across callers.
  - Default ACCUMULATE: a poster author wants the WHOLE fix surface at
    once, not a stop-at-first-error trickle. ``--fail-fast`` is opt-in
    for CI that only cares whether the build is green.
  - The vendored ``poster_check.py`` keeps its own subcommand CLI
    (preflight / measure / polish) and the new sibling gates
    (style_check.py / asset_check.py) keep theirs, so the vendor diff
    stays clean. This file is pure orchestration: it shells out to each,
    parses what it can, and aggregates into the §7 schema.

Integration contract (DESIGN_FINAL.md §7, IMPLEMENTATION_CONVENTIONS.md
§C): child processes run with ``sys.executable``, ``cwd`` = the poster
HTML's directory (so relative ``assets/...`` paths resolve), and the
gate script paths are resolved relative to THIS file's location -- never
the cwd -- so the orchestrator is position-independent.

Exit code: 0 = all required checks completed without a hard failure; 1 = an
executed hard gate failed; 2 = incomplete coverage or usage/environment error.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

# Make ``_posterly`` importable when this file is run directly, exactly
# like the vendored poster_check.py / render_preview.py do.
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from _posterly import canvas as _canvas  # noqa: E402
from _posterly.textutil import ascii_safe  # noqa: E402

SCHEMA_VERSION = 1
SKILL_NAME = "paper-poster-html"

# Canonical gate order. The orchestration depends on this list order, so
# it is the single source of truth for "what runs and in what sequence".
CANONICAL_ORDER = ["preflight", "style", "asset", "measure", "polish"]

# Severity of each gate as a whole. ``preflight``, ``style``, ``asset``,
# and ``measure`` are HARD gates: a FAIL blocks ``overall``. ``polish``
# is SOFT by default (its findings are WARN) and only becomes hard under
# ``--strict-polish`` (which maps to ``poster_check.py polish --strict``).
GATE_SEVERITY = {
    "preflight": "hard",
    "style": "hard",
    "asset": "hard",
    "measure": "hard",
    "polish": "soft",
}

# How many trailing lines of child stdout/stderr to keep in the report
# summary for the vendored gates (which have no machine-readable output).
# Enough to capture the "[gate] PASS/FAIL" verdict line and the couple of
# FAIL: lines above it without bloating the JSON.
TAIL_LINES = 8


def _eprint(*args: Any, **kw: Any) -> None:
    print(*args, file=sys.stderr, **kw)


def _tail(text: str, n: int = TAIL_LINES) -> str:
    """Return the last ``n`` non-empty lines of ``text``, ascii-safe.

    Used to summarise a vendored gate's human output when it offers no
    ``--json``. Non-empty filtering drops the trailing newline noise so
    the verdict line lands at the end of the tail.
    """
    lines = [ln for ln in text.splitlines() if ln.strip()]
    return ascii_safe("\n".join(lines[-n:]))


def _now_iso() -> str:
    """UTC timestamp, second precision, ``Z`` suffix -- stable for diffs."""
    return (
        datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


# --------------------------------------------------------------------------
# Canvas resolution (GATE_REPORT.json `canvas` block).
# --------------------------------------------------------------------------
def _orientation(width: float, height: float) -> str:
    """Landscape when wider than tall, else portrait (square -> portrait)."""
    return "landscape" if width > height else "portrait"


def resolve_canvas(html_path: Path) -> dict[str, Any]:
    """Build the ``canvas`` block for the report.

    Source priority (DESIGN_FINAL §7):
      1. ``POSTER_STATE.json`` sitting next to the poster HTML, if it
         carries canvas dimensions -- the workflow records the resolved
         venue canvas there, so it is authoritative once present.
      2. The ``@page { size }`` rule parsed from the HTML via
         ``_posterly.canvas`` -- source tagged ``"page-rule"``.
      3. ``None`` everywhere with source ``"unknown"`` -- we never invent
         a default; a downstream consumer must notice the canvas is not
         resolved rather than trust a fabricated size.
    """
    state_path = html_path.parent / "POSTER_STATE.json"
    if state_path.exists():
        block = _canvas_from_state(state_path)
        if block is not None:
            return block

    # Fall back to the @page rule. canvas.py returns inches; the report
    # schema is in centimetres.
    parsed = _canvas.read_canvas_from_html(html_path)
    if parsed is not None:
        w_cm = round(parsed[0] * 2.54, 2)
        h_cm = round(parsed[1] * 2.54, 2)
        return {
            "source": "page-rule",
            "width_cm": w_cm,
            "height_cm": h_cm,
            "orientation": _orientation(w_cm, h_cm),
            "source_url": None,
        }

    # Neither source resolved -- be explicit, do not fabricate a size.
    return {
        "source": "unknown",
        "width_cm": None,
        "height_cm": None,
        "orientation": None,
        "source_url": None,
    }


def _canvas_from_state(state_path: Path) -> dict[str, Any] | None:
    """Pull a canvas block out of POSTER_STATE.json, defensively.

    The workflow owns POSTER_STATE.json's full shape; we only need the
    canvas. Accept either a nested ``{"canvas": {...}}`` object or the
    canvas fields at top level, and tolerate missing/garbage by returning
    ``None`` so the caller can fall through to the @page rule. A partial
    state (e.g. dimensions but no orientation) is completed where we can.
    """
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None

    canvas = data.get("canvas") if isinstance(data.get("canvas"), dict) else data
    width = canvas.get("width_cm")
    height = canvas.get("height_cm")
    if not isinstance(width, (int, float)) or not isinstance(height, (int, float)):
        # No usable dimensions -> let the @page rule speak instead.
        return None

    orientation = canvas.get("orientation")
    if orientation not in ("landscape", "portrait"):
        orientation = _orientation(float(width), float(height))

    return {
        "source": canvas.get("source") or "poster-state",
        "width_cm": round(float(width), 2),
        "height_cm": round(float(height), 2),
        "orientation": orientation,
        "source_url": canvas.get("source_url"),
    }


# --------------------------------------------------------------------------
# Child-process gate invocation.
# --------------------------------------------------------------------------
def _run_child(argv: list[str], cwd: Path) -> tuple[int, str, str]:
    """Run a gate as a subprocess, return ``(returncode, stdout, stderr)``.

    A child that cannot even start (e.g. its script file is missing, or
    the interpreter rejects it) is surfaced as return code 2 with the
    OSError text on stderr -- the same "environment error" code the
    children themselves use -- so the gate is marked NOT_RUN rather than
    crashing the orchestrator.
    """
    try:
        proc = subprocess.run(
            argv,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except OSError as exc:  # script missing, not executable, etc.
        return 2, "", f"failed to launch {ascii_safe(argv)}: {ascii_safe(exc)}"
    return proc.returncode, proc.stdout, proc.stderr


def _severity(gate: str, opts: argparse.Namespace) -> str:
    return "hard" if gate == "polish" and opts.strict_polish else GATE_SEVERITY[gate]


def _skipped(gate: str, opts: argparse.Namespace, reason: str) -> dict[str, Any]:
    return {"name": gate, "severity": _severity(gate, opts), "status": "SKIPPED",
            "command": [], "summary": {"skipped": reason}, "artifacts": []}


def _build_argv(
    gate: str,
    scripts_dir: Path,
    html_path: Path,
    opts: argparse.Namespace,
    report_json_dir: Path,
) -> list[str]:
    """Construct the exact argv for one gate.

    Script paths are resolved against ``scripts_dir`` (THIS file's
    directory) so the orchestrator is position-independent. The HTML is
    passed as an ABSOLUTE path because each child runs with cwd set to
    the HTML's directory and we don't want to assume the child re-derives
    it. Per-gate ``--json`` sidecar files (style / asset) are written
    next to the report so the full machine-readable trail lives together.
    """
    py = sys.executable
    html = str(html_path)

    if gate == "preflight":
        return [py, str(scripts_dir / "poster_check.py"), "preflight", html]

    if gate == "style":
        argv = [py, str(scripts_dir / "style_check.py"), html]
        if opts.tokens:
            argv += ["--tokens", str(Path(opts.tokens).resolve())]
        if opts.no_render:
            argv += ["--no-render"]
        argv += ["--json", str(report_json_dir / "style_check.json")]
        return argv

    if gate == "asset":
        argv = [py, str(scripts_dir / "asset_check.py"), html]
        if opts.hero:
            argv += ["--hero"]
        if opts.manifest:
            argv += ["--manifest", str(Path(opts.manifest).resolve())]
        if opts.waive_total_area:
            argv += ["--waive-total-area"]
        if opts.no_render:
            argv += ["--no-render"]
        argv += ["--json", str(report_json_dir / "asset_check.json")]
        return argv

    if gate == "measure":
        return [py, str(scripts_dir / "poster_check.py"), "measure", html]

    if gate == "polish":
        argv = [py, str(scripts_dir / "poster_check.py"), "polish", html]
        if opts.strict_polish:
            argv += ["--strict"]
        return argv

    raise ValueError(f"unknown gate: {gate}")  # pragma: no cover


def _verdict(gate: str, rc: int, stdout: str, stderr: str, result: dict | None) -> tuple[str, str]:
    """A child exit alone is not evidence of completed checks."""
    # Unlike missing Chromium/markup prerequisites, this measure diagnostic
    # is emitted *after* inspecting the rendered DOM: the layout check failed.
    if gate == "measure" and rc == 2 and "ERROR: no columns or hero found." in stderr:
        return "FAIL", "rendered poster contains no measurable columns or hero"
    if rc not in (0, 1) or "Traceback (most recent call last):" in stderr:
        return "NOT_RUN", "gate could not produce a verdict (see child diagnostic)"
    if rc == 1:
        return "FAIL", "gate reported failure"
    if gate in ("style", "asset"):
        if not result or result.get("gate") != gate:
            return "NOT_RUN", "missing current structured verdict"
        rows = result.get("rules" if gate == "style" else "checks")
        if not isinstance(rows, list) or not rows or not all(isinstance(row, dict) for row in rows):
            return "NOT_RUN", "no validated check results"
        if result.get("status") == "FAIL" or any(r.get("status") == "FAIL" for r in rows):
            return "FAIL", "reported check failure despite exit 0"
        statuses = [row.get("status") for row in rows]
        if all(s == "SKIPPED" for s in statuses):
            return "SKIPPED", "all reported checks deliberately skipped"
        if not any(s in ("PASS", "WARN") for s in statuses):
            return "NOT_RUN", "no validated check results"
        # The shipped style gate reports twelve rules. Successful asset checks
        # must include both static provenance and real geometry/resolution.
        required = (set(range(1, 13)) if gate == "style" else
                    {"paper_fig_count", "asset_provenance", "fig_area", "fig_resolution", "total_fig_area"})
        ids = {r.get("id") for r in rows if isinstance(r.get("id"), (str, int))}
        if (not required <= ids or result.get("status") not in ("PASS", "WARN")
                or any(s not in ("PASS", "WARN", "NOTICE") for s in statuses)
                or "render_mode" in ids):
            return "PARTIAL", "required check results are missing, skipped or estimated"
        return result["status"], ""
    lines = stdout.splitlines()
    if f"[{gate}] PASS" in lines:
        return "PASS", ""
    if gate == "polish" and "[polish] OK (warnings only)" in lines:
        return "WARN", ""
    return "NOT_RUN", "no completed gate verdict in child output"


def run_gate(
    gate: str,
    scripts_dir: Path,
    html_path: Path,
    opts: argparse.Namespace,
    report_json_dir: Path,
) -> dict[str, Any]:
    """Run one gate and return its report entry (DESIGN_FINAL §7 shape)."""
    severity = _severity(gate, opts)
    if opts.no_render and gate in ("measure", "polish"):
        return _skipped(gate, opts, "--no-render")
    artifacts = []
    result = None
    # Never mistake a prior run's JSON for the current child's verdict.
    # Publish only fresh sidecars; preserve the canonical artifact filenames.
    with tempfile.TemporaryDirectory(dir=report_json_dir) as stage:
        argv = _build_argv(gate, scripts_dir, html_path, opts, Path(stage))
        returncode, stdout, stderr = _run_child(argv, cwd=html_path.parent)
        if gate in ("style", "asset"):
            sidecar = Path(stage) / f"{gate}_check.json"
            if sidecar.is_file():
                try:
                    obj = json.loads(sidecar.read_bytes())
                except ValueError:
                    obj = None
                if isinstance(obj, dict) and obj.get("gate") == gate:
                    result = obj
                    dest = report_json_dir / sidecar.name
                    sidecar.replace(dest)
                    artifacts.append(str(dest))
    status, reason = _verdict(gate, returncode, stdout, stderr, result)
    summary = result or {"exit_code": returncode, "tail": _tail(stdout + "\n" + stderr)}
    if reason:
        summary["reason"] = reason
    return {
        "name": gate,
        "severity": severity,
        "status": status,
        "command": argv,
        "summary": summary,
        "artifacts": artifacts,
    }


# --------------------------------------------------------------------------
# Orchestration.
# --------------------------------------------------------------------------
def run_all(html_path: Path, opts: argparse.Namespace) -> dict[str, Any]:
    """Run the canonical gate sequence and assemble the GATE_REPORT dict."""
    scripts_dir = Path(__file__).resolve().parent
    report_path = (
        Path(opts.report).resolve()
        if opts.report
        else html_path.parent / "GATE_REPORT.json"
    )
    # Sidecar JSON (style/asset --json) lands next to the report.
    report_json_dir = report_path.parent

    gates: list[dict[str, Any]] = []
    for gate in CANONICAL_ORDER:
        entry = run_gate(gate, scripts_dir, html_path, opts, report_json_dir)
        gates.append(entry)
        if opts.fail_fast and entry["severity"] == "hard" and entry["status"] == "FAIL":
            gates.extend(_skipped(g, opts, "fail-fast: a prior hard gate failed")
                         for g in CANONICAL_ORDER[len(gates):])
            break

    required = [g["status"] for g in gates if g["severity"] == "hard"]
    hard_failures = required.count("FAIL")
    warnings = sum(g["status"] == "WARN" for g in gates)
    if hard_failures:
        overall = "FAIL"
    elif all(s in ("PASS", "WARN") for s in required):
        overall = "PASS"
    elif any(s in ("PASS", "WARN", "PARTIAL") for s in required):
        overall = "PARTIAL"
    else:
        overall = "SKIPPED" if all(s == "SKIPPED" for s in required) else "NOT_RUN"

    return {
        "schema_version": SCHEMA_VERSION,
        "skill": SKILL_NAME,
        "timestamp": _now_iso(),
        "poster_html": str(html_path),
        "canvas": resolve_canvas(html_path),
        "overall": overall,
        "hard_failures": hard_failures,
        "warnings": warnings,
        "gates": gates,
    }


def _print_human_summary(report: dict[str, Any]) -> None:
    """Print a compact human-readable digest to stdout alongside the JSON
    file write, so a terminal run isn't silent."""
    print(f"[run_gates] {ascii_safe(report['poster_html'])}")
    canvas = report["canvas"]
    if canvas["width_cm"] is not None:
        print(
            f"  canvas: {canvas['width_cm']} x {canvas['height_cm']} cm "
            f"{canvas['orientation']} (source: {canvas['source']})"
        )
    else:
        print(f"  canvas: UNRESOLVED (source: {canvas['source']})")
    for g in report["gates"]:
        print(f"  {g['name']:9s} [{g['severity']:4s}] -> {g['status']}")
    print(
        f"  overall: {report['overall']}   "
        f"hard_failures: {report['hard_failures']}   "
        f"warnings: {report['warnings']}"
    )


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="run_gates",
        description=(
            "Run the canonical poster gate sequence "
            "(preflight -> style -> asset -> measure -> polish) and write "
            "GATE_REPORT.json. Default accumulates all results; "
            "--fail-fast stops at the first hard failure."
        ),
    )
    p.add_argument("html", help="path to poster.html")
    p.add_argument(
        "--report", default=None,
        help="output GATE_REPORT.json path "
             "(default: GATE_REPORT.json next to the HTML)",
    )
    p.add_argument(
        "--fail-fast", action="store_true",
        help="stop at the first HARD failure instead of accumulating "
             "the full fix surface",
    )
    p.add_argument(
        "--strict-polish", action="store_true",
        help="treat polish warnings as failures "
             "(maps to poster_check.py polish --strict)",
    )
    p.add_argument(
        "--tokens", default=None,
        help="design tokens JSON, passed through to style_check.py",
    )
    p.add_argument(
        "--manifest", default=None,
        help="FIGURE_MANIFEST.json, passed through to asset_check.py",
    )
    p.add_argument("--hero", action="store_true", help="pass hero figure-area bands to asset_check.py")
    p.add_argument(
        "--waive-total-area", action="store_true",
        help="theory-paper waiver, passed through to asset_check.py",
    )
    p.add_argument(
        "--no-render", action="store_true",
        help="skip measure/polish and run only source/estimated style and asset checks",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    html_path = Path(args.html).resolve()
    if not html_path.exists():
        _eprint(f"ERROR: HTML not found: {ascii_safe(html_path)}")
        return 2

    report_path = (
        Path(args.report).resolve()
        if args.report
        else html_path.parent / "GATE_REPORT.json"
    )
    try:
        report = run_all(html_path, args)
        report_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except OSError as exc:
        _eprint(f"ERROR: cannot write report {ascii_safe(report_path)}: "
                f"{ascii_safe(exc)}")
        return 2

    _print_human_summary(report)
    print(f"[run_gates] report -> {ascii_safe(report_path)}")

    return {"PASS": 0, "FAIL": 1}.get(report["overall"], 2)


if __name__ == "__main__":
    sys.exit(main())
