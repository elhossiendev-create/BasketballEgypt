# -*- coding: utf-8 -*-
"""Put the result on a match page that was built before the match was played.

The per-match page builder (seo_pages.py) is disabled, so a page created for a fixture keeps
saying «موعد ومكان مباراة» after the result is recorded. This adds the result line the page
would have had, in the same markup, for every match whose page shows no result yet.

Usage: match_result_inject.py ROOT [--apply] [--stage STAGE_ID]
"""
import html
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    apply_ = '--apply' in sys.argv
    root = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
    sid = None
    for a in sys.argv[1:]:
        if a.startswith('--stage='):
            sid = int(a.split('=', 1)[1])
    con = sqlite3.connect(DB)
    teams = {r[0]: r[1] for r in con.execute('select id,name_ar from teams')}
    q = "select id,team_a_id,team_b_id,score_a,score_b from matches where status='finished' and score_a is not null"
    if sid:
        q += ' and stage_id=%d' % sid
    fixed = 0
    for mid, a, b, sa, sb in con.execute(q):
        p = os.path.join(root, 'p', 'm-%d.html' % mid)
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        # a finished match must not still carry the fixture line («موعد ومكان مباراة …»)
        s2 = re.sub(r'<p>موعد ومكان مباراة [^<]*</p>', '', s)
        if 'نتيجة المباراة' in s:
            if s2 != s:
                fixed += 1
                if apply_:
                    open(p, 'w', encoding='utf-8').write(s2)
            continue
        s = s2
        line = '<p>نتيجة المباراة: %s %d - %d %s.</p>' % (html.escape(teams.get(a, '')), sa, sb, html.escape(teams.get(b, '')))
        m = re.search(r'<div class="vs">.*?</div>', s, re.S)
        if not m:
            m = re.search(r'</h1>', s, re.S)
        if not m:
            continue
        s = s[:m.end()] + line + s[m.end():]
        fixed += 1
        if apply_:
            open(p, 'w', encoding='utf-8').write(s)
    print('match pages without a result line: %d%s' % (fixed, '' if apply_ else ' (dry run)'))


if __name__ == '__main__':
    main()
