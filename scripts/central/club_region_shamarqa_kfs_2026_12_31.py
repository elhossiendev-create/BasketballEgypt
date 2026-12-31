# -*- coding: utf-8 -*-
"""مركز شباب الشمارقة is a Kafr El-Sheikh club (owner via Main, 31 Dec 2026).

Its record sat under القاهرة because its only stored matches are Cairo «براعم» (U10/U11/U13) friendly
fixtures, which carry no table. The record moves to كفر الشيخ; those youth matches stay linked to it
and no standings row is created for it. Idempotent.
Usage: club_region_shamarqa_kfs_2026_12_31.py [ROOT] [--apply]
"""
import io, os, sqlite3, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
c = sqlite3.connect(DB)
r = c.execute("select id, region_id, name_ar, slug from clubs where id=102").fetchone()
print('before:', r)
kfs = c.execute("select id from regions where name_ar='كفر الشيخ'").fetchone()[0]
if r and r[1] != kfs:
    if APPLY:
        c.execute("update clubs set region_id=?, slug=? where id=102", (kfs, 'r10:مركز شباب الشمارقة'))
        c.commit()
    print('moved club 102 to region', kfs)
else:
    print('already in region', kfs)
# the club takes part in the region's girls U14 league (its row in the published table)
tt = c.execute("select 1 from tournament_teams where tournament_id=71 and team_id=184").fetchone()
if not tt:
    if APPLY:
        c.execute("insert or ignore into tournament_teams(tournament_id,team_id,status) values(71,184,'participating')")
        c.commit()
    print('linked team 184 to tournament 71 (بنات ١٤ كفر الشيخ)')
else:
    print('team 184 already in tournament 71')
print('standings rows for its teams:', c.execute("select count(*) from standings where team_id in (select id from teams where club_id=102)").fetchone()[0])
print('matches kept:', c.execute("select count(*) from matches where team_a_id in (select id from teams where club_id=102) or team_b_id in (select id from teams where club_id=102)").fetchone()[0])
print('applied' if APPLY else 'dry run')
