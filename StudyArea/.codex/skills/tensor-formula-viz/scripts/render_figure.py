#!/usr/bin/env python3
"""Compile a standalone XeLaTeX tensor figure and export verified artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.etree import ElementTree


REQUIRED_TOOLS = ("xelatex", "pdftocairo", "pdfinfo")
STRICT_LOG_PATTERNS = (
    re.compile(r"Overfull \\[hv]box"),
    re.compile(r"Missing character:"),
)


class RenderError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command: list[str], *, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        combined = (result.stdout + "\n" + result.stderr).strip().splitlines()
        excerpt = "\n".join(combined[-80:])
        raise RenderError(f"command failed ({result.returncode}): {' '.join(command)}\n{excerpt}")
    return result


def tool_version(command: list[str]) -> str:
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    output = (result.stdout + "\n" + result.stderr).strip().splitlines()
    return output[0] if output else "unknown"


def png_dimensions(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise RenderError(f"invalid PNG header: {path}")
    return struct.unpack(">II", header[16:24])


def pdf_page_count(path: Path) -> int:
    info = run(["pdfinfo", str(path)]).stdout
    match = re.search(r"^Pages:\s+(\d+)\s*$", info, flags=re.MULTILINE)
    if not match:
        raise RenderError("pdfinfo did not report a page count")
    return int(match.group(1))


def validate_svg(path: Path) -> None:
    try:
        root = ElementTree.parse(path).getroot()
    except ElementTree.ParseError as exc:
        raise RenderError(f"invalid SVG XML: {exc}") from exc
    if not root.tag.endswith("svg"):
        raise RenderError(f"unexpected SVG root element: {root.tag}")


def artifact_record(path: Path) -> dict[str, Any]:
    record: dict[str, Any] = {
        "path": str(path),
        "bytes": path.stat().st_size,
        "sha256": sha256(path),
    }
    if path.suffix.lower() == ".png":
        width, height = png_dimensions(path)
        record["width_px"] = width
        record["height_px"] = height
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Standalone .tex source")
    parser.add_argument("--output-dir", type=Path, required=True, help="Artifact output directory")
    parser.add_argument("--dpi", type=int, default=220, help="PNG resolution (default: 220)")
    parser.add_argument("--strict", action="store_true", help="Reject overfull boxes and missing glyphs")
    parser.add_argument("--force", action="store_true", help="Replace artifacts with the same stem")
    args = parser.parse_args()

    try:
        source = args.source.resolve(strict=True)
        if source.suffix.lower() != ".tex":
            raise RenderError("source must have a .tex extension")
        if args.dpi < 72 or args.dpi > 600:
            raise RenderError("dpi must be between 72 and 600")

        tools: dict[str, str] = {}
        for name in REQUIRED_TOOLS:
            path = shutil.which(name)
            if not path:
                raise RenderError(f"required tool not found: {name}")
            tools[name] = path

        output_dir = args.output_dir.resolve()
        stem = source.stem
        paths = {
            "pdf": output_dir / f"{stem}.pdf",
            "svg": output_dir / f"{stem}.svg",
            "white_png": output_dir / f"{stem}-white.png",
            "transparent_png": output_dir / f"{stem}-transparent.png",
            "build_log": output_dir / f"{stem}-build.log",
            "receipt": output_dir / f"{stem}-receipt.json",
        }
        collisions = [str(path) for path in paths.values() if path.exists()]
        if collisions and not args.force:
            raise RenderError("refusing to overwrite existing artifacts; pass --force:\n" + "\n".join(collisions))
        output_dir.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix="tensor-formula-viz-") as temp_name:
            build_dir = Path(temp_name)
            command = [
                tools["xelatex"],
                "-no-shell-escape",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-file-line-error",
                f"-output-directory={build_dir}",
                source.name,
            ]
            for _ in range(2):
                run(command, cwd=source.parent)

            built_pdf = build_dir / f"{stem}.pdf"
            built_log = build_dir / f"{stem}.log"
            if not built_pdf.exists() or not built_log.exists():
                raise RenderError("XeLaTeX did not produce the expected PDF and log")

            log_text = built_log.read_text(encoding="utf-8", errors="replace")
            strict_warnings = [
                line.strip()
                for line in log_text.splitlines()
                if any(pattern.search(line) for pattern in STRICT_LOG_PATTERNS)
            ]
            shutil.copy2(built_log, paths["build_log"])
            if args.strict and strict_warnings:
                raise RenderError("strict LaTeX checks failed:\n" + "\n".join(strict_warnings))
            shutil.copy2(built_pdf, paths["pdf"])

        pages = pdf_page_count(paths["pdf"])
        if pages != 1:
            raise RenderError(f"standalone figure must have exactly one page; got {pages}")

        run([tools["pdftocairo"], "-svg", str(paths["pdf"]), str(paths["svg"])])
        run(
            [
                tools["pdftocairo"],
                "-png",
                "-singlefile",
                "-r",
                str(args.dpi),
                str(paths["pdf"]),
                str(paths["white_png"].with_suffix("")),
            ]
        )
        run(
            [
                tools["pdftocairo"],
                "-png",
                "-singlefile",
                "-transp",
                "-r",
                str(args.dpi),
                str(paths["pdf"]),
                str(paths["transparent_png"].with_suffix("")),
            ]
        )

        validate_svg(paths["svg"])
        white_dimensions = png_dimensions(paths["white_png"])
        transparent_dimensions = png_dimensions(paths["transparent_png"])
        if white_dimensions != transparent_dimensions:
            raise RenderError("white and transparent PNG dimensions differ")

        receipt = {
            "schema_version": 1,
            "status": "ok",
            "rendered_at": datetime.now(timezone.utc).isoformat(),
            "source": str(source),
            "source_sha256": sha256(source),
            "strict": args.strict,
            "dpi": args.dpi,
            "page_count": pages,
            "strict_log_findings": strict_warnings,
            "tools": {
                "xelatex": tool_version([tools["xelatex"], "--version"]),
                "pdftocairo": tool_version([tools["pdftocairo"], "-v"]),
                "pdfinfo": tool_version([tools["pdfinfo"], "-v"]),
            },
            "artifacts": {
                key: artifact_record(path)
                for key, path in paths.items()
                if key != "receipt"
            },
        }
        paths["receipt"].write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
        return 0
    except (OSError, RenderError) as exc:
        print(f"render failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
