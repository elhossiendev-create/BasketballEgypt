# -*- coding: utf-8 -*-
"""Set one venue on every match of a stage, and make the built pages agree with the DB.

The match pages are written at creation time, so changing a match's venue in the DB alone leaves the
old hall name, map link and venue-page link on p/m-<id>.html, the stage hub and the day pages.
This sets venue_id for the stage's matches, rewrites those three things on each match page, and
rebuilds the stage hub and the day pages of the affected dates. Idempotent: when the DB and the pages
already agree it does nothing.

Usage: stage_venue_sync.py STAGE_ID VENUE_ID [--apply] [ROOT]
"""
import datetime, io, os, re, sqlite3, subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
STAGE, VENUE = int(args[0]), int(args[1])
ROOT = (args[2] if len(args) > 2 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
c = sqlite3.connect('/tmp/central/multi_v3.db')
name, mapu = c.execute("select name_ar, map_url from venues where id=?", (VENUE,)).fetchone()
rows = c.execute("select id, venue_id, match_date from matches where stage_id=? order by id", (STAGE,)).fetchall()
if not rows:
    sys.exit('no matches in stage %d' % STAGE)
changed_db = [r[0] for r in rows if r[1] != VENUE]
print('stage %d: %d matches, %d need the venue change' % (STAGE, len(rows), len(changed_db)))
if APPLY and changed_db:
    c.execute("update matches set venue_id=? where stage_id=?", (VENUE, STAGE))
    c.commit()

# venue page id: venues are numbered by the place id the venue is aliased to
vpage = c.execute("select min(place_id) from venue_alias where venue_id=? and place_id is not null", (VENUE,)).fetchone()[0]
old = {r[1] for r in rows if r[1] not in (None, VENUE)}
olds = c.execute("select name_ar, map_url from venues where id in (%s)" % ','.join('?' * len(old)), tuple(old)).fetchall() if old else []

page_hits = 0
for mid, _vid, _d in rows:
    p = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
    if not os.path.exists(p):
        continue
    s = io.open(p, encoding='utf8').read(); o = s
    for oname, omap in olds:
        s = s.replace(oname, name).replace(omap, mapu)
    if vpage:
        s = re.sub(r'(<b>مكان المباراة:</b> <a href="v-)\d+(\.html")', r'\g<1>%d\g<2>' % vpage, s)
    if s != o:
        page_hits += 1
        if APPLY:
            io.open(p, 'w', encoding='utf8').write(s)
            print('match page m-%d updated' % mid)

dates = sorted({r[2] for r in rows if r[2]})
if APPLY and (changed_db or page_hits):
    subprocess.run(['python3', os.path.join(HERE, 'stage_hub.py'), ROOT, str(STAGE)], check=False)
    if dates:
        subprocess.run(['python3', os.path.join(HERE, 'day_pages.py'), ROOT] + dates, check=False)
    subprocess.run(['python3', os.path.join(HERE, 'matches_strip_row.py'), ROOT], check=False)
print('%d match pages updated, dates %s' % (page_hits, ','.join(dates)))
print('applied' if APPLY else 'dry run')
