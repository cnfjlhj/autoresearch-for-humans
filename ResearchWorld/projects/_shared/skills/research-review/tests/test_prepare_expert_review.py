#!/usr/bin/env python3
"""Unit tests for host-agnostic prepare_expert_review.py."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prepare_expert_review as expert


class TestPrepareExpertReview(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.paper = self.tmp / "paper.tex"
        self.paper.write_text("Line 1: Abstract\nLine 2: Method\nLine 3: Results\n", encoding="utf-8")
        self.policy = self.tmp / "constitution.md"
        self.policy.write_text("# Research Principles\nBe honest.\n", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_off_disabled_without_explicit(self):
        res = expert.prepare_expert_review(
            self.paper,
            independent_review="off",
            available_models=["claude-opus-4.6"],
            context_isolation=True,
        )
        self.assertEqual(res["status"], "disabled")

    def test_concept_not_applicable(self):
        res = expert.prepare_expert_review(
            self.paper,
            mode="concept",
            independent_review="on",
            available_models=["claude-opus-4.6"],
            context_isolation=True,
        )
        self.assertEqual(res["status"], "not_applicable")

    def test_requires_context_isolation(self):
        res = expert.prepare_expert_review(
            self.paper,
            independent_review="on",
            available_models=["claude-opus-4.6"],
            context_isolation=False,
        )
        self.assertEqual(res["status"], "unavailable")

    def test_host_agnostic_model_selection_no_gpt6_hardcode(self):
        res = expert.prepare_expert_review(
            self.paper,
            independent_review="on",
            available_models=["claude-opus-4.6", "gemini-3.1-pro"],
            context_isolation=True,
            runtime="pi",
            effort="high",
            options={},
            policy_files=[self.policy],
        )
        self.assertEqual(res["status"], "ready")
        self.assertEqual(res["request"]["model"], "claude-opus-4.6")
        self.assertTrue(res["reuse_identity_complete"])
        self.assertEqual(len(res["request"]["policies"]), 1)

    def test_explicit_model_no_silent_substitution(self):
        res = expert.prepare_expert_review(
            self.paper,
            independent_review="on",
            available_models=["claude-opus-4.6"],
            model="gpt-6.1-sol",
            context_isolation=True,
        )
        self.assertEqual(res["status"], "unavailable")
        self.assertIn("silently substitute", res["reason"])

    def test_auto_trigger_reason_withheld_from_request_and_fingerprint(self):
        res1 = expert.prepare_expert_review(
            self.paper,
            independent_review="auto",
            trigger="unresolved-judgment",
            reason="Lead reviewer suspects baseline leak",
            available_models=["gemini-3.1-pro"],
            context_isolation=True,
            language="en",
        )
        res2 = expert.prepare_expert_review(
            self.paper,
            independent_review="auto",
            trigger="unresolved-judgment",
            reason="Different private reason",
            available_models=["gemini-3.1-pro"],
            context_isolation=True,
            language="en",
        )
        self.assertEqual(res1["status"], "ready")
        self.assertNotIn("baseline leak", json.dumps(res1["request"]))
        self.assertEqual(res1["fingerprint"], res2["fingerprint"])

    def test_max_input_chars_prevents_silent_truncation(self):
        res = expert.prepare_expert_review(
            self.paper,
            independent_review="on",
            available_models=["claude-opus-4.6"],
            context_isolation=True,
            max_input_chars=50,
        )
        self.assertEqual(res["status"], "unavailable")
        self.assertIn("truncating", res["reason"])

    def test_focus_locations_and_reuse_verification(self):
        prepared = expert.prepare_expert_review(
            self.paper,
            independent_review="on",
            available_models=["claude-opus-4.6"],
            context_isolation=True,
            runtime="pi",
            effort="xhigh",
            options={},
            policy_files=[self.policy],
            focus_locations=[{"path": str(self.paper), "start_line": 1, "end_line": 2}],
        )
        self.assertEqual(prepared["status"], "ready")
        doc = prepared["request"]["documents"][0]
        pol = prepared["request"]["policies"][0]
        completed = {
            "status": "complete",
            "executed": True,
            "fingerprint": prepared["fingerprint"],
            "response": "Substantive independent critique.",
            "execution": {
                "model": "claude-opus-4.6",
                "runtime": "pi",
                "effort": "xhigh",
                "options": {},
                "fresh_context": True,
                "policies": [{"id": pol["id"], "sha256": pol["sha256"]}],
            },
            "coverage": [
                {
                    "path": doc["path"],
                    "sha256": doc["sha256"],
                    "locations": prepared["request"]["task"]["focus_locations"],
                }
            ],
        }
        check = expert.assess_review_reuse(prepared, completed)
        self.assertTrue(check["reusable"], check["reason"])

        # Modify source file -> reuse must fail
        self.paper.write_text("Line 1: Changed\nLine 2: Method\nLine 3: Results\n", encoding="utf-8")
        stale_check = expert.assess_review_reuse(prepared, completed)
        self.assertFalse(stale_check["reusable"])


if __name__ == "__main__":
    unittest.main()
