"""Isolated safety regressions for the shared experiment queue.

No test starts a screen, probes a GPU, contacts a host, or launches a job.
"""

from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1] / "experiment_queue"


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


queue = load_script("queue_manager")
builder = load_script("build_manifest")

OMP_TOOLS = Path(__file__).resolve().parents[2] / "orchestration/oh-my-paper/templates/harness/tools/experiment_queue"


def load_omp_script(name: str):
    spec = importlib.util.spec_from_file_location(f"omp_{name}", OMP_TOOLS / f"{name}.py")
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load OMP {name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The portable distribution does not install the old OMP overlay. A partial
# installation must still fail on import, never disable the actual queue tests.
omp_queue = load_omp_script('queue_manager') if OMP_TOOLS.exists() else None
omp_builder = load_omp_script('build_manifest') if OMP_TOOLS.exists() else None


def manifest():
    return {
        "project": "synthetic",
        "gpus": [0],
        "max_parallel": 1,
        "phases": [{
            "name": "train",
            "depends_on": [],
            "jobs": [{"id": "one", "cmd": "python train.py", "expected_output": "out.json"}],
        }],
    }


class ExperimentQueueSafetyTests(unittest.TestCase):
    def test_screen_name_detection_uses_actual_tabs_and_exact_name(self):
        listing = "There is a screen on:\n\t123.EQ_one\t(Detached)\n"
        with mock.patch.object(queue, "run", return_value=(listing, 0)):
            self.assertTrue(queue.screen_exists("EQ_one"))
            self.assertFalse(queue.screen_exists("EQ_on"))
        with mock.patch.object(queue, "run", return_value=("", 2)):
            with self.assertRaises(RuntimeError):
                queue.screen_exists("EQ_one")
        with mock.patch.object(queue, "run", return_value=("", 1)):
            with self.assertRaises(RuntimeError):
                queue.screen_exists("EQ_one")
        with mock.patch.object(queue, "run", return_value=("No Sockets found.\n", 1)):
            self.assertFalse(queue.screen_exists("EQ_one"))

    def test_output_glob_checks_files_without_a_shell(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "output one.json").write_text("{}", encoding="utf-8")
            with mock.patch.object(queue, "run", side_effect=AssertionError("shell used")):
                self.assertTrue(queue.output_exists("output*.json", td))
                self.assertFalse(queue.output_exists("missing*.json", td))

    def test_live_screen_is_not_completed_or_killed_by_existing_output(self):
        job = {"id": "one", "screen_name": "EQ_one", "pid": 123, "expected_output": "out.json"}
        with mock.patch.object(queue, "screen_exists", return_value=True), \
                mock.patch.object(queue, "output_exists", return_value=True), \
                mock.patch.object(queue, "kill_screen") as kill:
            self.assertEqual(queue.job_status_check(job, ".", ".")[0], "running")
            kill.assert_not_called()

    def test_absent_screen_cannot_prove_success_or_current_attempt_ownership(self):
        job = {"id": "one", "screen_name": "EQ_one", "pid": 123, "expected_output": "out.json"}
        with mock.patch.object(queue, "screen_exists", return_value=False), \
                mock.patch.object(queue, "output_exists", return_value=True):
            status, detail = queue.job_status_check(job, ".", ".")
        self.assertNotEqual(status, "completed")
        self.assertIn("verif", detail.lower())

    def test_execution_and_kill_entrypoints_fail_closed(self):
        with mock.patch.object(queue, "run") as run, \
                mock.patch.object(queue, "save_state") as save:
            with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                queue.kill_screen("EQ_one")
            with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                queue.launch_job({"id": "one", "cmd": "true"}, 0, "base", ".", ".", "true")
            with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                queue.step({}, {"jobs": []}, "state.json", ".")
            run.assert_not_called()
            save.assert_not_called()

    def test_main_does_not_launch_or_write_even_with_unverified_controls(self):
        args = ["queue_manager.py", "--manifest", "unread-manifest.json", "--state", "unwritten.json"]
        with mock.patch.object(sys, "argv", args), mock.patch.object(queue, "run") as run, \
                mock.patch.object(queue, "save_state") as save, redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                queue.main()
            self.assertNotEqual(error.exception.code, 0)
            run.assert_not_called()
            save.assert_not_called()

    def test_empty_jobs_are_not_complete_and_failed_dependencies_do_not_pass(self):
        self.assertFalse(queue.all_done({"jobs": []}))
        state = {"jobs": [{"phase": "train", "status": "stuck"}]}
        self.assertFalse(queue.phase_complete("train", state))

    def test_validation_is_offline_and_reports_unchecked_controls(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "manifest.json"
            sample = manifest()
            sample.update({"dry_run": True, "approval_required": True, "preflight_required": ["not run"]})
            path.write_text(json.dumps(sample), encoding="utf-8")
            state_path = Path(td) / "state.json"
            args = ["queue_manager.py", "--manifest", str(path), "--state", str(state_path), "--validate-only"]
            output = io.StringIO()
            with mock.patch.object(sys, "argv", args), mock.patch.object(queue, "run") as run, \
                    mock.patch.object(queue, "save_state") as save, redirect_stdout(output):
                queue.main()
                run.assert_not_called()
                save.assert_not_called()
            self.assertFalse(state_path.exists())
            self.assertIn("approval_required", output.getvalue())
            self.assertIn("not verified", output.getvalue().lower())

    def test_invalid_manifests_are_rejected(self):
        empty = manifest()
        empty["phases"][0]["jobs"] = []
        duplicate = manifest()
        duplicate["phases"][0]["jobs"].append(dict(duplicate["phases"][0]["jobs"][0]))
        unknown_dependency = manifest()
        unknown_dependency["phases"][0]["depends_on"] = ["missing"]
        cycle = manifest()
        cycle["phases"][0]["depends_on"] = ["second"]
        cycle["phases"].append({"name": "second", "depends_on": ["train"], "jobs": [
            {"id": "two", "cmd": "true", "expected_output": "other.json"}
        ]})
        for sample in (empty, duplicate, unknown_dependency, cycle):
            with self.subTest(sample=sample), self.assertRaises(ValueError):
                queue.validate_manifest(sample)

    def test_unrecognized_or_malformed_controls_do_not_pass_schema_check(self):
        unknown = manifest()
        unknown["approval_requred"] = True
        bad_approval = manifest()
        bad_approval["approval_required"] = "yes"
        bad_preflight = manifest()
        bad_preflight["preflight_required"] = "echo test"
        for sample in (unknown, bad_approval, bad_preflight):
            with self.subTest(sample=sample), self.assertRaises(ValueError):
                queue.validate_manifest(sample)

    def test_builder_never_silently_drops_documented_top_level_jobs(self):
        with self.assertRaisesRegex(ValueError, "(?i)(jobs|phases)"):
            builder.build({"jobs": [{"id": "one", "cmd": "true"}]})
        with self.assertRaisesRegex(ValueError, "(?i)preconditions"):
            builder.build({"preconditions": [{"type": "checkpoint_exists", "path": "a"}],
                           "phases": [{"name": "p", "template": {"cmd": "true"}}]})

    def test_valid_grid_builds_an_offline_checkable_manifest(self):
        config = {
            "project": "synthetic", "gpus": [0], "max_parallel": 1,
            "phases": [{
                "name": "train", "grid": {"seed": [1, 2]},
                "template": {"id": "seed${seed}", "cmd": "python train.py --seed ${seed}",
                             "expected_output": "out/seed${seed}.json"},
            }],
        }
        result = builder.build(config)
        self.assertEqual(queue.validate_manifest(result), {"phases": 1, "jobs": 2})
        self.assertEqual([job["id"] for job in result["phases"][0]["jobs"]], ["seed1", "seed2"])

    def test_builder_preserves_an_existing_manifest(self):
        config = {"phases": [{"name": "p", "template": {
            "cmd": "python train.py", "expected_output": "output.json"
        }}]}
        with tempfile.TemporaryDirectory() as td:
            spec = Path(td) / "grid.json"
            output = Path(td) / "manifest.json"
            spec.write_text(json.dumps(config), encoding="utf-8")
            output.write_text("existing user content", encoding="utf-8")
            with mock.patch.object(sys, "argv", ["build_manifest.py", "--config", str(spec), "--output", str(output)]):
                with self.assertRaises(FileExistsError):
                    builder.main()
            self.assertEqual(output.read_text(encoding="utf-8"), "existing user content")

    def test_builder_rejects_empty_grids_and_unresolved_outputs(self):
        template = {"id": "seed${seed}", "cmd": "true", "expected_output": "out/${seed}.json"}
        for grid in ({"seed": []}, {"other": [1]}):
            with self.subTest(grid=grid), self.assertRaises(ValueError):
                builder.build({"phases": [{"name": "p", "grid": grid, "template": template}]})

    def test_builder_rejects_expanded_manifests_the_validator_would_reject(self):
        template = {"id": "same", "cmd": "true", "expected_output": "out.json"}
        configs = (
            {"phases": [{"name": "p", "grid": {"seed": [1, 2]}, "template": template}]},
            {"phases": [{"name": "p", "depends_on": ["missing"], "template": template}]},
            {"gpus": ["0"], "phases": [{"name": "p", "template": template}]},
        )
        for config in configs:
            with self.subTest(config=config), self.assertRaises(ValueError):
                builder.build(config)

    def test_validation_refuses_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "manifest.json"
            path.write_text('{"approval_required":true,"approval_required":false,"phases":[]}', encoding="utf-8")
            args = ["queue_manager.py", "--manifest", str(path), "--validate-only"]
            with mock.patch.object(sys, "argv", args), redirect_stderr(io.StringIO()) as err:
                with self.assertRaises(SystemExit) as result:
                    queue.main()
            self.assertNotEqual(result.exception.code, 0)
            self.assertIn("duplicate", err.getvalue().lower())

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML unavailable")
    def test_builder_refuses_duplicate_yaml_keys_before_writing(self):
        with tempfile.TemporaryDirectory() as td:
            spec = Path(td) / "grid.yaml"
            output = Path(td) / "manifest.json"
            spec.write_text(
                'project: first\nproject: second\nphases:\n  - name: p\n'
                '    template:\n      cmd: "true"\n      expected_output: out.json\n',
                encoding="utf-8",
            )
            with mock.patch.object(sys, "argv", ["build_manifest.py", "--config", str(spec), "--output", str(output)]):
                with self.assertRaisesRegex(ValueError, "(?i)duplicate"):
                    builder.main()
            self.assertFalse(output.exists())

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML unavailable")
    def test_valid_yaml_grid_can_be_built_and_validated(self):
        with tempfile.TemporaryDirectory() as td:
            spec = Path(td) / "grid.yaml"
            output = Path(td) / "manifest.json"
            spec.write_text(
                'project: example\ngpus: [0]\nphases:\n  - name: p\n'
                '    grid:\n      seed: [1, 2]\n    template:\n'
                '      id: "seed${seed}"\n      cmd: "true"\n'
                '      expected_output: "out-${seed}.json"\n', encoding="utf-8",
            )
            with mock.patch.object(sys, "argv", ["build_manifest.py", "--config", str(spec), "--output", str(output)]), \
                    redirect_stdout(io.StringIO()):
                builder.main()
            built = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(queue.validate_manifest(built), {"phases": 1, "jobs": 2})

    @unittest.skipIf(omp_queue is None, 'Optional legacy OMP overlay not installed')
    def test_omp_template_cannot_execute_or_kill(self):
        with mock.patch.object(omp_queue, "run") as run, mock.patch.object(omp_queue, "save_state") as save:
            with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                omp_queue.kill_screen("EQ_one")
            with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                omp_queue.launch_job({"id": "one", "cmd": "true"}, 0, "base", ".", ".", "true")
            with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                omp_queue.step({}, {"jobs": []}, "state.json", ".")
            run.assert_not_called()
            save.assert_not_called()
        with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
            omp_builder.build({"jobs": [{"id": "one"}]})

    def test_legacy_helpers_cannot_execute_shell_or_write_state(self):
        for module in ([queue, omp_queue] if omp_queue is not None else [queue]):
            with self.subTest(module=module.__name__), tempfile.TemporaryDirectory() as td:
                state_path = Path(td) / "state.json"
                with mock.patch.object(subprocess, "run", side_effect=AssertionError("unexpected subprocess")):
                    with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                        module.run("screen -S arbitrary -X quit")
                    with self.assertRaisesRegex(RuntimeError, "(?i)disabl"):
                        module.save_state({"jobs": []}, str(state_path))
                self.assertFalse(state_path.exists())

if __name__ == "__main__":
    unittest.main()
