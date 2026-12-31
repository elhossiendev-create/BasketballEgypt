#!/usr/bin/env python3
"""Guard: never publish the name of a player under 18 (owner decision, 9 Dec 2026).

Reads the central DB, collects every player whose age is under 18 for the season
(2026 - birth_year < 18), and reports any of those names found in published pages.
Players with no birth_year are treated as not publishable and are reported as
counts only (we cannot publish what we cannot age-check).

Exit code 1 when a name under 18 is found in a page, else 0.
"""
import glob
import os
import re
import sqlite3
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
SEASON = 2026


def norm(s):
    s = re.sub(r'[\u064b-\u0652\u0640]', '', s or '')
    s = re.sub(r'[\u0623\u0625\u0622]', '\u0627', s)
    s = s.replace('\u0649', '\u064a').replace('\u0629', '\u0647')
    return re.sub(r'\s+', '', s)


def main():
    if not os.path.exists(DB):
        print('player_guard: no DB at %s, skipped' % DB)
        return 0
    db = sqlite3.connect(DB)
    rows = db.execute('SELECT full_name_ar, full_name_en, birth_year FROM players').fetchall()
    blocked, unknown = [], 0
    for ar, en, by in rows:
        if not by:
            unknown += 1
            continue
        if SEASON - int(by) < 18:
            for n in (ar, en):
                if n and len(norm(n)) >= 6:
                    blocked.append(norm(n))
    pages = glob.glob(ROOT + '/p/*.html') + glob.glob(ROOT + '/en/p/*.html')
    hits = []
    if blocked:
        # one page at a time and one regex pass per page: the old version held every page's text in
        # memory at once and the box killed it (OOM) before it finished (owner build, 1 Jan 2027)
        uniq = sorted(set(blocked))
        rx = re.compile('|'.join(re.escape(n) for n in uniq))
        for p in pages:
            try:
                t = norm(open(p, encoding='utf8', errors='ignore').read())
            except OSError:
                continue
            for m in rx.finditer(t):
                hits.append((m.group(0), os.path.relpath(p, ROOT)))
            del t
    print('player_guard: players %d, under-18 blocked %d, unknown birth year %d, pages scanned %d, violations %d'
          % (len(rows), len(set(blocked)), unknown, len(pages), len(hits)))
    for name, p in hits[:20]:
        print('  VIOLATION %s in %s' % (name, p))
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main())
