# -*- coding: utf-8 -*-
"""Build guard (owner via Main 2026-12-10): a link must never go through a doubled path segment.

The day pages shipped hrefs like "p/p/tm-00006.html" (a 404) because a generator prefixed a path
that was already relative to /p/. This check fails the build if any page still has a doubled
segment (p/p/, en/en/, img/img/, assets/assets/) in an href or src, and reports (without failing)
local .html links whose target file does not exist, so the rest of the build keeps shipping while
the report lists what is left.

Usage:
    check_links.py ROOT
Exit 0 = clean (warnings allowed), 1 = doubled path found.
"""
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
REPORT = '/tmp/link-report.txt'

DOUBLED = re.compile(r'(?:href|src)="[^"]*?\b(p|en|img|assets|js|css)/\1/', re.I)
LOCAL = re.compile(r'(?:href|src)="((?!https?:|//|mailto:|tel:|#|/)[^"]+\.html)"')


def pages():
    for base, dirs, files in os.walk(ROOT):
        # only shipped pages: scripts/ and data/ never reach either host (see pages_deploy.sh)
        dirs[:] = [d for d in dirs if d not in ('.git', 'scripts', 'data', '.github')]
        if '/.git' in base:
            continue
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def main():
    doubled = []
    missing = []
    n = 0
    for path in pages():
        n += 1
        try:
            s = open(path, encoding='utf8', errors='ignore').read()
        except OSError:
            continue
        rel = os.path.relpath(path, ROOT)
        for m in DOUBLED.finditer(s):
            line = s.count('\n', 0, m.start()) + 1
            doubled.append('%s:%d %s' % (rel, line, m.group(0)[:90]))
        for m in LOCAL.finditer(s):
            target = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
            if not os.path.exists(target):
                missing.append('%s -> %s' % (rel, m.group(1)))

    if missing:
        with open(REPORT, 'w', encoding='utf8') as fh:
            fh.write('\n'.join(sorted(set(missing))) + '\n')
    print('check_links: %d pages, %d doubled-path links, %d local links with no target file'
          % (n, len(doubled), len(set(missing))))
    if missing:
        print('check_links: missing-target list written to %s (not fatal)' % REPORT)
    if doubled:
        for row in doubled[:40]:
            print('DOUBLED PATH', row)
        if len(doubled) > 40:
            print('... %d more' % (len(doubled) - 40))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
