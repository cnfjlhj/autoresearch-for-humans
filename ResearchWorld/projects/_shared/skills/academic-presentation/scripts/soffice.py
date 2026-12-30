#!/usr/bin/env python3
"""LibreOffice CLI wrapper for PPT→PDF conversion.

Usage: python soffice.py --headless --convert-to pdf input.pptx
Handles macOS/Linux path differences and AF_UNIX sandbox limitations.
"""
import os
from pathlib import Path
import subprocess
import sys


def find_soffice():
    """Find soffice binary across platforms."""
    candidates = [
        "soffice",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        "/usr/bin/soffice",
        "/usr/lib/libreoffice/program/soffice",
    ]
    for c in candidates:
        if os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    from shutil import which
    found = which("soffice")
    if found:
        return found
    return None


def is_wsl():
    try:
        with open("/proc/sys/kernel/osrelease", "r", encoding="utf-8") as handle:
            return "microsoft" in handle.read().lower()
    except OSError:
        return False


def find_powershell():
    """Locate powershell.exe: PATH first, then standard WSL interop paths."""
    from shutil import which

    found = which("powershell.exe")
    if found:
        return found
    candidates = [
        "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe",
        "/mnt/c/Windows/SysWOW64/WindowsPowerShell/v1.0/powershell.exe",
    ]
    for candidate in candidates:
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    raise FileNotFoundError(
        "powershell.exe not found on PATH or in standard WSL interop paths"
    )


def parse_pdf_convert_args(argv):
    outdir = None
    input_file = None
    for idx, arg in enumerate(argv):
        if arg == "--outdir" and idx + 1 < len(argv):
            outdir = argv[idx + 1]
    for arg in reversed(argv):
        if not arg.startswith("-"):
            input_file = arg
            break
    wants_pdf = "--convert-to" in argv and "pdf" in argv
    if not wants_pdf or not outdir or not input_file:
        return None
    return outdir, input_file


def export_with_powerpoint(argv):
    parsed = parse_pdf_convert_args(argv)
    if not parsed:
        print("Error: PowerPoint fallback only supports '--convert-to pdf --outdir DIR input.pptx'", file=sys.stderr)
        return 1

    outdir, input_file = parsed
    input_path = os.path.abspath(input_file)
    output_path = os.path.join(os.path.abspath(outdir), f"{Path(input_path).stem}.pdf")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    try:
        input_win = subprocess.run(
            ["wslpath", "-w", input_path],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        output_win = subprocess.run(
            ["wslpath", "-w", output_path],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except subprocess.CalledProcessError as exc:
        print(exc.stderr or str(exc), file=sys.stderr)
        return exc.returncode or 1

    ps_script = rf"""
$ErrorActionPreference = 'Stop'
$inputPath = '{input_win}'
$outputPath = '{output_win}'
$ppt = $null
$presentation = $null
try {{
    $ppt = New-Object -ComObject PowerPoint.Application
    $presentation = $ppt.Presentations.Open($inputPath, $false, $false, $false)
    $presentation.SaveAs($outputPath, 32)
}} finally {{
    if ($presentation -ne $null) {{ $presentation.Close() }}
    if ($ppt -ne $null) {{ $ppt.Quit() }}
}}
"""
    result = subprocess.run(
        [find_powershell(), "-NoProfile", "-Command", ps_script],
        capture_output=True,
        timeout=180,
    )
    for stream, target in ((result.stdout, sys.stdout), (result.stderr, sys.stderr)):
        if not stream:
            continue
        try:
            text = stream.decode("utf-8")
        except UnicodeDecodeError:
            try:
                text = stream.decode("gbk")
            except UnicodeDecodeError:
                text = stream.decode("utf-8", errors="replace")
        print(text, file=target, end="" if text.endswith("\n") else "\n")
    if result.returncode == 0 and os.path.isfile(output_path):
        print(f"Converted via Windows PowerPoint: {output_path}")
        return 0
    return result.returncode or 1


def main():
    soffice = find_soffice()
    if not soffice:
        if is_wsl():
            sys.exit(export_with_powerpoint(sys.argv[1:]))
        print("Error: LibreOffice (soffice) not found", file=sys.stderr)
        sys.exit(1)

    args = [soffice] + sys.argv[1:]
    skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    skills_dir = os.path.dirname(skill_root)
    agent_home = os.path.dirname(skills_dir)
    profile_dir = os.path.join(agent_home, "soffice_profile")
    os.makedirs(profile_dir, exist_ok=True)
    args.insert(1, f"-env:UserInstallation=file://{profile_dir}")

    result = subprocess.run(args, capture_output=True, text=True, timeout=120)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
