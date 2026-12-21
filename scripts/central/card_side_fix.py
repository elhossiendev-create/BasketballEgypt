# -*- coding: utf-8 -*-
"""Make a match card's two sides follow the database order (home first, then the away side).

Used after a stored result was corrected the other way round (match 5354, 18 Dec 2026): the
match page and the day page are rebuilt from the database, but pages whose cards are written
by other generators (matches.html, the stage page) keep the old order until their next full
build. This swaps the two <span class="tb"> sides in place so the card reads like the database.

Usage: card_side_fix.py ROOT MID [MID ...]
"""
import html
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
MIDS = [int(x) for x in sys.argv[2:] if x.isdigit()]
DB = '/tmp/central/multi_v3.db'

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
SIDE = re.compile(r'<span class="tb">(.*?)<b class="sv">(\d+)</b></span>', re.S)
VS = re.compile(r'<span class="tb">.*?</span><b class="sv">\d+</b></span><span class="vsm">.*?</span>'
                r'<span class="tb">.*?</span><b class="sv">\d+</b></span>', re.S)

for mid in MIDS:
    m = db.execute("""select ta.name_ar a, m.score_a sa, tb.name_ar b, m.score_b sb
                      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                      where m.id=?""", (mid,)).fetchone()
    if not m or m['sa'] is None:
        print('match %d: no result' % mid); continue
    for f in os.listdir(os.path.join(ROOT, 'p')):
        if not f.endswith('.html'):
            continue
        p = os.path.join(ROOT, 'p', f)
        s = open(p, encoding='utf-8').read()
        if 'data-mu="m-%d.html"' % mid not in s:
            continue
        i = s.find('data-mu="m-%d.html"' % mid)
        seg = s[i:i + 1200]
        vs = VS.search(seg)
        if not vs:
            continue
        sides = SIDE.findall(vs.group(0))
        if len(sides) != 2:
            continue
        n1 = re.sub(r'<[^>]+>', '', sides[0][0]).strip()
        n2 = re.sub(r'<[^>]+>', '', sides[1][0]).strip()
        if n1 == m['a'] and sides[0][1] == str(m['sa']) and sides[1][1] == str(m['sb']):
            continue  # already in database order with the database scores
        # keep each team's markup, but put the sides in database order with the database scores
        h = {n1: sides[0][0], n2: sides[1][0]}
        new = ('<span class="tb">%s<b class="sv">%s</b></span><span class="vsm">–</span>'
               '<span class="tb">%s<b class="sv">%s</b></span>') % (h[m['a']], m['sa'], h[m['b']], m['sb'])
        s = s[:i] + seg.replace(vs.group(0), new, 1) + s[i + 1200:]
        open(p, 'w', encoding='utf-8').write(s)
        print('%s: card m-%d swapped to %s %s – %s %s' % (f, mid, m['a'], m['sa'], m['b'], m['sb']))
