#!/usr/bin/env python3
"""Search selected StudyArea reading surfaces locally. No index writes or network."""
import argparse
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote

DEFAULT_ROOT = Path(__file__).resolve().parents[4] / 'StudyArea'
AREAS = {'notes', 'handouts', 'paper-reading', 'notes-paper', 'systematic-learning'}
SKIP = {'repo', 'repos', 'node_modules', 'assets', 'figures', 'segments', 'vendor', 'build',
        'drafts', 'reviews', 'private', 'raw', 'evidence', 'originals', 'source', 'video', 'film'}
MAX_BYTES = 12 * 1024 * 1024


def allowed(relative):
    parts = relative.parts
    if not parts or parts[0] not in AREAS:
        return False
    for i, name in enumerate(parts):
        if name == 'source' and parts[0] == 'handouts' and parts[i+1:i+2] == ('chapters',):
            continue
        if name.startswith(('.', '_')) or name.casefold() in SKIP:
            return False
    return True


def readable(rel):
    if rel.name == 'query_pack.md' or not allowed(rel):
        return False
    if rel.parts[0] == 'handouts':
        return (rel.name in {'lecture_notes.tex', 'lecture_notes.md'} or
                (rel.parts[-3:-1] == ('source', 'chapters') and rel.suffix == '.tex'))
    if rel.parts[0] in {'notes-paper', 'paper-reading'}:
        return rel.name == 'index.html'
    return rel.suffix == '.md'


def sources(root, scope):
    rel = Path(scope)
    if not allowed(rel) or rel.is_absolute():
        raise ValueError('Choose a permitted StudyArea subdirectory, without traversal.')
    target = root / rel
    if target.resolve() != target or not target.is_dir():
        raise ValueError('Scope must be an existing non-symlink directory.')
    def fail(error):
        raise error
    for folder, dirs, files in os.walk(target, onerror=fail):
        here = Path(folder)
        base = here.relative_to(root)
        dirs[:] = sorted(d for d in dirs if not (here / d).is_symlink() and allowed(base / d))
        # Some long-form handouts keep the actual prose in source/chapters.
        chapters = here / 'source' / 'chapters'
        if base.parts[0] == 'handouts' and not (here / 'source').is_symlink() and not chapters.is_symlink() and chapters.is_dir():
            for path in sorted(chapters.glob('*.tex')):
                if not path.is_symlink() and path.is_file() and readable(path.relative_to(root)):
                    yield path
        for name in sorted(files):
            path = here / name
            if readable(base / name) and not path.is_symlink() and path.is_file():
                yield path


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hidden = 0
        self.lines = []
        self.parts = []
        self.start = None

    def flush(self):
        if self.parts:
            line = ''.join(self.parts).strip()
            if line:
                self.lines.append((self.start, line))
            self.parts.clear()

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'template', 'svg'):
            self.flush()
            self.hidden += 1
        elif tag in ('br', 'div', 'li', 'p', 'tr', 'td', 'section', 'h1', 'h2', 'h3', 'h4', 'pre'):
            self.flush()

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'template', 'svg') and self.hidden:
            self.hidden -= 1
        if tag not in ('a', 'em', 'strong', 'i', 'b', 'code', 'mark', 'span', 'sub', 'sup'):
            self.flush()

    def handle_data(self, text):
        if self.hidden:
            return
        start = self.getpos()[0]
        for offset, line in enumerate(text.split('\n')):
            number = start + offset
            if number != self.start:
                self.flush()
                self.start = number
            if line:
                self.parts.append(line)


def passages(path):
    text = path.read_text(encoding='utf-8-sig')
    if path.suffix != '.html':
        return enumerate(text.splitlines(), 1)
    parser = VisibleText()
    parser.feed(text)
    parser.close()
    parser.flush()
    return parser.lines


def lookup(root, scopes, query, limit=6):
    terms = list(dict.fromkeys(query.casefold().split()))
    if not terms or len(terms) > 16 or len(query) > 256:
        raise ValueError('Supply 1–16 space-separated search terms (up to 256 characters).')
    paths = sorted({p for scope in scopes for p in sources(root, scope)})
    skipped, matches = [], []
    for path in paths:
        rel = path.relative_to(root).as_posix()
        try:
            if path.stat().st_size > MAX_BYTES:
                skipped.append(rel)
                continue
            rows = passages(path)
        except (UnicodeError, OSError, ValueError):
            skipped.append(rel)
            continue
        best = None
        for number, line in rows:
            if len(line) > 24000:
                if not skipped or skipped[-1] != rel:
                    skipped.append(rel)
                continue
            if not line.strip():
                continue
            lower = line.casefold()
            hits = [t for t in terms if t in lower]
            if not hits:
                continue
            weight = (len(hits), int(bool(re.match(r'^(?:#+ |\\(?:sub)*section\{)', line))),
                      sum(t in rel.casefold() for t in terms))
            if best is None or weight > best[0]:
                start = max(0, min(lower.index(t) for t in hits) - 50)
                best = weight, {'path': rel, 'line': number, 'terms': hits,
                                'excerpt': ' '.join(line[start:start+200].split())}
        if best:
            matches.append(best)
    matches.sort(key=lambda item: item[0], reverse=True)
    return {'scope': scopes, 'files': len(paths), 'skipped': skipped, 'matching_files': len(matches),
            'candidates': [r for _, r in matches[:limit]]}


def unlisted(root, scopes):
    index = root / 'TOPICAL-INDEX.md'
    if index.is_symlink():
        raise ValueError('Refusing an aliased index.')
    targets = re.findall(r'\]\(([^)]+)\)', index.read_text(encoding='utf-8'))
    links = {Path(unquote(s.split('#')[0])).as_posix() for s in targets}
    directories = set()
    for scope in scopes:
        for path in sources(root, scope):
            rel = path.relative_to(root)
            if rel.parts[-3:-1] == ('source', 'chapters'):
                rel = rel.parent.parent
            folder = rel.parent.as_posix()
            if not any(s == folder or s.startswith(folder + '/') for s in links):
                directories.add(folder)
    return {'scope': scopes, 'unlisted_directories': sorted(directories)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query', nargs='?', help='Space-separated terms; more matching terms rank first')
    parser.add_argument('--root', type=Path, default=DEFAULT_ROOT)
    parser.add_argument('--scope', action='append', required=True, help='Authorized relative directory; repeat to combine')
    parser.add_argument('--limit', type=int, default=6)
    parser.add_argument('--unlisted', action='store_true', help='Only list reading directories missed by TOPICAL-INDEX links')
    args = parser.parse_args()
    if args.unlisted == bool(args.query) or not 1 <= args.limit <= 30:
        parser.error('Choose a query or --unlisted; --limit must be 1–30.')
    try:
        root = args.root.resolve(strict=True)
        data = unlisted(root, args.scope) if args.unlisted else lookup(root, args.scope, args.query, args.limit)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(data, ensure_ascii=False, indent=2))
    if data.get('skipped'):
        print('Partial coverage: inspect skipped paths before drawing conclusions.', file=sys.stderr)


if __name__ == '__main__':
    main()
