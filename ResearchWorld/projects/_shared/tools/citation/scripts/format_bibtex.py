#!/usr/bin/env python3
"""Format BibTeX layout without rewriting field values or implicitly replacing input."""
import argparse
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

from bibtex_reader import Entry, citation_key_identity, parse


ORDER = 'author editor title booktitle journal year month volume number pages publisher address edition series school institution organization howpublished doi url isbn issn note abstract keywords'.split()


def render(e):
    names = sorted(e.fields, key=lambda k: ORDER.index(k) if k in ORDER else len(ORDER))
    width = max(map(len, names), default=0)
    fields = ',\n'.join(f'  {k:<{width}} = {e.fields[k]}' for k in names)
    return f'@{e.kind}{{{e.key},\n' + fields + '\n}'


def sort_key(e, by):
    if by == 'key':
        return e.key.lower()
    value = (e.values.get(by) or e.fields.get(by) or '').lower()
    if by == 'author':
        return value.split(',')[0] if ',' in value else (value.split() or ['zzz'])[0]
    return value or ('9999' if by == 'year' else '')


def signature(pieces):
    return ([(e.kind, e.key, e.fields, e.values) for e in pieces if isinstance(e, Entry)],
            ''.join(piece for piece in pieces if isinstance(piece, str)))


def formatted(text, deduplicate=False, sort_by=None, descending=False):
    pieces = parse(text)
    entries = [p for p in pieces if isinstance(p, Entry)]
    if not entries:
        raise ValueError('no bibliography entries')
    kept, dropped = [], []
    keys, dois = set(), set()
    plan = []
    for p in pieces:
        if isinstance(p, Entry):
            doi = (p.values.get('doi') or '').strip().casefold()
            key_id = citation_key_identity(p.key)
            if deduplicate and (key_id in keys or doi and doi in dois):
                dropped.append(p.key)
                continue
            keys.add(key_id)
            if doi:
                dois.add(doi)
            kept.append(p)
        plan.append(p)
    if sort_by:
        if any('crossref' in e.fields for e in kept):
            raise ValueError('cannot safely reorder entries with crossref dependencies')
        # A partially unresolved expression can still depend on a known macro.
        # Do not move records through a redefinition even when we cannot expand it.
        seen_entry = False
        for p in plan:
            if isinstance(p, Entry):
                seen_entry = True
            elif seen_entry and p.lower().startswith('@string'):
                raise ValueError('cannot safely sort across interleaved @string definitions')
        ordered = iter(sorted(kept, key=lambda e: sort_key(e, sort_by), reverse=descending))
        plan = [next(ordered) if isinstance(p, Entry) else p for p in plan]
    output = ''.join(render(p) if isinstance(p, Entry) else p for p in plan)
    if signature(parse(output)) != signature(plan):
        raise ValueError('round-trip changed entries, field expressions/values or directives')
    return output, [e.key for e in entries], dropped


TEX = r'''\documentclass{article}
\begin{document}
\nocite{*}
\bibliographystyle{plain}
\bibliography{refs}
\end{document}
'''


def compile_plain(text, keys):
    """Exercise a real plain.bst document. No host home, network or shell escape.

    Only --replace-original needs this optional Linux/TeX Live verifier. Fail
    closed if it is unavailable, complains, or does not typeset every key.
    """
    with tempfile.TemporaryDirectory(prefix='bib-verify-') as tmp:
        work = Path(tmp)
        (work / 'main.tex').write_text(TEX, encoding='utf-8')
        (work / 'refs.bib').write_bytes(text.encode())
        sandbox = ['/usr/bin/bwrap', '--unshare-all', '--die-with-parent', '--new-session',
                   '--cap-drop', 'ALL', '--dev', '/dev', '--tmpfs', '/tmp']
        for path in ('/usr/lib', '/usr/lib64', '/usr/share/texlive', '/usr/share/texmf',
                     '/etc/texmf', '/var/lib/texmf', '/usr/share/fonts'):
            if Path(path).is_dir():
                sandbox += ['--ro-bind', path, path]
        sandbox += ['--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64']
        for exe in ('pdflatex', 'bibtex'):
            dest = Path('/usr/bin') / exe
            sandbox += ['--ro-bind', str(dest.resolve(strict=True)), str(dest)]
        sandbox += ['--bind', tmp, '/work', '--chdir', '/work', '--']
        latex = ['/usr/bin/pdflatex', '-no-shell-escape', '-halt-on-error', '-interaction=batchmode', 'main.tex']
        env = {'PATH': '/usr/bin', 'HOME': '/tmp', 'LC_ALL': 'C', 'openin_any': 'p', 'openout_any': 'p'}
        for command in (latex, ['/usr/bin/bibtex', 'main'], latex, latex):
            with (work / 'driver.out').open('wb') as log:
                proc = subprocess.run(sandbox + command, cwd=tmp, env=env, stdin=subprocess.DEVNULL,
                                      stdout=log, stderr=subprocess.STDOUT, timeout=45)
            if proc.returncode:
                detail = (work / 'driver.out').read_bytes()[-500:].decode(errors='replace')
                raise ValueError(f'isolated {Path(command[0]).name} failed ({proc.returncode}): {detail}')
        blg = (work / 'main.blg').read_text(errors='replace')
        if 'Warning--' in blg:
            raise ValueError('plain.bst reported a BibTeX warning: ' + blg.split('Warning--', 1)[1].splitlines()[0])
        bbl = (work / 'main.bbl').read_bytes()
        seen = re.findall(r'^\\bibitem\{([^{}\n]+)\}', bbl.decode().split('\\begin{thebibliography}', 1)[-1], re.M)
        if sorted(seen) != sorted(keys) or not (work / 'main.pdf').stat().st_size:
            raise ValueError('plain.bst compilation did not produce the expected bibliography and PDF')
        return bbl


