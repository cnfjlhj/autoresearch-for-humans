#!/usr/bin/env python3
"""Preview/copy exact manuscript files between two local, quiescent directories.

No directory enumeration, deletion, Git, credentials, or network operations.
The preview binds both roots, the before/after content and the exact path list.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile


SUFFIXES = {'.tex', '.bib', '.bst', '.cls', '.sty', '.png', '.jpg', '.jpeg', '.pdf'}
COMPONENT = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]*\Z')
PRIVATE_NAME = re.compile(r'private|secret|credential|password', re.I)
# Defense in depth, not a comprehensive DLP scanner. Never print matching bytes.
SECRET = re.compile(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----|olp_[A-Za-z0-9]{20,}|'
                    rb'(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{20,}|'
                    rb'(?:api[_-]?key|access[_-]?token|password|secret[_-]?key)\s*[:=]\s*\S+', re.I)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def directory(path):
    path = Path(path)
    if '..' in path.parts or ':' in str(path) or not path.is_dir():
        raise ValueError('expected an existing local directory')
    absolute = path.absolute()
    if any(p.is_symlink() for p in (absolute, *absolute.parents)):
        raise ValueError('symlink in root path')
    return absolute


def entry(root, name, *, required):
    parts = name.split('/')
    if (not all(COMPONENT.fullmatch(p) and not PRIVATE_NAME.search(p) for p in parts)
            or Path(name).suffix.lower() not in SUFFIXES):
        raise ValueError('not an allowed manuscript path')
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise ValueError('symlink in manuscript path')
    try:
        st = path.stat()
    except FileNotFoundError:
        if required:
            raise ValueError('missing source file') from None
        return None
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise ValueError('expected a regular non-linked file')
    data = path.read_bytes()
    if SECRET.search(data):
        raise ValueError('possible credential in selected file; refused')
    return data


def prepare(source, destination, paths, apply=None):
    src, dst = directory(source), directory(destination)
    if src == dst or src in dst.parents or dst in src.parents:
        raise ValueError('roots must be disjoint')
    if not paths or len(paths) != len(set(paths)):
        raise ValueError('provide a nonempty list of unique, exact relative paths')
    rows, copies = [], {}
    for name in sorted(paths):
        data = entry(src, name, required=True)
        old = entry(dst, name, required=False)
        rows.append({'path': name, 'before': digest(old) if old is not None else None,
                     'after': digest(data)})
        if old != data:
            copies[name] = data
    plan = {'from': str(src), 'to': str(dst), 'files': rows}
    plan_hash = digest(json.dumps(plan, sort_keys=True).encode())
    if apply is not None:
        if apply != plan_hash:
            raise ValueError('preview changed: review a fresh plan before copying')
        # Atomic per file, not a multi-file transaction. Do not use concurrently.
        for name, data in copies.items():
            target = dst / name
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = tempfile.NamedTemporaryFile(dir=target.parent, delete=False)
            pending = Path(tmp.name)
            try:
                with tmp:
                    tmp.write(data)
                os.replace(pending, target)
            finally:
                pending.unlink(missing_ok=True)
    return dict(plan, preview_sha256=plan_hash, applied=apply is not None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('destination')
    parser.add_argument('paths', nargs='+')
    parser.add_argument('--apply', metavar='PREVIEW_SHA256', help='apply exactly this LOCAL preview')
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(**vars(args)), indent=2))
    except (ValueError, OSError) as e:
        parser.exit(1, f'refused: {e}\n')


if __name__ == '__main__':
    main()
