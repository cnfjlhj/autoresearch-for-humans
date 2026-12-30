"""Local fixtures for GATE_REPORT coverage. Browser integration is opt-in."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def make_poster(folder):
    """A two-figure synthetic document: no network, published paper or model."""
    figures = []
    imgs = []
    for i in (1, 2):
        fid = f"fixture{i}"
        path = folder / f"{fid}.svg"
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="400">'
                        f'<text x="20" y="120" font-size="48">Synthetic series {i}</text></svg>')
        figures.append(dict(asset_id=fid, file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            from_paper=True, natural_px=[800, 400], page=i, dpi=300, bbox=[0, 0, 192, 96]))
        imgs.append(f'<img src="{path.name}" data-source="paper" data-asset-id="{fid}" alt="{fid}">')
    (folder / "manifest.json").write_text(json.dumps({"figures": figures}))
    page = folder / "poster.html"
    page.write_text('''<!doctype html><meta charset="utf-8"><title>Local QA fixture</title><style>
@page { size: 10in 6in; margin: 0; }
/* ===== DESIGN TOKENS ===== */
:root { --accent:#2d5f8b; --gold:#c9a24a; --font-serif:Georgia,serif; --font-sans:Arial,sans-serif; }
/* ===== END DESIGN TOKENS ===== */
* {box-sizing:border-box} body,h1 {margin:0} main {width:10in;height:6in;font-family:var(--font-serif)}
h1 {font-family:var(--font-sans)} img {width:280px} footer {margin-top:40px}
</style><main data-measure-role="poster"><h1>Local QA fixture</h1><section data-measure-role="column">
<article data-measure-role="card">''' + ''.join(imgs) + '''</article></section>
<footer data-measure-role="footer">Synthetic inputs; no scientific claim.</footer></main>''')
    return page


class PosterCoverage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.page = make_poster(self.folder)
        self.report = self.folder / "report.json"
        self.broken = self.folder / "incomplete"
        self.broken.mkdir()
        shutil.copy(SCRIPTS / "run_gates.py", self.broken)
        shutil.copytree(SCRIPTS / "_posterly", self.broken / "_posterly")

    def invoke(self, scripts, *flags):
        res = subprocess.run([sys.executable, str(scripts / "run_gates.py"), str(self.page),
                              "--report", str(self.report), "--manifest", str(self.folder / "manifest.json"),
                              *flags], capture_output=True, text=True, timeout=80)
        self.assertTrue(self.report.is_file(), res.stderr)
        return res.returncode, json.loads(self.report.read_text())

    def test_missing_children_do_not_pass_or_reuse_old_sidecars(self):
        stale = self.folder / "asset_check.json"
        stale.write_text('{"gate":"asset","status":"PASS","checks":[]}')
        code, r = self.invoke(self.broken)
        self.assertEqual((2, "NOT_RUN", 0), (code, r["overall"], r["hard_failures"]))
        self.assertTrue(all(g["status"] == "NOT_RUN" and g["summary"]["reason"] and not g["artifacts"]
                            for g in r["gates"]))
        self.assertTrue(stale.is_file())

    def test_mixed_execution_and_unavailability(self):
        shutil.copy(SCRIPTS / "poster_check.py", self.broken)
        code, r = self.invoke(self.broken, "--no-render", "--strict-polish")
        self.assertEqual((2, "PARTIAL"), (code, r["overall"]))
        self.assertEqual([g["status"] for g in r["gates"]],
                         ["PASS", "NOT_RUN", "NOT_RUN", "SKIPPED", "SKIPPED"])
        self.assertEqual(r["gates"][-1]["severity"], "hard")

    def test_source_only_and_hero_forwarding(self):
        code, r = self.invoke(SCRIPTS, "--no-render", "--hero")
        self.assertEqual((2, "PARTIAL"), (code, r["overall"]))
        self.assertEqual([g["status"] for g in r["gates"]],
                         ["PASS", "PARTIAL", "PARTIAL", "SKIPPED", "SKIPPED"])
        self.assertIn("--hero", r["gates"][2]["command"])

    def test_fail_fast_skips_remaining_gates_deliberately(self):
        self.page.write_text('<img src="missing.png">')
        code, r = self.invoke(SCRIPTS, "--fail-fast")
        self.assertEqual((1, "FAIL", 1), (code, r["overall"], r["hard_failures"]))
        self.assertEqual([g["status"] for g in r["gates"]], ["FAIL"] + ["SKIPPED"] * 4)
        self.assertTrue(all("fail-fast" in g["summary"]["skipped"] for g in r["gates"][1:]))

    def test_all_scheduled_skips_and_optional_vs_required_polish(self):
        # Per-gate fault injection distinguishes an advisory omission from a
        # missing required check, without making a browser failure a poster failure.
        sys.path.insert(0, str(SCRIPTS))
        try:
            import run_gates as gates
        finally:
            sys.path.remove(str(SCRIPTS))
        for all_skipped, strict, expected in [(True, False, "SKIPPED"), (False, False, "PASS"),
                                              (False, True, "PARTIAL")]:
            opts = gates.build_parser().parse_args([str(self.page)])
            opts.strict_polish = strict
            def fixture(gate, *args):
                entry = gates._skipped(gate, opts, "explicit fixture skip")
                if not all_skipped:
                    entry["status"] = "NOT_RUN" if gate == "polish" else "PASS"
                return entry
            with self.subTest(strict=strict, all_skipped=all_skipped), patch.object(gates, "run_gate", fixture):
                report = gates.run_all(self.page, opts)
                self.assertEqual(report["overall"], expected)
                self.assertEqual(report["hard_failures"], 0)

    def test_silent_child_is_not_a_verdict(self):
        for file in ("poster_check.py", "style_check.py", "asset_check.py"):
            (self.broken / file).write_text("pass\n")
        code, r = self.invoke(self.broken)
        self.assertEqual((code, r["overall"]), (2, "NOT_RUN"))

    @unittest.skipUnless(os.environ.get("POSTER_TEST_CHROMIUM"), "requires an available local Chromium")
    def test_all_hard_checks_really_execute(self):
        code, r = self.invoke(SCRIPTS)
        self.assertEqual((0, "PASS"), (code, r["overall"]), r)
        self.assertEqual([g["status"] for g in r["gates"][:4]], ["PASS"] * 4)
        self.assertIn("spread =", r["gates"][3]["summary"]["tail"])


if __name__ == "__main__":
    unittest.main()
