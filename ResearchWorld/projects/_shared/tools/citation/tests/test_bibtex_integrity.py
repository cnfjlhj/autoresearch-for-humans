"""Offline regressions. No user cache, DOI network access, or paper build tree."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from bibtex_reader import Entry, parse
import format_bibtex as fmt
from validate_citations import CitationValidator
import requests

ACL = SCRIPTS.parents[2] / 'skills/paper-compile/assets/latex-templates/ACL/2027/custom.bib'
AUDIT = '''@article{shannon1948,
  author = {Shannon, Claude E.},
  title = {A {Mathematical} Theory of Communication},
  journal = {The Bell System Technical Journal},
  year = {1948},
  volume = {27},
  pages = {379--423}
}
@book{knuth1984, author={Knuth, Donald E.}, title={The TeXbook}, publisher={Addison-Wesley}, year={1984}}
'''
TEX_AVAILABLE = all(Path('/usr/bin', name).exists() for name in ('pdflatex', 'bibtex', 'bwrap'))


class CitationIntegrity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / 'input.bib'
        self.src.write_text(AUDIT)
        self.env = dict(os.environ, HOME=tmp.name, TMPDIR=tmp.name, XDG_CACHE_HOME=tmp.name,
                        PYTHONDONTWRITEBYTECODE='1', PYTHONNOUSERSITE='1')

    def cli(self, script, *args, success=True):
        proc = subprocess.run([sys.executable, '-B', str(SCRIPTS / (script + '.py')), str(self.src), *args],
                              cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertEqual(proc.returncode == 0, success, (proc.stdout, proc.stderr))
        self.assertNotIn('Traceback', proc.stderr)
        return proc

    def test_audit_and_safe_default(self):
        report = json.loads(self.cli('validate_citations', '--json').stdout)
        self.assertEqual((report['total_entries'], report['valid_entries']), (2, 2))
        first, second = (Path(self.cli('format_bibtex').stdout.strip()) for _ in range(2))
        self.assertNotEqual(first, second)
        self.assertEqual(self.src.read_text(), AUDIT)
        self.assertEqual(first.parent, self.root)
        self.assertIn('A {Mathematical} Theory of Communication', first.read_text())
        self.assertIn('@book{knuth1984,', first.read_text())
        self.assertEqual(set(self.root.iterdir()), {self.src, first, second})

    def test_output_never_overwrites_existing_file_or_alias(self):
        link, hard, other = (self.root / n for n in ('link', 'hard', 'other'))
        link.symlink_to(self.src)
        os.link(self.src, hard)
        other.write_text('sentinel')
        for dest in (self.src, link, hard, other):
            self.cli('format_bibtex', '--output', str(dest), success=False)
        self.cli('validate_citations', '--report', str(link), success=False)
        self.assertEqual(self.src.read_text(), AUDIT)
        self.assertEqual(other.read_text(), 'sentinel')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            fmt.format_file(link, replace_original=True)

    def test_malformed_input_partial_counts_and_no_write(self):
        for suffix in ('stray prose', '@article{unfinished', '@string{q=', '@comment{unfinished',
                       '@misc{x,title="unterminated}', '@misc{x,title={one} title={two}}',
                       r'@misc{x,title="A \" B"}', '@string{x="x",}', '@misc{x, %bad\n title={T}}',
                       '@misc{x,title={one},title={two}}', '@misc{x,title={one}#}', '@misc{x,=bad}'):
            with self.subTest(suffix=suffix):
                self.src.write_text(AUDIT + suffix)
                report = json.loads(self.cli('validate_citations', '--json', success=False).stdout)
                self.assertFalse(report['parse_complete'])
                self.assertEqual((report['total_entries'], report['valid_entries']), (2, 0))
                self.assertIn('line', report['errors'][0]['message'])
                self.cli('format_bibtex', '--replace-original', success=False)
                self.assertEqual(self.src.read_text(), AUDIT + suffix)
        self.src.write_text('')
        self.cli('validate_citations', '--report', 'empty.json', success=False)
        self.assertEqual(json.loads((self.root / 'empty.json').read_text())['valid_entries'], 0)

    def test_macros_quotes_comments_multiline_escapes(self):
        source = r'''% leading comment
@comment{Nested {comment} remains unchanged.}
@comment(Parentheses inside {a)b} and (nested) comment.)
@string(j = "Journal of " # {Examples})
@preamble{"" # {}}
@Article(test,
  author = {{Society for A \& B}},
  year=1999,
  title="The {\"O}mega {Study} of
{A {nested} group} (v2)",
  journal = j # "!",
  month = jan)
% trailing comment
'''
        output, keys, dropped = fmt.formatted(source)
        self.assertEqual((keys, dropped), (['test'], []))
        self.assertIn('j # "!"', output)
        self.assertEqual(fmt.signature(parse(output)), fmt.signature(parse(source)))
        self.src.write_text(output)
        self.assertEqual(CitationValidator().validate_file(self.src)['valid_entries'], 1)
        e, = (p for p in parse(output) if isinstance(p, Entry))
        self.assertEqual(e.values['journal'], 'Journal of Examples!')
        self.assertIn(r'{\"O}', e.values['title'])
        self.assertEqual(e.fields['month'], 'jan')
        self.assertIn('@preamble{"" # {}}', output)
        self.assertIn('% trailing comment', output)
        # Percent comments are legal between records, not between BibTeX fields.
        with self.assertRaises(ValueError):
            fmt.formatted('@misc{x, % invalid field comment\n title="T", year=2000}')

    def test_dedup_sort_accounting_and_macro_scope(self):
        self.src.write_text('@misc{z,doi={A},year=2001}\n@misc{z,doi={B},year=1998}\n'
                            '@misc{a,doi="B",year=2020}\n@misc{other,doi={a},year=2021}\n')
        default = self.cli('format_bibtex').stdout
        self.assertEqual(len([e for e in parse(Path(default.strip()).read_text()) if isinstance(e, Entry)]), 4)
        proc = self.cli('format_bibtex', '--deduplicate', '--sort', 'year', '--descending')
        self.assertIn('Parsed 4 entries; removed 2: z, other; wrote 2 entries', proc.stderr)
        self.assertEqual([p.key for p in parse(Path(proc.stdout.strip()).read_text()) if isinstance(p, Entry)], ['a', 'z'])
        self.cli('format_bibtex', '--deduplicate', '--replace-original', success=False)
        with self.assertRaisesRegex(ValueError, 'interleaved @string'):
            fmt.formatted('@string{m="x"}\n@misc{b,title=m}\n@string{m="y"}\n@misc{a,title=m}', sort_by='key')

    def test_case_variant_duplicate_keys_are_invalid_and_dedup_is_explicit(self):
        source = ('@misc{Foo,author={A, Alice},title={First},year=2000}\n'
                  '@misc{foo,author={B, Bob},title={Second},year=2001}\n')
        self.src.write_text(source)
        report = json.loads(self.cli('validate_citations', '--json', success=False).stdout)
        self.assertEqual((report['total_entries'], report['valid_entries']), (2, 0))
        self.assertEqual({e['entry'] for e in report['errors']}, {'Foo', 'foo'})
        self.assertEqual(report['duplicates'][0]['entries'], ['Foo', 'foo'])
        unchanged = Path(self.cli('format_bibtex').stdout.strip()).read_text()
        self.assertEqual([e.key for e in parse(unchanged) if isinstance(e, Entry)], ['Foo', 'foo'])
        output = Path(self.cli('format_bibtex', '--deduplicate').stdout.strip()).read_text()
        self.assertEqual([e.key for e in parse(output) if isinstance(e, Entry)], ['Foo'])
        self.assertEqual(self.src.read_text(), source)
        # BibTeX folds ASCII key letters, not arbitrary Unicode casefold expansions.
        distinct = source.replace('Foo', 'ß').replace('foo', 'ss')
        _, keys, dropped = fmt.formatted(distinct, deduplicate=True)
        self.assertEqual((keys, dropped), (['ß', 'ss'], []))

    def test_unresolved_directive_macros_fail_without_output_or_source_change(self):
        for directive in ('@preamble{missing}', '@string{bad=missing}',
                          '@preamble{"known" # missing}'):
            with self.subTest(directive=directive):
                source = directive + '\n' + AUDIT
                self.src.write_text(source)
                report = json.loads(self.cli('validate_citations', '--json', success=False).stdout)
                self.assertEqual(report['valid_entries'], 0)
                self.assertTrue(report['errors'])
                self.cli('format_bibtex', success=False)
                self.cli('format_bibtex', '--replace-original', success=False)
                self.assertEqual(self.src.read_text(), source)
                self.assertEqual(set(self.root.iterdir()), {self.src})

    @unittest.skipUnless(TEX_AVAILABLE, 'needs system TeX Live and bubblewrap')
    def test_real_bibtex_confirms_case_and_directive_rejections(self):
        entry = '@misc{x,author={A, Alice},title={First},year=2000}\n'
        duplicate = entry.replace('{x,', '{Foo,') + entry.replace('{x,', '{foo,')
        for source, keys in ((duplicate, ['Foo', 'foo']),
                             ('@preamble{missing}\n' + entry, ['x']),
                             ('@string{bad=missing}\n' + entry, ['x'])):
            with self.subTest(source=source), self.assertRaises(ValueError):
                fmt.compile_plain(source, keys)
        formatted, _, _ = fmt.formatted(duplicate, deduplicate=True)
        self.assertIn(b'\\bibitem{Foo}', fmt.compile_plain(formatted, ['Foo']))

    def test_validator_local_validity_and_doi_are_separate(self):
        self.src.write_text('@article{wrong, author={Nobody}, title={Wrong title}, journal={Other},'
                            ' year=1999, doi={10.1000/ex}}\n@book{bad, title=undefined}')
        validator = CitationValidator()
        with patch.object(validator.session, 'head', return_value=Mock(status_code=200)) as head:
            result = validator.validate_file(self.src, check_dois=True)
            head.assert_called_once()
        self.assertEqual((result['total_entries'], result['valid_entries']), (2, 1))
        self.assertEqual(result['doi_checks'][0]['resolution'], 'resolved')
        self.assertEqual(result['metadata_agreement'], 'not_checked')
        self.assertIn('unresolved_string', {e['type'] for e in result['errors']})
        for response, expected in ((404, 'not_found'), (503, 'unverified'), (None, 'unverified')):
            with patch.object(validator.session, 'head', return_value=Mock(status_code=response),
                              side_effect=requests.Timeout() if response is None else None):
                result = validator.validate_file(self.src, check_dois=True)
                self.assertEqual(result['doi_checks'][0]['resolution'], expected)
                self.assertEqual(result['valid_entries'], 0)

    def test_replace_unavailable_or_concurrent_change(self):
        with patch.object(fmt, 'compile_plain', side_effect=FileNotFoundError('verifier missing')):
            with self.assertRaises(FileNotFoundError):
                fmt.format_file(self.src, replace_original=True)
        self.assertEqual(self.src.read_text(), AUDIT)
        for mutation in ('edit', 'same-content-new-inode', 'symlink'):
            self.src.unlink(missing_ok=True)
            self.src.write_text(AUDIT)
            def change(*_):
                if mutation == 'edit':
                    self.src.write_text('% concurrent edit\n' + AUDIT)
                elif mutation == 'same-content-new-inode':
                    self.src.unlink()
                    self.src.write_text(AUDIT)
                elif not self.src.is_symlink():
                    target = self.root / 'target.bib'
                    target.write_text(AUDIT)
                    self.src.unlink()
                    self.src.symlink_to(target)
                return b'bbl'
            with self.subTest(mutation=mutation), patch.object(fmt, 'compile_plain', side_effect=change):
                with self.assertRaises((ValueError, OSError)):
                    fmt.format_file(self.src, replace_original=True)
            if mutation == 'edit':
                self.assertEqual(self.src.read_text(), '% concurrent edit\n' + AUDIT)
            elif mutation == 'symlink':
                self.assertTrue(self.src.is_symlink())
            else:
                self.assertEqual(self.src.read_text(), AUDIT)
            self.assertFalse(list(self.root.glob('tmp*')))

    @unittest.skipUnless(TEX_AVAILABLE, 'needs system TeX Live and bubblewrap')
    def test_real_isolated_round_trips_audit_and_acl(self):
        macros = r'''% Example with quoted, concatenated and multiline values.
@comment{A {nested} comment remains unchanged.}
@string{press="Example " # {Press}}
@preamble{"" # {}}
@book(macro, author={{Research \& Examples}},
 title="An {\"O}mega {Study}
 of {TeX}", publisher=press, year=2000, month=jan)
'''
        # Keep testing case protection and corporate authors without redistributing ACL files.
        synthetic = '\n'.join(
            '@book{sample%d, author={{Example Research Group}}, title={Trial {L1} %d}, '
            'publisher={Sample Press}, year={2020}}' % (i, i) for i in range(7))
        cases = [(AUDIT, 2), (synthetic, 7), (macros, 1)]
        if ACL.is_file():
            cases.append((ACL.read_text(), 7))
        for text, count in cases:
            with self.subTest(count=count):
                self.src.write_text(text)
                self.src.chmod(0o640)
                inode = self.src.stat().st_ino
                report = json.loads(self.cli('validate_citations', '--json').stdout)
                self.assertEqual(report['total_entries'], count)
                self.cli('format_bibtex', '--replace-original')
                self.assertNotEqual(inode, self.src.stat().st_ino)
                self.assertEqual(self.src.stat().st_mode & 0o777, 0o640)
                result = self.src.read_text()
                self.assertEqual(fmt.signature(parse(text)), fmt.signature(parse(result)))
                if text == synthetic:
                    self.assertIn('Trial {L1} 6', result)
                    self.assertIn('{{Example Research Group}}', result)
                elif count == 7:
                    self.assertIn('Scalable training of {L1}-regularized log-linear models', result)
                    self.assertIn('{{American Psychological Association}}', result)
                self.assertEqual(set(self.root.iterdir()), {self.src})

    @unittest.skipUnless(TEX_AVAILABLE, 'needs system TeX Live and bubblewrap')
    def test_real_replacement_failure_is_non_destructive(self):
        for text in (AUDIT.replace('The TeXbook', r'\undefinedControl'), AUDIT.replace('@book', '@unknownstyleentry')):
            self.src.write_text(text)
            self.cli('format_bibtex', '--replace-original', success=False)
            self.assertEqual(self.src.read_text(), text)
            self.assertEqual(set(self.root.iterdir()), {self.src})


if __name__ == '__main__':
    unittest.main()
