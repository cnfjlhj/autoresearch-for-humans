#!/usr/bin/env python3
"""Validate a JSON version comparison or adaptive Markdown review; write no files."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path


ORIGINS = {
    "inherited",
    "revision_regression",
    "previously_undetected",
    "newly_revealed_by_evidence",
    "external_standard_change",
}
STATUSES = {"unresolved", "partially_resolved", "resolved", "not_applicable"}
CURRENT_NEGATIVE_ORIGINS = {"revision_regression", "newly_revealed_by_evidence"}
PROGRESS_CLASSES = {"regressed", "unchanged", "improved"}
REFERENCES = Path(__file__).resolve().parents[1] / "references"
FINDING_TYPES = {"confirmed_flaw", "unsupported_claim", "clarification"}
SEVERITIES = {"critical", "major", "minor"}
SCORE_STATUSES = {"N/A", "not assessed", "不适用", "未评估"}
FINDING_FIELDS = {
    "type": "类型", "severity": "严重程度", "location": "位置",
    "evidence": "证据", "countercheck": "反证复核", "judgment": "判断",
    "criterion": "维度", "resolution": "解决或改判条件", "status": "状态",
}
ISSUE_ID = r"[A-Z]{1,4}(?:-?\d{1,6})?(?:-[A-Z]{1,4}-?\d{1,6})*(?<=\d)"


def _reference_section(filename: str, heading: str) -> str:
    text = (REFERENCES / filename).read_text(encoding="utf-8")
    marker = f"## {heading}\n"
    if marker not in text:
        raise ValueError(f"missing canonical section: {filename}: {heading}")
    return text.split(marker, 1)[1].split("\n## ", 1)[0]


def _cells(line: str) -> list[str]:
    return [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def _plain(text: str) -> str:
    return text.replace("**", "").strip().strip("`*").strip()


def _canonical_criteria() -> list[tuple[str, str, str]]:
    """Read the one rubric definition rather than duplicating its dimension list."""
    section = _reference_section("paper-review/rubric-and-calibration.md", "Canonical Scientific Criteria")
    rows = [_cells(line) for line in section.splitlines() if re.match(r"^\| [a-z_]+ \|", line)]
    criteria = [(row[0], row[1], row[2]) for row in rows]
    if len(criteria) != 7 or len({row[0] for row in criteria}) != 7:
        raise ValueError("canonical scientific rubric must define seven unique criteria")
    return criteria



def _visible_markdown(text: str) -> str:
    """Ignore quoted material and fenced examples without hiding real report text."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    result = []
    fence = None
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            result.append("")
        elif marker:
            fence = marker[1]
            result.append("")
        elif re.match(r"^\s*>", line):
            result.append("")
        else:
            result.append(line)
    return "\n".join(result)


def _valid_score(value: object, maximum: int) -> bool:
    if isinstance(value, str):
        value = _plain(value)
        if value in SCORE_STATUSES:
            return True
        match = re.fullmatch(r"(\d+)(?:/(\d+))?", value)
        return bool(match and 1 <= int(match[1]) <= maximum and (match[2] is None or int(match[2]) == maximum))
    return type(value) is int and 1 <= value <= maximum


def _column(headers: list[str], *names: str) -> int | None:
    for index, header in enumerate(headers):
        label = _plain(header).casefold()
        if any(re.match(rf"^{re.escape(name.casefold())}(?:$|[\s/（(])", label) for name in names):
            return index
    return None


def _metric_values(text: str, *labels: str) -> list[str]:
    """Read labeled scalar fields, including bold and bilingual inline fields."""
    aliases = {label.casefold() for label in labels}
    values = []
    for line in text.splitlines():
        for part in re.split(r"(?<!\\)\|", line.replace("**", "")):
            if not re.search(r"[:：]", part):
                continue
            label, value = re.split(r"[:：]", part, maxsplit=1)
            label = re.sub(r"^\s*[-*]\s+", "", label)
            names = [_plain(name).casefold() for name in label.split(" / ")]
            if names and all(name in aliases for name in names):
                values.append(_plain(value))
    return values


