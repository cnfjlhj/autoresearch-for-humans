#!/usr/bin/env python3
"""Unit tests for ResearchWorld exemplar_library.py."""
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import exemplar_library as lib


class TestExemplarLibrary(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.lib_dir = self.tmp / "writing-exemplars"
        self.source = self.tmp / "paper.txt"
        self.source.write_text("1 Introduction\nOriginal paper excerpt.\n", encoding="utf-8")
        self.card = self.tmp / "card.md"
        self.card.write_text(
            "# Example Paper\n\n"
            "## Story Pattern\nObserved problem redefinition in Section 1.\n\n"
            "## Reusable Techniques\nFrame the hidden assumption first.\n\n"
            "## Do-Not-Copy Boundary\nDo not copy phrasing or claims.\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self._tmp.cleanup()

    def test_register_and_problem_driven_query(self):
        res = lib.register(
            key="clm-2026",
            card=self.card,
            source=self.source,
            source_id="arXiv:2609.37725",
            source_version="v1",
            locations=["Section 1", "Section 4.1"],
            functions=["problem-redefinition", "unified-abstraction"],
            narrative_type="reformulation-driven",
            domain="ai-agent",
            research_judgment="not endorsed (low increment)",
            writing_judgment="worth learning",
            library_dir=self.lib_dir,
        )
        self.assertEqual(res["action"], "registered")
        q = lib.query(
            functions=["problem-redefinition"],
            narrative_type="reformulation-driven",
            library_dir=self.lib_dir,
        )
        self.assertEqual(q["total_matches"], 1)
        self.assertEqual(q["matches"][0]["id"], "clm-2026")
        self.assertEqual(q["matches"][0]["writing_judgment"], "worth learning")

    def test_rejects_unfinished_skeleton(self):
        bad = self.tmp / "bad.md"
        bad.write_text(
            "# Draft\n\n## Story Pattern\n[ANALYZE] pending\n\n"
            "## Reusable Techniques\nok\n\n## Do-Not-Copy Boundary\nok\n",
            encoding="utf-8",
        )
        with self.assertRaises(lib.LibraryError):
            lib.register(
                key="bad-card",
                card=bad,
                source=self.source,
                source_id="arXiv:0000.00000",
                source_version="v1",
                locations=["Section 1"],
                functions=["motivation"],
                library_dir=self.lib_dir,
            )

    def test_detects_stale_source_modification(self):
        lib.register(
            key="clm-2026",
            card=self.card,
            source=self.source,
            source_id="arXiv:2609.37725",
            source_version="v1",
            locations=["Section 1"],
            functions=["problem-redefinition"],
            library_dir=self.lib_dir,
        )
        self.source.write_text("1 Introduction\nUpdated text changing size.\n", encoding="utf-8")
        q = lib.query(functions=["problem-redefinition"], library_dir=self.lib_dir)
        self.assertEqual(q["total_matches"], 0)
        self.assertEqual(q["total_unavailable"], 1)
        self.assertIn("source changed", q["unavailable"][0]["reason"])


if __name__ == "__main__":
    unittest.main()
