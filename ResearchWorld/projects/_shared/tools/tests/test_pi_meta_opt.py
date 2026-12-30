#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "meta_opt"
INGEST = TOOLS / "pi_session_ingest.py"
TRIGGER = TOOLS / "pi_trigger_eval.py"


def write_jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def message(role: str, content, **extra):
    payload = {"role": role, "content": content, "timestamp": extra.pop("timestamp", "2026-01-01T00:00:01Z")}
    payload.update(extra)
    return {"type": "message", "timestamp": payload["timestamp"], "message": payload}


class PiMetaOptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.workspace = self.root / "ResearchWorld"
        self.shared = self.workspace / "projects/_shared/skills"
        self.global_skills = self.root / "global-skills"
        self.sessions_a = self.root / "sessions-main"
        self.sessions_b = self.root / "sessions-child"
        self.output = self.workspace / ".aris/meta"
        for name in ("monitor-experiment", "paper-review-pipeline"):
            skill = self.shared / name / "SKILL.md"
            skill.parent.mkdir(parents=True, exist_ok=True)
            skill.write_text(f"---\nname: {name}\ndescription: test\n---\n", encoding="utf-8")

        global_skill = self.global_skills / "ssh-skill/SKILL.md"
        global_skill.parent.mkdir(parents=True, exist_ok=True)
        global_skill.write_text("---\nname: ssh-skill\ndescription: global test\n---\n", encoding="utf-8")
        skill_path = str(self.shared / "monitor-experiment/SKILL.md")
        secret = "SECRET-PROMPT-AND-TOOL-OUTPUT"
        main_rows = [
            {"type": "session", "id": "main-session", "timestamp": "2026-01-01T00:00:00Z", "cwd": str(self.workspace), "version": 1, "parentSession": None},
            {"type": "model_change", "timestamp": "2026-01-01T00:00:00Z", "modelId": "test-model"},
            message("user", [{"type": "text", "text": f"Please monitor the training experiment status {secret}"}]),
            message("assistant", [{"type": "toolCall", "id": "read-1", "name": "read", "arguments": {"path": skill_path}}]),
            message("toolResult", [{"type": "text", "text": f"skill body {secret}"}], toolCallId="read-1", toolName="read", isError=False),
            message("assistant", [{"type": "toolCall", "id": "bash-1", "name": "bash", "arguments": {"command": f"pytest -q # {secret}"}}]),
            message("toolResult", [{"type": "text", "text": "1 passed"}], toolCallId="bash-1", toolName="bash", isError=False),
            message("user", [{"type": "text", "text": "No, you missed the second run; verify it."}], timestamp="2026-01-01T00:01:00Z"),
            message("assistant", [{"type": "toolCall", "id": "bash-2", "name": "bash", "arguments": {"command": "python train.py"}}], timestamp="2026-01-01T00:01:01Z"),
            message("toolResult", [{"type": "text", "text": "Command exited with code 1\nCUDA out of memory"}], toolCallId="bash-2", toolName="bash", isError=False, timestamp="2026-01-01T00:01:02Z"),
        ]
        write_jsonl(self.sessions_a / "main.jsonl", main_rows)

        child_rows = [
            {"type": "session", "id": "child-session", "timestamp": "2026-01-02T00:00:00Z", "cwd": str(self.workspace / ".git/subagents/run-x/task-1/projects/demo"), "version": 1, "parentSession": "main.jsonl"},
            {"type": "session_info", "timestamp": "2026-01-02T00:00:00Z", "name": "subagent: reviewer"},
            message("user", [{"type": "text", "text": "Review this paper draft as a strict reviewer."}], timestamp="2026-01-02T00:00:01Z"),
            message("assistant", [{"type": "text", "text": "review without loading the pipeline"}], timestamp="2026-01-02T00:00:02Z"),
        ]
        write_jsonl(self.sessions_b / "child.jsonl", child_rows)
        (self.sessions_a / "parent.subagents.json").write_text(json.dumps([
            {
                "id": "run-x",
                "tasks": [
                    {
                        "id": "reviewer",
                        "agent": "reviewer",
                        "status": "failed",
                        "sessionId": "child-session",
                        "startedAt": 1000,
                        "endedAt": 84000,
                        "error": "codex API error (503): No available providers",
                    }
                ],
            }
        ]), encoding="utf-8")

        # Duplicate session id: the larger main-root copy must win deterministically.
        write_jsonl(self.sessions_b / "duplicate.jsonl", main_rows[:1])

        # External cwd is still relevant because it reads a ResearchWorld Skill.
        external_rows = [
            {"type": "session", "id": "external-session", "timestamp": "2026-01-03T00:00:00Z", "cwd": str(self.root / "elsewhere"), "version": 1, "parentSession": None},
            message("user", [{"type": "text", "text": "check the experiment status"}], timestamp="2026-01-03T00:00:01Z"),
            message("assistant", [{"type": "toolCall", "id": "read-x", "name": "read", "arguments": {"path": skill_path}}]),
            message("toolResult", [{"type": "text", "text": "ok"}], toolCallId="read-x", toolName="read", isError=False),
        ]
        write_jsonl(self.sessions_a / "external.jsonl", external_rows)

        # External cwd that only reads a global Skill must not pollute ResearchWorld scope.
        irrelevant_rows = [
            {"type": "session", "id": "study-session", "timestamp": "2026-01-04T00:00:00Z", "cwd": str(self.root / "StudyArea"), "version": 1, "parentSession": None},
            message("user", [{"type": "text", "text": "connect to a server"}], timestamp="2026-01-04T00:00:01Z"),
            message("assistant", [{"type": "toolCall", "id": "read-g", "name": "read", "arguments": {"path": str(global_skill)}}]),
            message("toolResult", [{"type": "text", "text": "ok"}], toolCallId="read-g", toolName="read", isError=False),
        ]
        write_jsonl(self.sessions_a / "study.jsonl", irrelevant_rows)

        self.rules = self.root / "rules.json"
        self.rules.write_text(json.dumps({
            "skills": {
                "monitor-experiment": [{"id": "status", "all": ["experiment|training"], "any": ["monitor|status|check"]}],
                "paper-review-pipeline": [{"id": "review", "all": ["paper|draft"], "any": ["review|reviewer"]}],
            }
        }), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def _base(self):
        return [
            "--session-root", str(self.sessions_a),
            "--session-root", str(self.sessions_b),
            "--workspace-root", str(self.workspace),
            "--skills-root", str(self.shared),
            "--skills-root", str(self.global_skills),
        ]

    def test_ingest_is_sanitized_and_classifies_events(self):
        result = subprocess.run(
            [sys.executable, str(INGEST), *self._base(), "--shared-skills-root", str(self.shared), "--output-dir", str(self.output)],
            text=True, capture_output=True, check=True,
        )
        manifest = json.loads(result.stdout)
        self.assertEqual(manifest["sessions"], 3)
        self.assertEqual(manifest["duplicate_session_ids"], 1)
        self.assertEqual(manifest["privacy"]["raw_prompts_persisted"], False)
        self.assertEqual(manifest["subagent_sidecars_scanned"], 1)
        self.assertEqual(manifest["subagent_tasks_indexed"], 1)
        self.assertEqual(manifest["sessions_with_subagent_metadata"], 1)
        self.assertEqual(manifest["subagent_terminal_causes"], {"provider": 1})

        persisted = "\n".join(path.read_text(encoding="utf-8") for path in self.output.iterdir() if path.is_file())
        self.assertNotIn("SECRET-PROMPT-AND-TOOL-OUTPUT", persisted)
        self.assertNotIn("No available providers", persisted)
        events = [json.loads(line) for line in (self.output / "pi_events.jsonl").read_text().splitlines()]
        self.assertTrue(any(row["event"] == "skill_invoke" and row.get("skill") == "monitor-experiment" for row in events))
        self.assertTrue(any(row["event"] == "verification" and row.get("verification_class") == "test" for row in events))
        self.assertTrue(any(row["event"] == "tool_failure" and row.get("error_class") == "oom" for row in events))
        self.assertTrue(any(row["event"] == "manual_correction" for row in events))
        sessions = [json.loads(line) for line in (self.output / "pi_sessions.jsonl").read_text().splitlines()]
        self.assertIn("subagent", {row["session_kind"] for row in sessions})
        self.assertIn("<external-cwd>", {row["cwd_scope"] for row in sessions})
        child = next(row for row in sessions if row["session_kind"] == "subagent")
        self.assertEqual(child["subagent_terminal_status"], "failed")
        self.assertEqual(child["subagent_terminal_cause"], "provider")
        self.assertEqual(child["subagent_runtime_seconds"], 83.0)

    def test_trigger_eval_reports_hit_miss_pair_without_prompts(self):
        report_path = self.output / "pi_trigger_report.json"
        result = subprocess.run(
            [sys.executable, str(TRIGGER), *self._base(), "--rules", str(self.rules), "--out", str(report_path)],
            text=True, capture_output=True, check=True,
        )
        compact = json.loads(result.stdout)
        self.assertEqual(compact["relevant_sessions"], 2)
        self.assertEqual(compact["skills"]["monitor-experiment"]["observed_triggers"], 1)
        self.assertEqual(compact["skills"]["paper-review-pipeline"]["misses"], 0)
        self.assertEqual(compact["skills"]["paper-review-pipeline"]["infrastructure_terminated_candidates"], 1)
        report_text = report_path.read_text(encoding="utf-8")
        self.assertNotIn("Review this paper", report_text)
        self.assertNotIn("SECRET-PROMPT-AND-TOOL-OUTPUT", report_text)
        report = json.loads(report_text)
        self.assertEqual(report["privacy"]["raw_prompts_persisted"], False)
        self.assertTrue(any(row["skill"] == "paper-review-pipeline" and row["outcome"] == "miss" for row in report["records"]))
        miss = next(row for row in report["records"] if row["skill"] == "paper-review-pipeline")
        self.assertEqual(miss["terminal_cause"], "provider")
        self.assertEqual(report["matched_pairs"], [])


    def test_terminal_causes_and_unattributed_sessions(self):
        cases = [
            ("completed", "", "completed", 1),
            ("failed", "Subagent timed out after 900000ms", "timeout", 0),
            ("failed", "429 Too many requests", "rate-limit", 0),
            ("aborted", "Cancelled by parent", "cancelled", 0),
            ("aborted", "", "aborted", 0),
            ("running", "", "running", 0),
            ("failed", "SECRET-SIDECAR-ERROR", "failed-other", 0),
            ("", "", "unknown", 0),
        ]
        sidecar = self.sessions_a / "parent.subagents.json"
        for status, error, cause, eligible in cases:
            with self.subTest(cause=cause):
                sidecar.write_text(json.dumps([{"tasks": [{
                    "sessionId": "child-session", "status": status, "error": error,
                    "startedAt": 1000, "endedAt": 901000,
                }]}]), encoding="utf-8")
                subprocess.run([sys.executable, str(INGEST), *self._base(),
                                "--output-dir", str(self.output)], check=True, capture_output=True)
                rows = [json.loads(line) for line in (self.output / "pi_sessions.jsonl").read_text().splitlines()]
                child = next(row for row in rows if row["session_kind"] == "subagent")
                self.assertEqual(child["subagent_terminal_cause"], cause)
                self.assertEqual(child["subagent_timeout_ms"], 900000 if cause == "timeout" else None)
                result = subprocess.run([sys.executable, str(TRIGGER), *self._base(),
                                         "--rules", str(self.rules), "--out", str(self.output / "pi_trigger_report.json")],
                                        check=True, capture_output=True, text=True)
                metric = json.loads(result.stdout)["skills"]["paper-review-pipeline"]
                self.assertEqual(metric["quality_eligible_opportunities"], eligible)
                self.assertEqual(metric["candidate_opportunities"], 1)
                if cause == "failed-other":
                    self.assertEqual(metric["infrastructure_terminated_candidates"], 0)
                    self.assertEqual(metric["unattributed_candidates"], 1)
                for path in self.output.glob("pi_*"):
                    self.assertNotIn("SECRET-SIDECAR-ERROR", path.read_text())
        sidecar.unlink()
        result = subprocess.run([sys.executable, str(TRIGGER), *self._base(),
                                 "--rules", str(self.rules), "--out", str(self.output / "pi_trigger_report.json")],
                                check=True, capture_output=True, text=True)
        metric = json.loads(result.stdout)["skills"]["paper-review-pipeline"]
        self.assertEqual(metric["quality_eligible_opportunities"], 0)
        self.assertEqual(metric["unattributed_candidates"], 1)

    def test_only_completed_runs_can_form_candidate_pairs(self):
        hit_path = self.sessions_b / "hit.jsonl"
        write_jsonl(hit_path, [
            {"type": "session", "id": "hit-session", "cwd": str(self.workspace), "parentSession": "main.jsonl"},
            {"type": "session_info", "name": "subagent: hit"},
            message("user", "Review this paper draft."),
            message("assistant", [{"type": "toolCall", "id": "hit-read", "name": "read", "arguments": {
                "path": str(self.shared / "paper-review-pipeline/SKILL.md")}}]),
            message("toolResult", "ok", toolCallId="hit-read", isError=False),
        ])
        sidecar = self.sessions_a / "parent.subagents.json"
        for hit_status, expected_pairs in (("completed", 1), ("running", 0)):
            sidecar.write_text(json.dumps([{"tasks": [
                {"sessionId": "child-session", "status": "completed"},
                {"sessionId": "hit-session", "status": hit_status},
            ]}]), encoding="utf-8")
            report_path = self.output / "pi_trigger_report.json"
            subprocess.run([sys.executable, str(TRIGGER), *self._base(), "--rules", str(self.rules),
                            "--out", str(report_path)], check=True, capture_output=True)
            report = json.loads(report_path.read_text())
            self.assertEqual(len(report["matched_pairs"]), expected_pairs)
            self.assertTrue(all("raw_session" not in record for record in report["records"]))
            self.assertEqual(report_path.stat().st_mode & 0o777, 0o600)

    def test_pi_native_expansion_and_catalog_identity(self):
        path = self.sessions_a / 'main.jsonl'
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        bridge = self.workspace / '.codex/skills'
        bridge.parent.mkdir()
        bridge.symlink_to(self.shared, target_is_directory=True)
        loc = bridge / 'monitor-experiment/SKILL.md'
        front = self.root / 'fronts/extra/SKILL.md'
        front.parent.mkdir(parents=True)
        front.touch()
        body = 'review paper SECRET_BODY ' * 1200
        rows.append(message('user', [{'type': 'text', 'text': f'<skill name="monitor-experiment" location="{loc}">\n{body}\n</skill>\n\nmonitor training'}]))
        for i, target in enumerate([front, self.root / 'other/skills/extra/SKILL.md']):
            rows.append(message('assistant', [{'type':'toolCall','id':f'f{i}','name':'read','arguments':{'path':str(target)}}]))
            rows.append(message('toolResult', 'ok', toolCallId=f'f{i}', toolName='read', isError=False))
        write_jsonl(path, rows)
        base = [*self._base(), '--skills-root', str(front.parent.parent)]
        subprocess.run([sys.executable, str(INGEST), *base, '--shared-skills-root', str(self.shared), '--output-dir', str(self.output)], capture_output=True, check=True)
        events = [json.loads(line) for line in (self.output / 'pi_events.jsonl').read_text().splitlines()]
        self.assertEqual([e['owner'] for e in events if e.get('mechanism')=='pi-explicit'], ['researchworld-shared'])
        self.assertEqual([e['owner'] for e in events if e.get('skill')=='extra'], ['user-global'])
        report_path = self.output / 'test.json'
        subprocess.run([sys.executable, str(TRIGGER), *base, '--rules', str(self.rules), '--out', str(report_path)], capture_output=True, check=True)
        report = json.loads(report_path.read_text())
        self.assertEqual(report['skills']['monitor-experiment']['explicit_turns'], 1)
        self.assertEqual(report['skills']['monitor-experiment']['observed_triggers'], 2)
        self.assertEqual(report['skills']['paper-review-pipeline']['candidate_opportunities'], 1)
        self.assertNotIn('SECRET_BODY', ''.join(p.read_text() for p in self.output.iterdir() if p.is_file()))
    def test_legacy_string_tool_arguments(self):
        path = self.sessions_a / "main.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        for row in rows:
            for block in row.get("message", {}).get("content", []):
                if isinstance(block, dict) and "arguments" in block:
                    block["arguments"] = json.dumps(block["arguments"])
        write_jsonl(path, rows)
        self.test_ingest_is_sanitized_and_classifies_events()

if __name__ == "__main__":
    unittest.main()