def _check_scorecards(text: str, errors: list[str], no_scores: bool) -> None:
    """Check rating tables when supplied; allow scoped dimensions and no table at all."""
    for block in re.findall(r"(?:^\|[^\n]*\n?)+", text, flags=re.MULTILINE):
        headers, *rows = [_cells(line) for line in block.splitlines()]
        dimension = _column(headers, "Dimension", "维度")
        score = _column(headers, "Score", "评分", "得分")
        judgment = _column(headers, "Judgment", "判断", "评价")
        if dimension is None or (score is None and judgment is None):
            continue
        if not rows or len(rows[0]) != len(headers) or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in rows[0]):
            errors.append("scorecard must have a Markdown separator row")
            continue
        dimensions = set()
        confidence = _column(headers, "Confidence", "置信度")
        for row in rows[1:]:
            if len(row) != len(headers):
                errors.append("scorecard row width differs from its header")
                continue
            label = _plain(row[dimension]).casefold()
            if not label or label in dimensions:
                errors.append("scorecard has an empty or duplicate dimension")
            dimensions.add(label)
            if score is not None:
                _check_rating(row[score], 5, no_scores, f"{row[dimension]} criterion score", errors)
            if judgment is not None:
                if no_scores:
                    _check_rating(row[judgment], 5, True, f"{row[dimension]} judgment", errors)
                elif not _plain(row[judgment]):
                    errors.append(f"{row[dimension]}: judgment cannot be empty")
            if confidence is not None:
                value = _plain(row[confidence])
                numeric = bool(re.match(r"[+-]?\d", value))
                if not value or ((numeric or not no_scores) and not _valid_score(value, 5)):
                    errors.append(f"{row[dimension]}: invalid confidence for this report's scale")


def _check_rating(value: str, maximum: int, no_scores: bool, label: str, errors: list[str]) -> None:
    if no_scores:
        if not value or re.fullmatch(r"[+-]?\d+(?:\.\d+)?(?:\s*/\s*\d+)?", _plain(value)):
            errors.append(f"{label}: expected a qualitative judgment in a no-score report")
    elif not _valid_score(value, maximum):
        errors.append(f"{label}: expected an integer 1-{maximum}, N/A, or not assessed")


def validate_report(markdown: str, *, mode: str = "scientific", detail: str = "detailed",
                    no_scores: bool = False, rubric: str = "generic-7") -> list[str]:
    """Check recognizable optional structure, not scientific quality or a report template."""
    if mode not in {"scientific", "full", "writing", "version-comparison"} or detail not in {"detailed", "brief"}:
        return ["unknown report mode or detail profile"]
    if rubric not in {"generic-7", "external"}:
        return ["unknown report rubric"]
    errors: list[str] = []
    text = _visible_markdown(markdown)
    body = re.sub(r"^\s*#{1,6} [^\n]*$|^\s*(?:[-*_]\s*){3,}$", "", text, flags=re.MULTILINE)
    if not body.strip():
        return ["report has no visible review content beyond headings"]


    definitions = list(re.finditer(rf"^#{{2,6}} ({ISSUE_ID})(?![A-Z0-9]|-[A-Z]{{1,4}}-?\d)\s*[:：—-]\s*\S.*$", text, re.MULTILINE))
    defined = set()
    for match in definitions:
        identity = match[1]
        if identity in defined:
            errors.append(f"duplicate finding definition: {identity}")
        defined.add(identity)
        remainder = text[match.end():]
        block = re.split(r"^#{1,6} ", remainder, maxsplit=1, flags=re.MULTILINE)[0]
        fields = {}
        for line in block.splitlines():
            line = _plain(re.sub(r"^\s*[-*]\s+", "", line))
            if not re.search(r"[:：]", line):
                continue
            label, value = re.split(r"[:：]", line, maxsplit=1)
            for key, chinese in FINDING_FIELDS.items():
                names = [name.casefold().strip() for name in label.split("/")]
                if names in ([key], [chinese], [key, chinese], [chinese, key]):
                    if key in fields:
                        errors.append(f"{identity}: duplicate {key} field")
                    fields[key] = _plain(value)
        for key, value in fields.items():
            if not value:
                errors.append(f"{identity}: empty finding field: {key}")
        for key, allowed in (("type", FINDING_TYPES), ("severity", SEVERITIES), ("status", STATUSES)):
            if fields.get(key) and fields[key] not in allowed:
                errors.append(f"{identity}: invalid {key}: {fields[key]}")
    if defined:
        # Bracketed finding IDs are optional; normal Markdown links/references are not issues.
        references = set(re.findall(rf"(?<![!\\])\[({ISSUE_ID})\](?![(:\[])", text))
        for identity in sorted(references - defined):
            errors.append(f"undefined finding reference: [{identity}]")

    if mode != "writing" and rubric == "generic-7":
        _check_scorecards(text, errors, no_scores)
        for value in _metric_values(text, "Overall Score", "总分", "总体评分"):
            _check_rating(value, 10, no_scores, "Overall", errors)
        for value in _metric_values(text, "Overall"):
            if not value or re.match(r"[+-]?\d", value):
                _check_rating(value, 10, no_scores, "Overall", errors)
        for value in _metric_values(text, "Scholarly Confidence", "总体置信度"):
            if not _valid_score(value, 5):
                errors.append("scholarly confidence must be an integer 1-5 or an unassessed/inapplicable status")
    return errors


