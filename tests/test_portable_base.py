"""Offline smoke tests for the two-system portable snapshot."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RW = ROOT / "ResearchWorld"
SA = ROOT / "StudyArea"
CLI = SA / "knowledge-map" / "knowledge-relations.mjs"

class PortableBaseTests(unittest.TestCase):
    def test_original_roster_and_views(self):
        roster = json.loads((RW / "core/skill-exposure.json").read_text())
        names = set(roster["defaultExposed"] + roster["hiddenByDefault"])
        self.assertEqual(len(names), 26)
        for name in names:
            self.assertTrue((RW / "projects/_shared/skills" / name / "SKILL.md").is_file())
        self.assertEqual(len(list((SA / ".codex/skills").glob("*/SKILL.md"))), 9)
        self.assertTrue((SA / "tools/skill-snapshots/paper2html/SKILL.md").is_file())
        for view in (ROOT / "skills", ROOT / ".agents/skills"):
            for p in view.iterdir():
                # Check symlinks where supported; on plain-file checkout use the catalog.
                if p.is_symlink():
                    self.assertTrue((p / "SKILL.md").is_file(), p)
        self.assertTrue((RW / "core/purpose.md").is_file())
        self.assertTrue((RW / "core/constitution.md").is_file())

    @unittest.skipUnless(shutil.which("node"), "Node.js not installed")
    def test_local_relations_and_public_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            store = str(Path(d) / "relations.jsonl")
            env = dict(os.environ)
            env.pop("STUDYAREA_BLOG_ROOT", None)
            def run(*args, check=True):
                return subprocess.run(["node", str(CLI), *args, "--store="+store],
                    capture_output=True, text=True, check=check, env=env)
            self.assertEqual(json.loads(run("suggest","--query=reward").stdout), [])
            run("register","--id=a","--title=Reward design","--summary=learning")
            run("register","--id=b","--title=Credit assignment","--summary=reward")
            run("link","--from=a","--to=b","--kind=complementary","--source-evidence=summary","--target-evidence=summary")
            self.assertEqual(len(json.loads(run("suggest","--query=reward").stdout)), 2)
            edge = json.loads(run("show","--id=a").stdout)[0]
            self.assertEqual(edge["kind"], "complementary")
            self.assertFalse(edge["publicCandidate"])
            self.assertNotEqual(run("sync-public",check=False).returncode, 0)

if __name__ == "__main__":
    unittest.main()
