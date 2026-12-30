"""Check actual native XML, not the appearance of the slide in Office."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from lxml import etree as E

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/inject_omml.py"
spec = importlib.util.spec_from_file_location("inject_omml", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
NS = mod.NS
SLIDE = "ppt/slides/slide1.xml"
NOTES = "ppt/notesSlides/notesSlide1.xml"
FORMULA = {"id": "avg", "latex": r"\frac{a+b}{2}", "render": "omml"}


def text_run(text, **props):
    run = E.Element(E.QName(NS["a"], "r"))
    E.SubElement(run, E.QName(NS["a"], "rPr"), props)
    E.SubElement(run, E.QName(NS["a"], "t")).text = text
    return run


class TestInjection(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src, self.out = self.root / "input.pptx", self.root / "output.pptx"
        self.notes = b'<notes>Speaker note: averages are not causal effects.</notes>'

    def make_deck(self, runs):
        slide = E.Element(E.QName(NS["p"], "sld"), nsmap={"p": NS["p"], "a": NS["a"]})
        E.SubElement(slide, E.QName(NS["a"], "p")).extend(runs)
        with ZipFile(self.src, "w") as z:
            z.writestr(SLIDE, E.tostring(slide))
            z.writestr(NOTES, self.notes)

    def invoke(self, formulas, dest=None):
        path = self.root / "formulas.json"
        path.write_text(json.dumps(formulas))
        return subprocess.run([sys.executable, str(SCRIPT), str(self.src), str(path), str(dest or self.out)],
                              capture_output=True, text=True, timeout=35)

    @unittest.skipUnless(mod._check_pandoc(), "requires local pandoc for real OMML")
    def test_segmented_repeated_and_styled_surrounding_runs(self):
        br = E.Element(E.QName(NS["a"], "br"))
        self.make_deck([text_run("Intro ", u="sng"), br, text_run("a {{M", b="1"),
                        E.Element(E.QName(NS["a"], "pPr")),  # also emitted between PptxGenJS runs
                        text_run("ATH:a"), text_run("vg}} and {{MATH:avg}} end", i="1")])
        result = self.invoke([FORMULA], self.src)
        self.assertEqual(result.returncode, 0, result.stderr)
        with ZipFile(self.src) as z:
            tree = E.fromstring(z.read(SLIDE))
            self.assertEqual(len(tree.xpath("//a14:m//m:oMath/m:f", namespaces=NS)), 2)
            self.assertEqual(tree.xpath("//a:t/text()", namespaces=NS), ["Intro ", "a ", " and ", " end"])
            self.assertEqual(tree.xpath("//a:r[a:rPr/@b='1']/a:t/text()", namespaces=NS), ["a "])
            self.assertEqual(tree.xpath("//a:r[a:rPr/@i='1']/a:t/text()", namespaces=NS), [" and ", " end"])
            self.assertEqual(tree.xpath("count(//a:r[a:rPr/@u='sng']/following-sibling::*[1][self::a:br])", namespaces=NS), 1)
            self.assertEqual(z.read(NOTES), self.notes)

    @unittest.skipUnless(mod._check_pandoc(), "requires local pandoc")
    def test_failures_do_not_replace_an_existing_deck(self):
        self.make_deck([text_run("{{MATH:avg}}")])
        good = self.invoke([FORMULA]); self.assertEqual(good.returncode, 0, good.stderr)
        prior = self.out.read_bytes()
        for runs, formulas, reason in [
            ([text_run("{{MATH:avg}}")], [FORMULA, dict(FORMULA, id="absent")], "absent"),
            ([text_run("plain")], [FORMULA], "missing expected"),
            ([text_run("{{MATH:avg}} {{MATH:unknown}}")], [FORMULA], "unknown"),
            ([text_run("{{MATH:avg")], [FORMULA], "leftover"),
            ([text_run("{{MA"), E.Element(E.QName(NS['a'], 'br')), text_run("TH:avg}}")], [FORMULA], "leftover"),
            ([text_run("{{MATH:avg}}")], [FORMULA, FORMULA], "duplicate"),
            ([text_run("{{MATH:avg}}")], [dict(FORMULA, latex="")], "missing LaTeX"),
            ([text_run("{{MATH:avg}}")], [dict(FORMULA, latex=r"\doesnotexistxyz")], "no valid OMML"),
        ]:
            with self.subTest(reason=reason):
                self.make_deck(runs)
                res = self.invoke(formulas)
                self.assertEqual(res.returncode, 1, res.stderr)
                self.assertIn(reason, res.stderr)
                self.assertEqual(self.out.read_bytes(), prior)

    def test_image_only_is_an_explicit_skip_unless_a_placeholder_remains(self):
        self.make_deck([text_run("no OMML")])
        res = self.invoke([dict(FORMULA, render="image")])
        self.assertEqual(res.returncode, 2)
        self.assertIn("SKIPPED", res.stderr)
        self.assertFalse(self.out.exists())
        self.make_deck([text_run("{{MATH:avg}}")])
        res = self.invoke([dict(FORMULA, render="image")])
        self.assertEqual(res.returncode, 1)
        self.assertIn("unresolved", res.stderr)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
