# -*- coding: utf-8 -*-
"""Indexing audit: run before every deploy.

    python3 _gen/audit_indexing.py /path/to/site

Checks, exit code 1 on any violation:
  1. every HTML page has exactly one canonical link
  2. every auto-generated match/preview news page is noindex
  3. no noindex page is listed in a sitemap
  4. every page listed in a sitemap exists on disk
"""
import glob
import os
import re
import sys

AUTO = re.compile(r'news-(?:match|preview)-\d+\.html$')


def main(root):
    pages = [f for f in glob.glob(os.path.join(root, '**', '*.html'), recursive=True)
             if '_gen' not in os.path.relpath(f, root).split(os.sep)]
    problems = []
    canon_of = {}
    for f in pages:
        rel = os.path.relpath(f, root).replace(os.sep, '/')
        html = open(f, encoding='utf8', errors='replace').read()
        n = len(re.findall(r'rel=["\']canonical["\']', html))
        if n != 1:
            problems.append('%s: %d canonical tags' % (rel, n))
        if AUTO.search(rel) and 'noindex' not in html:
            problems.append('%s: auto page without noindex' % rel)
        canon_of[rel] = html
    noindex = {rel for rel, h in canon_of.items() if 'noindex' in h}
    listed = set()
    for sm in glob.glob(os.path.join(root, 'sitemap*.xml')):
        s = open(sm, encoding='utf8').read()
        for loc in re.findall(r'<loc>([^<]+)</loc>', s):
            rel = loc.replace('https://egybasketball.com/', '').lstrip('/')
            if not rel:
                continue
            listed.add(rel)
            if not os.path.exists(os.path.join(root, rel)):
                problems.append('%s: sitemap entry with no file %s' % (os.path.basename(sm), rel))
            if rel in noindex:
                problems.append('%s: noindex page listed in %s' % (rel, os.path.basename(sm)))
    print('pages %d | noindex %d | sitemap urls %d | auto pages %d'
          % (len(pages), len(noindex), len(listed), sum(1 for p in pages if AUTO.search(p))))
    for p in problems[:40]:
        print('  PROBLEM', p)
    if not problems:
        print('  no indexing problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
