"""Scoped Markdown and numeric version-comparison regressions (local only)."""

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_version_comparison.py"
spec = importlib.util.spec_from_file_location("validator", SCRIPT)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

# This original no-score repro previously failed on the missing template file.
MINIMAL = """# Independent scientific review

The manuscript excerpt makes an explicit empirical claim. Review scope is the supplied excerpt; no score is requested.

The claim is not established by the shown observation alone. This is a limited evidence assessment, not a complete paper verdict.
"""


class VersionComparisonTests(unittest.TestCase):
    def test_markdown_validation_runs_without_any_reference_directory(self):
        with tempfile.TemporaryDirectory() as td:
            script = shutil.copyfile(SCRIPT, Path(td) / SCRIPT.name)
            result = subprocess.run(
                [sys.executable, "-B", script, "--report", "--no-scores"],
                input=MINIMAL, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("scientific quality not verified", result.stdout)

    def test_optional_markdown_structure_is_checked_without_section_quota(self):
        valid = MINIMAL + "\n## P1: Limited support\nEvidence: Figure 2\nSee [P1].\n"
        self.assertEqual(validator.validate_report(valid, mode="version-comparison"), [])
        errors = validator.validate_report(valid + "\n### P1: Duplicate\nSee [P99].\nOverall: 0\n")
        self.assertTrue(any("duplicate finding" in error for error in errors))
        self.assertTrue(any("undefined finding" in error for error in errors))
        self.assertTrue(any("Overall" in error for error in errors))
        self.assertTrue(validator.validate_report("# Only a title\n\n<!-- hidden -->"))

    def test_json_generic_readiness_and_score_decrease_provenance(self):
        readiness = {key: "not assessed" for key in (
            "novelty", "soundness", "evidence", "significance", "clarity", "reproducibility", "ethics_limitations",
        )}
        data = {
            "contract": {"id": "fixture", "venue": "example", "scale": "1–5", "dimensions": ["original"],
                         "weights": {"original": 1}, "reviewer_roles": ["internal"],
                         "thresholds": {"readiness": 3}, "evidence_standard": "fixture"},
            "relative_progress_scorecard": {"historical": {"original": 3}, "current": {"original": 2},
                                             "deltas": {"original": -1}, "weighted_delta": -1,
                                             "classification": "regressed"},
            "absolute_readiness_scorecard": {"rubric": "generic-7", "current_dimension_scores": readiness,
                                              "scale": "1–10", "overall_score": "not assessed", "stance": "scoped",
                                              "threshold": "fixture only", "evidence_standard": "fixture"},
            "confidence_and_comparability": "Same historical rubric.",
            "issues": [{"id": "P1", "origin": "revision_regression", "status": "unresolved",
                        "applies_to": "current", "affected_dimensions": ["original"],
                        "evidence": "Fixture excerpt changed", "score_effect": {"current": -1}}],
        }
        self.assertEqual(validator.validate(data), [])
        data["issues"].clear()
        data["relative_progress_scorecard"]["deltas"]["original"] = 0
        errors = validator.validate(data)
        self.assertTrue(any("equal current - historical" in error for error in errors))
        self.assertTrue(any("without a traceable" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
