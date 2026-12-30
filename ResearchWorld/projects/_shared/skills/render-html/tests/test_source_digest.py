import hashlib
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/render_html.py"


class SourceMetadata(HTMLParser):
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("name") == "aris:source-sha256":
            self.digest = a["content"]


class TestSourceDigest(unittest.TestCase):
    def test_raw_bytes_separate_from_text_decoding(self):
        with tempfile.TemporaryDirectory() as d:
            for suffix, content in [(".md", "# Résumé\n\n## Data\n\nMean = ½.\n"),
                                    (".json", '{\n  "observation": "½"\n}\n')]:
                observed = set()
                for newline in ("\n", "\r\n"):
                    with self.subTest(suffix=suffix, newline=repr(newline)):
                        source = Path(d) / ("input" + suffix)
                        data = content.replace("\n", newline).encode("utf-8")
                        source.write_bytes(data)
                        cmd = subprocess.run([sys.executable, str(SCRIPT), str(source), "--offline"],
                                             capture_output=True, text=True)
                        self.assertEqual(cmd.returncode, 0, cmd.stderr)
                        rendered = source.with_suffix(".html").read_text()
                        parser = SourceMetadata()
                        parser.feed(rendered)
                        self.assertEqual(parser.digest, hashlib.sha256(data).hexdigest())
                        self.assertIn("½", rendered)
                        observed.add(parser.digest)
                self.assertEqual(len(observed), 2)


if __name__ == "__main__":
    unittest.main()
