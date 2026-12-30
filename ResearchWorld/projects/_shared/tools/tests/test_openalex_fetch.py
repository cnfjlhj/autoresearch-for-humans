"""OpenAlex response fixtures; no credentials and no network."""

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


class OpenAlexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "openalex_fetch.py"
        spec = importlib.util.spec_from_file_location("openalex_fetch", path)
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"requests": Mock()}):
            spec.loader.exec_module(module)
        cls.module = module

    def test_mock_lookup_preserves_nested_oa_and_edges(self):
        response = {
            "id": "https://openalex.org/W1",
            "open_access": {"is_oa": True, "oa_status": "green", "oa_url": "https://example.test/oa"},
            "is_oa": False,  # A top-level value is not the response contract.
            "referenced_works_count": 1,
            "referenced_works": ["https://openalex.org/W2"],
            "cited_by_count": 4,
        }
        with patch.dict("os.environ", {}, clear=True):
            client = self.module.OpenAlexClient()
        client.session.get.return_value.json.return_value = response
        work = client.get_work("W1")
        self.assertIs(work["is_oa"], True)
        self.assertEqual(work["oa_status"], "green")
        self.assertEqual(work["referenced_works"], ["https://openalex.org/W2"])
        self.assertEqual(work["cited_by_count"], 4)
        client.session.get.assert_called_once_with("https://api.openalex.org/works/W1", params={}, timeout=30)

    def test_distinguishes_missing_from_closed_or_empty(self):
        with patch.dict("os.environ", {}, clear=True):
            client = self.module.OpenAlexClient()
        missing = client._parse_work({"open_access": None})
        self.assertIsNone(missing["is_oa"])
        self.assertIsNone(missing["referenced_works"])
        closed = client._parse_work({"open_access": {"is_oa": False, "oa_status": "closed"}, "referenced_works": []})
        self.assertIs(closed["is_oa"], False)
        self.assertEqual(closed["referenced_works"], [])


if __name__ == "__main__":
    unittest.main()