def _read_utf8(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8-sig")
    if hasattr(sys.stdin, "buffer"):
        return sys.stdin.buffer.read().decode("utf-8-sig")
    return sys.stdin.read().removeprefix("\ufeff")


def _read(path: str | None) -> dict:
    return json.loads(_read_utf8(path))


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _finite_number(value: object) -> bool:
    return type(value) is int or (type(value) is float and math.isfinite(value))


def validate(data: dict) -> list[str]:
    errors: list[str] = []
    contract = data.get("contract") or {}
    dimensions = contract.get("dimensions") or []
    weights = contract.get("weights") or {}

    for field in ("id", "venue", "scale", "dimensions", "weights", "reviewer_roles", "thresholds", "evidence_standard"):
        if not contract.get(field):
            errors.append(f"contract.{field} is required")
    if not isinstance(dimensions, list) or not all(_nonempty(item) for item in dimensions):
        errors.append("contract.dimensions must be a nonempty list of names")
        dimensions = []
    if dimensions:
        missing_weights = [dim for dim in dimensions if dim not in weights]
        if missing_weights:
            errors.append(f"contract.weights missing dimensions: {', '.join(missing_weights)}")
        numeric_weights = [weights.get(dim) for dim in dimensions]
        if not all(_finite_number(value) and value >= 0 for value in numeric_weights):
            errors.append("contract.weights must contain finite nonnegative numbers")
        elif not math.isclose(sum(numeric_weights), 1.0, rel_tol=1e-6, abs_tol=1e-6):
            errors.append("contract.weights must sum to 1")

    progress = data.get("relative_progress_scorecard") or {}
    historical = progress.get("historical") or {}
    current = progress.get("current") or {}
    deltas = progress.get("deltas") or {}
    for version_name, version_scores in (("historical", historical), ("current", current)):
        for dim in dimensions:
            if not _finite_number(version_scores.get(dim)):
                errors.append(f"relative_progress_scorecard.{version_name}.{dim} must be a finite number")

    expected_weighted_delta = 0.0
    comparable_deltas = True
    for dim in dimensions:
        old = historical.get(dim)
        new = current.get(dim)
        delta = deltas.get(dim)
        if not _finite_number(delta):
            errors.append(f"relative_progress_scorecard.deltas.{dim} must be a finite number")
            comparable_deltas = False
            continue
        if _finite_number(old) and _finite_number(new):
            if not math.isclose(delta, new - old, rel_tol=1e-6, abs_tol=1e-6):
                errors.append(f"relative_progress_scorecard.deltas.{dim} must equal current - historical")
        else:
            comparable_deltas = False
        weight = weights.get(dim)
        if _finite_number(weight):
            expected_weighted_delta += delta * weight

    weighted_delta = progress.get("weighted_delta")
    if not _finite_number(weighted_delta):
        errors.append("relative_progress_scorecard.weighted_delta must be a finite number")
    elif comparable_deltas and not math.isclose(weighted_delta, expected_weighted_delta, rel_tol=1e-6, abs_tol=1e-6):
        errors.append("relative_progress_scorecard.weighted_delta does not match the frozen weights and deltas")
    classification = progress.get("classification")
    if classification not in PROGRESS_CLASSES:
        errors.append("relative_progress_scorecard.classification must be regressed, unchanged, or improved")
    thresholds = contract.get("thresholds")
    progress_thresholds = thresholds if isinstance(thresholds, dict) else {}
    lower = progress_thresholds.get("regressed_below", 0)
    upper = progress_thresholds.get("improved_above", 0)
    if not all(_finite_number(value) for value in (lower, upper)) or not lower <= 0 <= upper:
        errors.append("progress thresholds must be finite numbers with regressed_below <= 0 <= improved_above")
    elif _finite_number(weighted_delta) and classification in PROGRESS_CLASSES:
        expected_class = "regressed" if weighted_delta < lower else "improved" if weighted_delta > upper else "unchanged"
        if classification != expected_class:
            errors.append(f"relative_progress_scorecard.classification must be {expected_class} for its weighted delta and frozen thresholds")

    readiness = data.get("absolute_readiness_scorecard") or {}
    readiness_scores = readiness.get("current_dimension_scores") or {}
    readiness_rubric = readiness.get("rubric")
    readiness_dimensions = dimensions
    if readiness_rubric == "generic-7":
        readiness_dimensions = [row[0] for row in _canonical_criteria()]
        if set(readiness_scores) != set(readiness_dimensions):
            errors.append("generic-7 readiness must use exactly the canonical keys; historical dimensions stay frozen")
    elif readiness_rubric == "external":
        readiness_dimensions = readiness.get("dimensions") or []
        if not isinstance(readiness_dimensions, list) or not readiness_dimensions or not all(_nonempty(item) for item in readiness_dimensions):
            errors.append("external readiness requires its own nonempty dimensions list")
            readiness_dimensions = []
    elif readiness_rubric is not None:
        errors.append("absolute_readiness_scorecard.rubric must be generic-7 or external when supplied")
    for dim in readiness_dimensions:
        value = readiness_scores.get(dim)
        if readiness_rubric == "generic-7":
            if not _valid_score(value, 5):
                errors.append(f"absolute_readiness_scorecard.current_dimension_scores.{dim} must be 1-5, N/A, or not assessed")
        elif not _finite_number(value):
            errors.append(f"absolute_readiness_scorecard.current_dimension_scores.{dim} must be a finite number")
    for field in ("scale", "stance", "threshold", "evidence_standard"):
        if not _nonempty(readiness.get(field)):
            errors.append(f"absolute_readiness_scorecard.{field} is required")
    if readiness_rubric == "generic-7" and not _valid_score(readiness.get("overall_score"), 10):
        errors.append("generic-7 readiness overall_score must be an integer 1-10, N/A, or not assessed")
    elif readiness_rubric != "generic-7" and not _finite_number(readiness.get("overall_score")):
        errors.append("absolute_readiness_scorecard.overall_score must be a finite number")

    if not _nonempty(data.get("confidence_and_comparability")):
        errors.append("confidence_and_comparability is required and must be reported separately")

    issues = data.get("issues")
    if not isinstance(issues, list):
        errors.append("issues must be a list")
        issues = []

    valid_issues = []
    for index, issue in enumerate(issues):
        label = issue.get("id") or f"issue[{index}]"
        origin = issue.get("origin")
        applies_to = issue.get("applies_to")
        status = issue.get("status")
        affected = issue.get("affected_dimensions") or []
        if origin not in ORIGINS:
            errors.append(f"{label}: invalid origin {origin!r}")
        if applies_to not in {"historical", "current", "both"}:
            errors.append(f"{label}: applies_to must be historical, current, or both")
        if status not in STATUSES:
            errors.append(f"{label}: invalid comparative status {status!r}")
        if not affected or any(dim not in dimensions for dim in affected):
            errors.append(f"{label}: affected_dimensions must use the frozen contract")
        if not _nonempty(issue.get("evidence")):
            errors.append(f"{label}: evidence anchor is required")
        if origin == "previously_undetected" and applies_to != "both":
            errors.append(f"{label}: a previously undetected latent issue must apply to both versions")
        effect = issue.get("score_effect") or {}
        if origin == "external_standard_change" and any(effect.get(key, 0) for key in ("historical", "current")):
            errors.append(f"{label}: an external standard change cannot alter the frozen comparison scores")
        valid_issues.append(issue)

    for dim in dimensions:
        old = historical.get(dim)
        new = current.get(dim)
        if not _finite_number(old) or not _finite_number(new) or new >= old:
            continue
        traced = []
        for issue in valid_issues:
            effect = issue.get("score_effect") or {}
            if (
                issue.get("origin") in CURRENT_NEGATIVE_ORIGINS
                and issue.get("applies_to") in {"current", "both"}
                and dim in (issue.get("affected_dimensions") or [])
                and _finite_number(effect.get("current"))
                and effect["current"] < 0
                and _nonempty(issue.get("evidence"))
            ):
                traced.append(issue.get("id", "unknown"))
        if not traced:
            errors.append(f"relative_progress_scorecard.current.{dim} decreased without a traceable current-version regression or newly revealed evidence")

    return errors


def main() -> int:
    # Standalone reports and redirected diagnostics use UTF-8 on every platform.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="strict")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", help="JSON comparison path, or Markdown with --report; omit to read stdin")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--report", action="store_true", help="validate adaptive Markdown review structure instead of JSON comparison data")
    parser.add_argument("--mode", choices=("scientific", "full", "writing", "version-comparison"), default="scientific")
    parser.add_argument("--detail", choices=("detailed", "brief"), default="detailed")
    parser.add_argument("--no-scores", action="store_true", help="expect qualitative generic judgments instead of numeric quality ratings")
    parser.add_argument("--rubric", choices=("generic-7", "external"), default="generic-7", help="external skips optional generic rating checks")
    args = parser.parse_args()
    try:
        if args.report:
            markdown = _read_utf8(args.path)
            errors = validate_report(markdown, mode=args.mode, detail=args.detail, no_scores=args.no_scores, rubric=args.rubric)
        else:
            data = _read(args.path)
            errors = validate(data)
    except (OSError, ValueError) as exc:
        errors = [f"input error: {exc}"]

    result = {"valid": not errors, "error_count": len(errors), "errors": errors}
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if args.report:
            print("PASS: checked report structure is consistent (scientific quality not verified)." if not errors else "FAIL: report structure is inconsistent.")
        else:
            print("PASS: version comparison is internally consistent." if not errors else "FAIL: version comparison is inconsistent.")
        for error in errors:
            print(f"- {error}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
