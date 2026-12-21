# -*- coding: utf-8 -*-
"""Rebuild the match cards on group pages so a finished match shows its score.

A group page built before a result landed keeps the fixture form of the card («A × B»), and the
stage page copies those cards, so a page full of results showed no scores. This rewrites the card
of every finished match on the given groups from the database, using the same card renderer the
site's builders use.

Usage: group_cards_rescore.py ROOT <group_id>...
"""
import importlib.util
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
GIDS = [int(x) for x in sys.argv[2:]]


def _mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


MC = _mod('mc', '/tmp/central/match_card.py')
TL = _mod('tl', '/tmp/central/team_link.py')
MC.load_coaches()
MC.load_stages()

db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row

for gid in GIDS:
    g = db.execute("""select g.id, g.name_ar, g.stage_id, st.tournament_id tid
                      from groups g join stages st on st.id=g.stage_id where g.id=?""", (gid,)).fetchone()
    if not g:
        print('missing group', gid)
        continue
    ra = db.execute("""select a.results_allowed from tournaments t join age_groups a on a.id=t.age_group_id
                       where t.id=?""", (g['tid'],)).fetchone()[0]
    p = os.path.join(ROOT, 'p', 'g-%d.html' % gid)
    if not os.path.exists(p):
        print('missing page', p)
        continue
    s = open(p, encoding='utf8').read()
    changed = 0

    def repl(m):
        global changed
        mid = int(m.group(1))
        r = db.execute("""select m.id,m.match_date d,m.match_time tm,m.status st,m.is_walkover wo,m.score_a sa,m.score_b sb,
                          ta.name_ar na,tb.name_ar nb,ta.id ia,tb.id ib,v.name_ar vn,v.map_url vmu
                          from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
                          left join venues v on v.id=m.venue_id where m.id=?""", (mid,)).fetchone()
        if not r or r['st'] != 'finished' or r['sa'] is None or not ra:
            return m.group(0)
        if 'class="sv"' in m.group(0):
            return m.group(0)          # already carries a score
        pa = TL.get(ROOT, g['tid'], r['ia']) if r['ia'] else None
        pb = TL.get(ROOT, g['tid'], r['ib']) if r['ib'] else None
        href = 'm-%d.html' % mid if os.path.exists(os.path.join(ROOT, 'p', 'm-%d.html' % mid)) else None
        changed += 1
        return MC.card(MC.label_for(g['tid'], g['stage_id']), r['d'], r['tm'], r['na'], pa, r['nb'], pb,
                       r['vn'] or None, r['vmu'] or None, False, pref='', href=href,
                       score=(r['sa'], r['sb'], bool(r['wo'])), mid=mid if href else None,
                       tids=(r['ia'], r['ib']))

    new = re.sub(r'<div class="mc" data-mu="m-(\d+)\.html">.*?(?=<div class="mc"|</div></div>|$)', repl, s, flags=re.S)
    if new != s:
        open(p, 'w', encoding='utf8').write(new)
    print('g-%d: %d card(s) rebuilt with the score' % (gid, changed))
