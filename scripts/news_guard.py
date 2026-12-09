# -*- coding: utf-8 -*-
"""Guard for the owner decision of 9 Dec 2026: no news at all, automatic or written.

data/news-frozen.txt holds every news page that existed when the decision was taken.
This script only reports: it never deletes or edits a page. If a build creates a news
page outside the frozen list, the last line of the build says so.

Usage: python3 news_guard.py [ROOT]
"""
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
FROZEN = os.path.join(ROOT, 'data', 'news-frozen.txt')


def current(root):
    out = []
    for sub in ('p', os.path.join('en', 'p')):
        d = os.path.join(root, sub)
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if not f.endswith('.html'):
                continue
            if f.startswith('news-') or f.startswith('en-news-'):
                out.append(sub.replace(os.sep, '/') + '/' + f)
    return sorted(out)


def main():
    with open(FROZEN, encoding='utf8') as f:
        frozen = set(x.strip() for x in f if x.strip())
    now = current(ROOT)
    new = [p for p in now if p not in frozen]
    gone = [p for p in sorted(frozen) if p not in set(now)]
    print('news guard: frozen %d, on disk %d, new %d, missing %d' % (
        len(frozen), len(now), len(new), len(gone)))
    for p in new[:20]:
        print('NEW NEWS PAGE (owner rule: no news): ' + p)
    for p in gone[:20]:
        print('MISSING NEWS PAGE (owner rule: old pages stay): ' + p)


if __name__ == '__main__':
    main()
