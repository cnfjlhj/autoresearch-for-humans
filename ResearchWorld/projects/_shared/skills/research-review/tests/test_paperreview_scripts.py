from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from typing import Any


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def load_script(name: str) -> ModuleType:
    path = SCRIPTS / name
    module_name = f"paperreview_test_{path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class FakeResponse:
    def __init__(self, payload: dict[str, Any], status_code: int = 200) -> None:
        self._payload = payload
        self.status_code = status_code
        self.ok = 200 <= status_code < 400
        self.text = json.dumps(payload)

    def json(self) -> dict[str, Any]:
        return self._payload


class PaperReviewScriptTests(unittest.TestCase):
    def setUp(self) -> None:
        self.submit = load_script("submit_http.py")
        self.watch = load_script("watch_review.py")
        self.tmp = tempfile.TemporaryDirectory()
        self.pdf = Path(self.tmp.name) / "paper.pdf"
        self.pdf.write_bytes(b"%PDF-1.4\n% test fixture\n")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _call_submit(self, argv: list[str]) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = self.submit.main(argv)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_dry_run_without_email_is_network_free(self) -> None:
        calls: list[object] = []

        def fail_if_called(*args: object, **kwargs: object) -> None:
            calls.append((args, kwargs))
            raise AssertionError("dry run must not perform a network request")

        original_post = self.submit.requests.post
        self.submit.requests.post = fail_if_called
        try:
            code, stdout, stderr = self._call_submit(["--pdf", str(self.pdf), "--dry-run"])
        finally:
            self.submit.requests.post = original_post

        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(calls, [])
        self.assertIn("email: (not set)", stdout)
        self.assertIn("mode: dry-run", stdout)

    def test_submit_without_email_fails_before_network(self) -> None:
        calls: list[object] = []

        def fail_if_called(*args: object, **kwargs: object) -> None:
            calls.append((args, kwargs))
            raise AssertionError("missing email must fail before any request")

        original_post = self.submit.requests.post
        self.submit.requests.post = fail_if_called
        try:
            code, stdout, stderr = self._call_submit(["--pdf", str(self.pdf), "--submit"])
        finally:
            self.submit.requests.post = original_post

        self.assertEqual(code, 2)
        self.assertEqual(calls, [])
        self.assertIn("email: (not set)", stdout)
        self.assertIn("--email is required", stderr)

    def test_submit_uses_explicit_email_without_logging_credentials(self) -> None:
        calls: list[tuple[str, dict[str, Any]]] = []
        responses = iter(
            [
                FakeResponse(
                    {
                        "success": True,
                        "presigned_url": "https://example.invalid/upload?signature=temporary",
                        "s3_key": "test-key",
                        "presigned_fields": {"field": "value"},
                    }
                ),
                FakeResponse({}),
                FakeResponse({"token": "test-review-access-token", "ok": True}),
            ]
        )

        def fake_post(url: str, **kwargs: Any) -> FakeResponse:
            calls.append((url, kwargs))
            return next(responses)

        original_post = self.submit.requests.post
        self.submit.requests.post = fake_post
        try:
            code, stdout, stderr = self._call_submit(
                [
                    "--pdf",
                    str(self.pdf),
                    "--email",
                    "reviewer@example.org",
                    "--submit",
                    "--no-token-file",
                ]
            )
        finally:
            self.submit.requests.post = original_post

        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[2][1]["data"]["email"], "reviewer@example.org")
        self.assertIn("email: (provided)", stdout)
        self.assertIn("POST <presigned S3 upload URL>", stdout)
        self.assertIn('"token": "<redacted>"', stdout)
        self.assertNotIn("reviewer@example.org", stdout)
        self.assertNotIn("test-review-access-token", stdout)
        self.assertNotIn("signature=temporary", stdout)

    def test_saved_review_never_serializes_the_access_token(self) -> None:
        self.watch._now_stamp = lambda: "20260730_000000"
        paths = self.watch.save_ready(
            {"title": "Fixture", "sections": {"summary": "ok"}}, self.pdf
        )
        payload = json.loads(paths.json_path.read_text(encoding="utf-8"))
        self.assertNotIn("_token", payload)
        self.assertEqual(payload["title"], "Fixture")


if __name__ == "__main__":
    unittest.main()
