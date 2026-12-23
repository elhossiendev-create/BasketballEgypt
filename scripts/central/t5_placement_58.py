# -*- coding: utf-8 -*-
"""Cairo U16 boys (tournament 5): the 5th-8th placement bracket of the region finals.

The federation's poster for Wednesday 23 December 2026 at the Egypt Petroleum Club hall lists the two
placement games: الاتصالات × طلائع الجيش at 16:00 and وادي دجلة × هليوبوليس at 18:00, both «الترتيب
من الخامس إلى الثامن». The stage did not exist, so this creates it and the two fixtures, then leaves
the pages to the site's own generators. Idempotent.

Usage: t5_placement_58.py [ROOT] [--dry]
"""
import os, sqlite3, subprocess, sys

DB = '/tmp/central/multi_v3.db'
ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0].rstrip('/')
DRY = '--dry' in sys.argv

STAGE_NAME = 'تحديد المراكز من الخامس إلى الثامن'
TOUR = 5
DATE = '2026-12-23'
VENUE = 'مصر للبترول'
GAMES = [('16:00', 105, 104), ('18:00', 21, 103)]  # (time, home/left, away/right)

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
st = con.execute('select id from stages where tournament_id=? and name_ar=?', (TOUR, STAGE_NAME)).fetchone()
if st:
    sid = st['id']
    print('stage exists:', sid)
else:
    ordn = con.execute('select coalesce(max(ordinal),0)+1 from stages where tournament_id=?', (TOUR,)).fetchone()[0]
    if DRY:
        print('would create stage', STAGE_NAME, 'ordinal', ordn)
        sid = None
    else:
        cur = con.execute('insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type,display_ar) '
                          'values(?,?,?,0,?,?)', (TOUR, STAGE_NAME, ordn, 'knockout', STAGE_NAME))
        sid = cur.lastrowid
        con.commit()
        print('stage created:', sid)

vid = con.execute('select id from venues where name_ar=?', (VENUE,)).fetchone()
if not vid:
    sys.exit('venue not found: ' + VENUE)
vid = vid['id']

new = []
for tm, a, b in GAMES:
    if sid is None:
        continue
    dup = con.execute('select id from matches where stage_id=? and team_a_id=? and team_b_id=? and match_date=?',
                      (sid, a, b, DATE)).fetchone()
    if dup:
        print('exists m-%d %s %d×%d' % (dup['id'], tm, a, b))
        continue
    if DRY:
        print('would add %s %d×%d' % (tm, a, b))
        continue
    cur = con.execute("insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,"
                      "team_a_id,team_b_id,status,is_walkover) values(?,?,NULL,?,?,?,?,?,'scheduled',0)",
                      (TOUR, sid, DATE, tm, vid, a, b))
    con.commit()
    new.append(cur.lastrowid)
    print('added m-%d %s %d×%d' % (cur.lastrowid, tm, a, b))

if not DRY and sid:
    for mid in new:
        subprocess.run([sys.executable, os.path.join(ROOT, 'scripts/central/mk_match_pages_only.py'), ROOT, str(mid)])
    subprocess.run([sys.executable, os.path.join(ROOT, 'scripts/central/stage_cards_add.py'), ROOT, str(sid)])