def stamp(st):
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def format_file(source, *, output=None, replace_original=False, **options):
    source = Path(source)
    if replace_original and (output is not None or source.is_symlink()):
        raise ValueError('replacement requires a non-symlink source and no --output')
    # Keep this descriptor alive through verification and replacement so an
    # unlinked original inode cannot be reused by a concurrent replacement.
    with source.open('rb') as original_file:
        return _format_open(source, original_file, output, replace_original, options)


def _format_open(source, original_file, output, replace_original, options):
    st = os.fstat(original_file.fileno())
    if not stat.S_ISREG(st.st_mode):
        raise ValueError('source must be a regular file')
    original = original_file.read()
    text = original.decode('utf-8')
    result, keys, dropped = formatted(text, **options)
    if replace_original:
        if dropped:
            raise ValueError('deduplication removed entries; review a new output instead of replacing the original')
        if compile_plain(text, keys) != compile_plain(result, keys):
            raise ValueError('plain.bst bibliography changed; original not replaced')
        # The verifier already requires Linux. Serialize the final check/rename
        # among formatter instances; unrelated writers need not honor flock.
        import fcntl
        with tempfile.NamedTemporaryFile(dir=source.parent, delete=False) as f:
            stage = Path(f.name)
            try:
                f.write(result.encode())
                f.flush()
                os.fchmod(f.fileno(), stat.S_IMODE(st.st_mode))
                os.fsync(f.fileno())
                fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(fd, 'rb') as current:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    if (stamp(os.fstat(fd)) != stamp(st) or current.read() != original
                            or stamp(source.lstat()) != stamp(st)):
                        raise ValueError('source changed during verification; original not replaced')
                    os.replace(stage, source)
            finally:
                stage.unlink(missing_ok=True)
        path = source
    elif output is not None:
        path = Path(output)
        with path.open('xb') as f:  # O_EXCL rejects existing files, links and aliases of source.
            f.write(result.encode())
    else:
        with tempfile.NamedTemporaryFile(prefix='formatted-', suffix='.bib', delete=False) as f:
            f.write(result.encode())
            path = Path(f.name)
    print(f'Parsed {len(keys)} entries; removed {len(dropped)}' + (': ' + ', '.join(dropped) if dropped else '')
          + f'; wrote {len(keys) - len(dropped)} entries.', file=sys.stderr)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('-o', '--output', help='new output path (default: new temporary .bib; path printed to stdout)')
    group.add_argument('--replace-original', action='store_true',
                       help='atomically replace only after original and candidate pass isolated plain.bst verification')
    parser.add_argument('--deduplicate', action='store_true', help='keep first entry per citation key or literal DOI')
    parser.add_argument('--sort', choices=['key', 'year', 'author', 'title'])
    parser.add_argument('--descending', action='store_true')
    parser.add_argument('--no-fix', action='store_true', help=argparse.SUPPRESS)  # old flag; values are never rewritten
    args = parser.parse_args()
    try:
        path = format_file(args.file, output=args.output, replace_original=args.replace_original,
                           deduplicate=args.deduplicate, sort_by=args.sort, descending=args.descending)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'format_bibtex: {exc}\n')
    print(path)


if __name__ == '__main__':
    main()
