"""Find capitalization mistakes in Markdown links using Git's recorded paths."""

import argparse
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys
from urllib.parse import quote, unquote


# Deliberately limited to simple, single-line Markdown links and images.
LINK = re.compile(r'(?<!\\)\[[^\[\]]*\]\(\s*([^\s()<>]+)(?:\s+"[^"]*")?\s*\)')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')


def links(text):
    """Yield the line number and destination of each link outside code."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = None
        elif marker:
            fence = marker[1]
        else:
            prose = re.sub(r'(`+).+?\1', '', line)
            for match in LINK.finditer(prose):
                yield number, match[1]


def path_index(files):
    """Keep every spelling so we never guess between names like A.md and a.md."""
    names = {'.'}
    for name in files:
        while name and name not in names:
            names.add(name)
            name = posixpath.dirname(name)
    index = {}
    for name in names:
        index.setdefault(name.casefold(), set()).add(name)
    return index


def correction(source, url, index):
    """Return a corrected URL only when one tracked spelling matches."""
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:|^//', url):
        return None
    path = re.split(r'[?#]', url, maxsplit=1)[0]
    if not path:
        return None

    parent = posixpath.dirname(source)
    absolute = path.startswith('/')
    target = unquote(path[1:]) if absolute else posixpath.join(parent, unquote(path))
    target = posixpath.normpath(target)
    choices = index.get(target.casefold(), set())
    if len(choices) != 1 or target in choices:
        return None

    actual = next(iter(choices))
    fixed = '/' + actual if absolute else posixpath.relpath(actual, parent or '.')
    if path.endswith('/'):
        fixed += '/'
    return quote(fixed, safe='/') + url[len(path):]


def check(repo):
    """Read tracked Markdown in the working tree and compare with the Git index."""
    top = subprocess.check_output(['git', '-C', repo, 'rev-parse', '--show-toplevel'])
    root = Path(os.fsdecode(top).rstrip('\n')).resolve()
    raw = subprocess.check_output(['git', '-C', root, 'ls-files', '--cached', '-z'])
    files = [os.fsdecode(name) for name in raw.split(b'\0') if name]
    index = path_index(files)
    scanned = issues = 0
    for name in files:
        if not name.lower().endswith('.md'):
            continue
        doc = root / name
        if doc.is_symlink() or not doc.is_file():
            continue
        if not doc.resolve().is_relative_to(root):
            continue
        scanned += 1
        for line, url in links(doc.read_text(encoding='utf-8')):
            fixed = correction(name, url, index)
            if fixed:
                print(f'{name}:{line}: {url} -> {fixed}')
                issues += 1
    print(f'Markdown files checked: {scanned}. Case mismatches: {issues}.')
    return 1 if issues else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', nargs='?', default='.', help='Git checkout (default: current directory)')
    args = parser.parse_args()
    try:
        return check(args.repo)
    except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
        print(f'LinkCase could not finish: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
