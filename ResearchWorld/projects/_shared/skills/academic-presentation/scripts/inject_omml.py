#!/usr/bin/env python3
"""OMML formula injection: replace {{MATH:id}} placeholders in .pptx with native math.

Pipeline:
  1. PptxGenJS writes placeholder text: {{MATH:formula-id}}
  2. This script converts LaTeX→OMML via pandoc, then replaces placeholders
     in the .pptx XML with native PowerPoint math elements.

Usage:
  python inject_omml.py input.pptx formulas.json output.pptx
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from copy import deepcopy
from itertools import groupby
from pathlib import Path

try:
    from lxml import etree
except ImportError:
    print("NOT_RUN: lxml required", file=sys.stderr)
    sys.exit(2)

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "a14": "http://schemas.microsoft.com/office/drawing/2010/main",
}
for prefix, uri in NS.items():
    etree.register_namespace(prefix, uri)

PLACEHOLDER_RE = re.compile(r"\{\{MATH:([a-zA-Z0-9_-]+)\}\}")
A_NS = NS["a"]
A14_NS = NS["a14"]
MC_NS = NS["mc"]


def _resolve_pandoc() -> str | None:
    found = shutil.which("pandoc")
    if found:
        return found
    for cand in (
        Path.home() / "miniconda3/bin/pandoc",
        Path.home() / "anaconda3/bin/pandoc",
        Path.home() / ".local/bin/pandoc",
        Path("/opt/homebrew/bin/pandoc"),
        Path("/usr/local/bin/pandoc"),
    ):
        if cand.is_file() and os.access(cand, os.X_OK):
            return str(cand)
    try:
        import pypandoc
        p = pypandoc.get_pandoc_path()
        if p and Path(p).is_file():
            return p
    except Exception:
        pass
    return None


def _check_pandoc() -> bool:
    pandoc_bin = _resolve_pandoc()
    if not pandoc_bin:
        return False
    try:
        return subprocess.run([pandoc_bin, "--version"], capture_output=True, timeout=5).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def latex_to_omml(latex: str) -> etree._Element | None:
    """Convert LaTeX math to OMML via pandoc → docx → extract m:oMathPara/m:oMath."""
    pandoc_bin = _resolve_pandoc() or "pandoc"
    with tempfile.NamedTemporaryFile(suffix=".tex", mode="w", encoding="utf-8", delete=False) as f:
        f.write(f"$${latex}$$\n")
        tex_path = f.name
    docx_path = tex_path.replace(".tex", ".docx")
    try:
        r = subprocess.run(
            [pandoc_bin, "--fail-if-warnings", tex_path, "-f", "latex", "-t", "docx", "-o", docx_path],
            capture_output=True, text=True, timeout=15,
        )
        if r.returncode != 0:
            print(f"  pandoc error: {r.stderr[:300]}", file=sys.stderr)
            return None
        with zipfile.ZipFile(docx_path, "r") as zf:
            doc_xml = zf.read("word/document.xml")
        tree = etree.fromstring(doc_xml)
        maths = tree.findall(".//m:oMath", NS)
        if len(maths) != 1 or not len(maths[0]):
            return None
        parent = maths[0].getparent()
        return deepcopy(parent if parent.tag == f"{{{NS['m']}}}oMathPara" else maths[0])
    except Exception as e:
        print(f"  conversion error: {e}", file=sys.stderr)
        return None
    finally:
        Path(tex_path).unlink(missing_ok=True)
        Path(docx_path).unlink(missing_ok=True)


def _insert_text_before(run, text):
    if text:
        fragment = deepcopy(run)
        t = fragment.find("a:t", NS)
        t.text = text
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        run.addprevious(fragment)


def _replace_adjacent_runs(runs, math, injected):
    """Match in logical text; splice only overlapping runs, never across a break/field."""
    texts = [r.findtext("a:t", default="", namespaces=NS) for r in runs]
    matches = list(PLACEHOLDER_RE.finditer("".join(texts)))
    offset = 0
    for run, text in zip(runs, texts):
        end = offset + len(text)
        overlaps = [m for m in matches if m.start() < end and m.end() > offset]
        if overlaps:
            cursor = 0
            for m in overlaps:
                if m.start() >= offset:
                    fid = m.group(1)
                    if fid not in math:
                        raise ValueError(f"unresolved OMML placeholder: {fid}")
                    _insert_text_before(run, text[cursor:m.start()-offset])
                    wrapper = etree.Element(f"{{{A14_NS}}}m")
                    wrapper.append(deepcopy(math[fid]))
                    run.addprevious(wrapper)
                    injected[fid] += 1
                cursor = min(m.end(), end) - offset
            _insert_text_before(run, text[cursor:])
            run.getparent().remove(run)
        offset = end


def _ensure_namespaces(tree):
    """Ensure root element declares mc: and a14: namespaces."""
    root = tree
    nsmap = root.nsmap if hasattr(root, "nsmap") else {}
    need_rebuild = False
    new_nsmap = dict(nsmap)
    if "mc" not in nsmap and MC_NS not in nsmap.values():
        new_nsmap["mc"] = MC_NS
        need_rebuild = True
    if "a14" not in nsmap and A14_NS not in nsmap.values():
        new_nsmap["a14"] = A14_NS
        need_rebuild = True
    if need_rebuild:
        # lxml doesn't allow modifying nsmap after creation;
        # re-serialize and re-parse with updated namespaces
        xml_str = etree.tostring(tree, encoding="unicode")
        ns_decls = ""
        if "mc" not in nsmap:
            ns_decls += f' xmlns:mc="{MC_NS}"'
        if "a14" not in nsmap:
            ns_decls += f' xmlns:a14="{A14_NS}"'
        # Insert namespace declarations into root element
        root_tag_end = xml_str.index(">")
        # Check for self-closing or not
        if xml_str[root_tag_end - 1] == "/":
            insert_pos = root_tag_end - 1
        else:
            insert_pos = root_tag_end
        xml_str = xml_str[:insert_pos] + ns_decls + xml_str[insert_pos:]
        return etree.fromstring(xml_str.encode("utf-8"))
    return tree


def inject_omml_into_pptx(pptx_path: str, formulas: dict, output_path: str) -> dict:
    """Stage the whole package; never replace a prior output on incomplete coverage."""

    # Filter to omml-eligible formulas
    omml_formulas = {}
    for fid, fdata in formulas.items():
        render = fdata.get("render", "auto")
        mode = fdata.get("mode", "display")
        if render == "auto":
            render = "image" if mode == "paragraph" else "omml"
        if render == "omml":
            if not isinstance(fdata.get("latex"), str) or not fdata["latex"].strip():
                raise ValueError(f"missing LaTeX for OMML id: {fid}")
            omml_formulas[fid] = fdata
        elif render != "image":
            raise ValueError(f"unknown render mode for {fid}: {render}")

    if omml_formulas and not _check_pandoc():
        raise RuntimeError("NOT_RUN: pandoc is unavailable")
    math = {}
    for fid, formula in omml_formulas.items():
        math[fid] = latex_to_omml(formula["latex"])
        if math[fid] is None:
            raise ValueError(f"no valid OMML conversion for id: {fid}")

    injected = Counter()
    dest = Path(output_path)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        staged = Path(tmp) / "staged.pptx"
        with zipfile.ZipFile(pptx_path) as zin, zipfile.ZipFile(staged, "w") as zout:
            for info in zin.infolist():
                data = zin.read(info)
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", info.filename):
                    tree = etree.fromstring(data)
                    old_count = len(tree.findall(".//m:oMath", NS))
                    slide_ids = Counter()
                    for paragraph in tree.iter(f"{{{A_NS}}}p"):
                        # PptxGenJS may repeat a:pPr between otherwise adjacent runs.
                        content = [e for e in paragraph if e.tag != f"{{{A_NS}}}pPr"]
                        for tag, group in groupby(content, key=lambda e: e.tag):
                            if tag == f"{{{A_NS}}}r":
                                _replace_adjacent_runs(list(group), math, slide_ids)
                        remaining = "".join(paragraph.xpath(".//a:t/text()", namespaces=NS))
                        if "{{MATH:" in remaining:
                            raise ValueError(f"leftover placeholder in {info.filename}: {remaining}")
                    if slide_ids:
                        tree = _ensure_namespaces(tree)
                        data = etree.tostring(tree, xml_declaration=True, encoding="UTF-8", standalone=True)
                        if len(etree.fromstring(data).findall(".//m:oMath", NS)) != old_count + sum(slide_ids.values()):
                            raise ValueError(f"native OMML count mismatch in {info.filename}")
                        injected.update(slide_ids)
                zout.writestr(info, data)
            zout.comment = zin.comment

        missing = sorted(omml_formulas.keys() - injected.keys())
        if missing:
            raise ValueError("missing expected OMML placeholder(s): " + ", ".join(missing))
        if not injected:
            raise RuntimeError("SKIPPED: no OMML formulas requested; output unchanged")
        shutil.copymode(dest if dest.exists() else pptx_path, staged)
        os.replace(staged, dest)
    total = sum(injected.values())
    print(f"PASS: {total} injected, ids={dict(injected)} → {dest}")
    return {"success": total, "failed": 0, "skipped": len(formulas) - len(math)}


def main():
    if len(sys.argv) < 4:
        print("Usage: python inject_omml.py input.pptx formulas.json output.pptx")
        sys.exit(1)

    pptx_path, formulas_path, output_path = sys.argv[1:4]
    try:
        with open(formulas_path, encoding="utf-8") as f:
            formulas_list = json.load(f)
        if not isinstance(formulas_list, list):
            raise ValueError("expected an array of formulas")
        formulas = {}
        for item in formulas_list:
            fid = item.get("id") if isinstance(item, dict) else None
            if not isinstance(fid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", fid) or fid in formulas:
                raise ValueError(f"invalid or duplicate formula id: {fid!r}")
            formulas[fid] = item
        inject_omml_into_pptx(pptx_path, formulas, output_path)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    except (OSError, ValueError, zipfile.BadZipFile, etree.XMLSyntaxError) as exc:
        print(f"FAIL: {exc}; output unchanged", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
