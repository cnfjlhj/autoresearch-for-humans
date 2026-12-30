"""Offline regressions for reading-surface selection; no personal corpus needed."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / 'study_recall.py'


class RecallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def put(self, filename, text):
        path = self.root / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, '-I', '-B', str(TOOL), '--root', str(self.root), *args],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        if success:
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, '')

    def test_recover_omitted_chapter_without_following_aliases(self):
        folder = 'handouts/methods/lesson'
        chapter = folder + '/source/chapters/06.tex'
        self.put(chapter, 'intro\n预算与采样次数\n')
        for other in ['source', '_archive', 'repo', '.notes']:
            self.put(f'{folder}/{other}/lecture_notes.tex', '预算')
        self.put('handouts/other/lecture_notes.tex', '预算')
        (self.root / 'handouts/methods/alias').symlink_to(self.root / 'handouts/other')
        (self.root / folder / 'lecture_notes.tex').symlink_to(self.root / 'handouts/other/lecture_notes.tex')
        result = self.cli('预算', '--scope', 'handouts/methods', '--scope', folder)
        self.assertEqual(result['files'], 1)
        self.assertEqual(result['candidates'][0]['path'], chapter)
        self.assertEqual(result['candidates'][0]['line'], 2)
        self.put('TOPICAL-INDEX.md', '')
        self.assertEqual(self.cli('--unlisted', '--scope', folder)['unlisted_directories'], [folder])
        self.put('TOPICAL-INDEX.md', f'[PDF](./{folder}/lecture_notes.pdf)')
        self.assertEqual(self.cli('--unlisted', '--scope', folder)['unlisted_directories'], [])

    def test_html_uses_source_lines_and_excludes_script_content(self):
        self.put('paper-reading/a/index.html', '<style>needle</style><script>needle</script>\n<p>intro\n反例 needle</p>')
        self.put('paper-reading/b/index.html', '<p>needle</p>')
        result = self.cli('needle 反例', '--scope', 'paper-reading', '--limit', '1')
        self.assertEqual(result['matching_files'], 2)
        self.assertEqual(len(result['candidates']), 1)
        self.assertEqual(result['candidates'][0]['line'], 3)
        self.assertEqual(result['candidates'][0]['excerpt'], '反例 needle')

    def test_inline_tags_keep_words_but_do_not_bridge_paragraphs(self):
        self.put('paper-reading/x/index.html', '<p>自我<em>改进</em></p><p>尚待验证</p>')
        self.assertEqual(self.cli('自我改进', '--scope', 'paper-reading')['matching_files'], 1)
        self.assertEqual(self.cli('改进尚待', '--scope', 'paper-reading')['matching_files'], 0)

    def test_invalid_scope_and_missing_query(self):
        self.put('handouts/a/lecture_notes.tex', 'word')
        (self.root / 'handouts/alias').symlink_to(self.root / 'handouts/a')
        for scope in ('handouts/alias', 'handouts/a/..', 'knowledge-map', str(self.root), 'handouts/missing'):
            self.cli('word', '--scope', scope, success=False)
        self.cli('word', success=False)
        self.cli('--scope', 'handouts', success=False)
        self.cli('word', '--scope', 'handouts', '--unlisted', success=False)

    def test_find_only_permitted_markdown_body_in_notes(self):
        self.put('notes/methods/untitled.md', '# Notebook\n\n采样次数不同')
        self.put('notes/methods/private/draft.md', '采样次数')
        self.put('notes/other/second.md', '采样次数')
        result = self.cli('采样次数', '--scope', 'notes/methods')
        self.assertEqual(result['files'], 1)
        self.assertEqual(result['candidates'][0]['line'], 3)
        self.assertEqual(result['candidates'][0]['path'], 'notes/methods/untitled.md')
        self.cli('采样次数', '--scope', 'notes/methods/private', success=False)

    def test_partial_reads_cannot_look_like_complete_coverage(self):
        self.put('systematic-learning/a.md', 'x' * 25000 + '\nimportant')
        self.put('systematic-learning/b.md', '').write_bytes(b'\xff')
        self.put('systematic-learning/query_pack.md', 'important')
        result = self.cli('important', '--scope', 'systematic-learning')
        self.assertEqual(result['files'], 2)
        self.assertEqual(len(result['skipped']), 2)
        self.assertEqual(result['matching_files'], 1)


if __name__ == '__main__':
    unittest.main()
