"""Bridge classification and scoped repair regressions using disposable directories."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import researchworld_skill_bridge_doctor as doctor  # noqa: E402


class SkillBridgeDoctorTests(unittest.TestCase):
    def test_mismatched_agent_symlink_is_a_blocker(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".agents").mkdir()
            (root / ".codex/skills").mkdir(parents=True)
            unrelated = root / "unrelated"
            unrelated.mkdir()
            (root / ".agents/skills").symlink_to(unrelated, target_is_directory=True)
            status = doctor.classify_agent_bridge(root)
            self.assertEqual(status, "mismatched_symlink")
            audit = doctor.BridgeAudit("test", str(root), True, "project", 1, agent_bridge_status=status)
            self.assertTrue(audit.needs_fix)
            self.assertTrue(audit.has_blocker)

    def _run(self, source, *args):
        return subprocess.run(
            [sys.executable, "-B", str(TOOLS / "researchworld_skill_bridge_doctor.py"),
             "--researchworld-root", str(source), "--json", *map(str, args)],
            capture_output=True, text=True,
        )

    def _skill(self, root, path, body="fixture"):
        dest = root / path / "SKILL.md"
        dest.parent.mkdir(parents=True)
        dest.write_text(body, encoding="utf-8")
        return dest

    def test_preview_then_fix_claude_only_and_preserve_custom_skill(self):
        with tempfile.TemporaryDirectory() as td:
            source, target = Path(td) / "source", Path(td) / "ordinary-project"
            research = self._skill(source, "projects/_shared/skills/research-survey")
            self._skill(source, "projects/_shared/skills/overleaf-sync")
            self._skill(source, "projects/_shared/skills/run-experiment")
            (source / "projects/_shared/skills/not-a-skill").mkdir()
            custom = self._skill(target, ".claude/skills/overleaf-sync", "custom")
            legacy = target / ".claude/skills/retired"
            legacy.symlink_to("does-not-exist")
            command = target / ".claude/commands/run-experiment.md"
            command.parent.mkdir()
            command.write_text("local command", encoding="utf-8")
            args = ("--target", target, "--client", "claude", "--strict")
            preview = self._run(source, *args)
            self.assertEqual(preview.returncode, 1)
            self.assertEqual(json.loads(preview.stdout)["missing"], ["research-survey"])
            self.assertFalse((target / ".claude/skills/research-survey").exists())
            fixed = self._run(source, *args, "--fix")
            self.assertEqual(fixed.returncode, 0, fixed.stderr)
            report = json.loads(fixed.stdout)
            self.assertEqual(report["created"], ["research-survey"])
            self.assertEqual(report["preserved"], {"overleaf-sync": "local_skill", "run-experiment": "local_command"})
            self.assertEqual(report["dangling_legacy"], ["retired"])
            self.assertTrue(legacy.is_symlink())
            self.assertEqual(custom.read_text(), "custom")
            self.assertEqual(command.read_text(), "local command")
            self.assertEqual((target / ".claude/skills/research-survey/SKILL.md").resolve(), research)
            self.assertEqual(sorted(p.name for p in target.iterdir()), [".claude"])
            self.assertEqual(json.loads(self._run(source, *args, "--fix").stdout)["created"], [])

    def test_fix_requires_scope_and_never_writes_through_aliases_or_partial_blockers(self):
        with tempfile.TemporaryDirectory() as td:
            source, target, other = (Path(td) / name for name in ("source", "target", "outside"))
            self._skill(source, "projects/_shared/skills/research-survey")
            self._skill(source, "projects/_shared/skills/overleaf-sync")
            (target / ".claude").mkdir(parents=True)
            other.mkdir()
            (target / ".claude/skills").symlink_to(other, target_is_directory=True)
            (target / ".codex").symlink_to(other, target_is_directory=True)
            self.assertEqual(self._run(source, "--fix").returncode, 2)
            self.assertEqual(self._run(source, "--fix", "--client", "claude").returncode, 2)
            for client in ("claude", "codex"):
                result = self._run(source, "--fix", "--target", target, "--client", client)
                self.assertEqual(result.returncode, 1)
                self.assertTrue(json.loads(result.stdout)["blockers"])
                self.assertEqual(list(other.iterdir()), [])
            (target / "skills").mkdir()
            occupied = target / "skills/overleaf-sync"
            occupied.symlink_to("missing")
            result = self._run(source, "--fix", "--target", target, "--client", "neutral")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(occupied.is_symlink())
            self.assertFalse((target / "skills/research-survey").is_symlink())

    def test_missing_client_root_is_created_only_on_fix(self):
        with tempfile.TemporaryDirectory() as td:
            source, target = Path(td) / "source", Path(td) / "target"
            target.mkdir()
            self._skill(source, "projects/_shared/skills/research-survey")
            args = ("--target", target, "--client", "claude")
            self.assertEqual(json.loads(self._run(source, *args).stdout)["missing"], ["research-survey"])
            self.assertEqual(list(target.iterdir()), [])
            self.assertEqual(self._run(source, *args, "--fix", "--strict").returncode, 0)
            self.assertEqual(sorted(p.name for p in target.iterdir()), [".claude"])

    def test_expected_agent_symlink_remains_valid(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".agents").mkdir()
            expected = root / ".codex/skills"
            expected.mkdir(parents=True)
            (root / ".agents/skills").symlink_to(expected, target_is_directory=True)
            self.assertEqual(doctor.classify_agent_bridge(root), "linked_to_codex")


if __name__ == "__main__":
    unittest.main()
