#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create p/g-<id>.html for a group that has no page yet, by cloning a sibling group page.

A group created after the site was generated (a new round-robin, a new placement group) has no
page, so the stage page's link to it would 404 and its table would never be published. This copies
the shell of an existing group page of the same competition, points its links at the new group and
stage, and rebuilds the «المباريات» cards from the new group's matches. The standings table is left
to group_table_refresh.py, which rewrites it from the DB.

Usage: group_page_clone.py ROOT NEW_GROUP_ID --from SOURCE_GROUP_ID [--dry]
"""
import html
import io
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm'
ROOT = ROOT.rstrip('/')
GID = int(sys.argv[2])
SRC = int(sys.argv[sys.argv.index('--from') + 1])
DRY = '--dry' in sys.argv
sys.path.insert(0, '/tmp/central')
import match_card as MC          # noqa: E402
import team_link as TL           # noqa: E402

MC.load_coaches()
MC.load_stages()
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
E = html.escape

target = '%s/p/g-%d.html' % (ROOT, GID)
src = '%s/p/g-%d.html' % (ROOT, SRC)
if os.path.exists(target):
    print('g-%d page already exists' % GID)
    sys.exit(0)
if not os.path.exists(src):
    print('source page g-%d missing' % SRC)
    sys.exit(1)

g = c.execute('select id,stage_id,name_ar from groups where id=?', (GID,)).fetchone()
gs = c.execute('select id,stage_id,name_ar from groups where id=?', (SRC,)).fetchone()
st = c.execute('select id,tournament_id,name_ar from stages where id=?', (g['stage_id'],)).fetchone()
st0 = c.execute('select id,tournament_id,name_ar from stages where id=?', (gs['stage_id'],)).fetchone()
ra = c.execute('select a.results_allowed from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?',
               (st['tournament_id'],)).fetchone()[0]

cards = []
for m in c.execute("""select m.match_date d,m.match_time tm,m.status st,m.is_walkover wo,m.score_a sa,m.score_b sb,
        coalesce(ta.name_ar,m.slot_a) na,coalesce(tb.name_ar,m.slot_b) nb,ta.id ia,tb.id ib,
        v.name_ar vn,v.map_url vmu,m.id mid
      from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
      left join venues v on v.id=m.venue_id
      where m.group_id=? and m.status!='cancelled'
      order by m.match_date is null,m.match_date,m.match_time,m.id""", (GID,)).fetchall():
    if not ra and m['st'] == 'finished':
        continue
    if not m['na'] or not m['nb']:
        continue
    pa = TL.get(ROOT, st['tournament_id'], m['ia']) if m['ia'] else None
    pb = TL.get(ROOT, st['tournament_id'], m['ib']) if m['ib'] else None
    mh = 'm-%d.html' % m['mid'] if os.path.exists(ROOT + '/p/m-%d.html' % m['mid']) else None
    cards.append(MC.card(MC.label_for(st['tournament_id'], st['id']), m['d'], m['tm'], m['na'], pa, m['nb'], pb,
                         m['vn'] or None, m['vmu'] or None, m['st'] == 'postponed', pref='', href=mh,
                         score=(m['sa'], m['sb'], bool(m['wo'])) if (m['st'] == 'finished' and ra) else None,
                         mid=m['mid'] if mh else None, tids=(m['ia'], m['ib'])))

s = io.open(src, encoding='utf8').read()
s = s.replace('g-%d.html' % SRC, 'g-%d.html' % GID)
s = s.replace('g-%d' % SRC, 'g-%d' % GID)
if st0['id'] != st['id']:
    s = s.replace('st-%d.html' % st0['id'], 'st-%d.html' % st['id'])
if gs['name_ar'] != g['name_ar']:
    s = s.replace(E(gs['name_ar']), E(g['name_ar']))

# rebuild the cards region: from the first card to the «كل المباريات» link
i = s.find('<div class="mc')
j = s.find('<p><a href="matches.html">', i)
if i > 0 and j > i:
    s = s[:i] + ''.join(cards) + s[j:]
else:
    print('card region not found - cards not replaced')

print('g-%d cloned from g-%d: %d cards' % (GID, SRC, len(cards)))
if not DRY:
    io.open(target, 'w', encoding='utf8').write(s)
    print('written', target)
