import importlib.util
import io
import unittest
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import MagicMock, patch

MODULE_PATH = Path(__file__).resolve().parents[1] / "arxiv_fetch.py"
spec = importlib.util.spec_from_file_location("arxiv_fetch", MODULE_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot load arXiv helper from {MODULE_PATH}")
arxiv_fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arxiv_fetch)


class ArxivFetchTests(unittest.TestCase):
    def test_versioned_id_is_preserved_in_request(self):
        url = arxiv_fetch._api_url("id:1901.01753v1", 1, 0)
        self.assertEqual(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)["id_list"], ["1901.01753v1"])

    def test_old_style_version_and_category_are_preserved(self):
        self.assertEqual(arxiv_fetch._normalize_id("astro-ph/0601001v1"), "astro-ph/0601001v1")
        self.assertEqual(arxiv_fetch._normalize_id("adap-org/9901001"), "adap-org/9901001")

    def test_versioned_abstract_url_uses_id_lookup(self):
        url = arxiv_fetch._api_url("https://arxiv.org/abs/1901.01753v1?foo=bar", 1, 0)
        self.assertEqual(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)["id_list"], ["1901.01753v1"])
        with self.assertRaisesRegex(ValueError, "arXiv URL"):
            arxiv_fetch._normalize_id("https://evil.example/abs/1901.01753v1")

    def test_requested_version_mismatch_is_rejected(self):
        feed = ET.fromstring("""<feed xmlns="http://www.w3.org/2005/Atom">
            <entry><id>http://arxiv.org/abs/1901.01753v3</id></entry>
        </feed>""")
        with patch.object(arxiv_fetch, "_fetch_atom", return_value=feed):
            with self.assertRaisesRegex(ValueError, "Requested 1901.01753v1"):
                arxiv_fetch.search("1901.01753v1")

    def test_parse_entry_exposes_base_and_versioned_urls(self):
        entry = ET.fromstring("""<entry xmlns="http://www.w3.org/2005/Atom">
            <id>http://arxiv.org/abs/1901.01753v1</id>
            <title>Example</title><summary>Abstract</summary>
            <published>2019-01-07T00:00:00Z</published>
            <updated>2019-01-07T00:00:00Z</updated>
        </entry>""")
        result = arxiv_fetch._parse_entry(entry)
        self.assertEqual(result["id"], "1901.01753")
        self.assertEqual(result["versioned_id"], "1901.01753v1")
        self.assertEqual(result["pdf_url"], "https://arxiv.org/pdf/1901.01753v1.pdf")
        self.assertEqual(result["abs_url"], "https://arxiv.org/abs/1901.01753v1")

    def test_rejects_short_or_non_pdf_content(self):
        with self.assertRaisesRegex(ValueError, "too small"):
            arxiv_fetch._validate_pdf(10, b"%PDF-1.7")
        with self.assertRaisesRegex(ValueError, "PDF header"):
            arxiv_fetch._validate_pdf(20000, b"<html>error</html>")
        arxiv_fetch._validate_pdf(20000, b"%PDF-1.7\n")

    def test_cached_valid_versioned_pdf_is_preserved(self):
        dest = MagicMock()
        dest.is_symlink.return_value = False
        dest.exists.return_value = True
        dest.stat.return_value.st_size = 20000
        dest.open.return_value = io.BytesIO(b"%PDF-1.7\n" + b"x" * 20000)
        directory = MagicMock()
        directory.__truediv__.return_value = dest
        with patch.object(arxiv_fetch, "Path", return_value=directory):
            result = arxiv_fetch.download("1901.01753v1", "ignored")
        directory.__truediv__.assert_called_once_with("1901.01753v1.pdf")
        self.assertTrue(result["skipped"])
        dest.unlink.assert_not_called()
        dest.write_bytes.assert_not_called()

    def test_invalid_cached_pdf_is_not_deleted(self):
        dest = MagicMock()
        dest.is_symlink.return_value = False
        dest.exists.return_value = True
        dest.stat.return_value.st_size = 20000
        dest.open.return_value = io.BytesIO(b"not a pdf")
        directory = MagicMock()
        directory.__truediv__.return_value = dest
        with patch.object(arxiv_fetch, "Path", return_value=directory):
            with self.assertRaisesRegex(ValueError, "preserved"):
                arxiv_fetch.download("1901.01753v1", "ignored")
        dest.unlink.assert_not_called()
        dest.write_bytes.assert_not_called()

    def test_download_uses_requested_version_and_validates_before_write(self):
        dest = MagicMock()
        dest.is_symlink.return_value = False
        dest.exists.return_value = False
        directory = MagicMock()
        directory.__truediv__.return_value = dest
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b"%PDF-1.7\n" + b"x" * 20000
        with patch.object(arxiv_fetch, "Path", return_value=directory), \
                patch.object(arxiv_fetch.urllib.request, "urlopen", return_value=response) as urlopen:
            result = arxiv_fetch.download("1901.01753v1", "ignored")
        self.assertEqual(urlopen.call_args.args[0].full_url, "https://arxiv.org/pdf/1901.01753v1.pdf")
        self.assertFalse(result["skipped"])
        dest.open.assert_called_once_with("xb")
        dest.open.return_value.__enter__.return_value.write.assert_called_once()


    def test_invalid_network_response_does_not_write(self):
        dest = MagicMock()
        dest.is_symlink.return_value = False
        dest.exists.return_value = False
        directory = MagicMock()
        directory.__truediv__.return_value = dest
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b"<html>error</html>" * 1000
        with patch.object(arxiv_fetch, "Path", return_value=directory), \
                patch.object(arxiv_fetch.urllib.request, "urlopen", return_value=response):
            with self.assertRaisesRegex(ValueError, "PDF header"):
                arxiv_fetch.download("1901.01753v1", "ignored")
        dest.open.assert_not_called()

    def test_symlink_is_never_followed(self):
        dest = MagicMock()
        dest.is_symlink.return_value = True
        directory = MagicMock()
        directory.__truediv__.return_value = dest
        with patch.object(arxiv_fetch, "Path", return_value=directory):
            with self.assertRaisesRegex(ValueError, "symlink preserved"):
                arxiv_fetch.download("1901.01753v1", "ignored")
        dest.open.assert_not_called()

if __name__ == "__main__":
    unittest.main()
