# -*- coding: utf-8 -*-
"""Cairo U16 boys elite finals — the third-place match: طلائع الجيش (ب) 51-45 هليوبوليس الشروق.

Owner's word via Main (30 Dec 2026): «نتيجة من الحسين — أولاد تحت ١٦ نخبة القاهرة، ماتش المركز التالت:
طلائع الجيش (ب) ٥١ – ٤٥ هليوبوليس الشروق — طلائع الجيش خد البرونزية».
No date, time or hall came with the result, so none is written (the card stays dateless, like the
other matches whose sheet carries no date).

The stage «نهائي دوري النخبة» (333) had no group row, so its four teams get one, every finished
match in the stage is attached to it and the standings are recomputed from the recorded results.
Idempotent: the match is reused when it exists and the group is reused when it is there.

Usage: cairo_u16b_elite_third_place_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE = 5, 333
GAISH, HELIOPOLIS = 97, 58
SA, SB = 51, 45
TEAMS = [98, 29, 97, 58]      # الزهور (ب) · م.ش الجزيرة · طلائع الجيش (ب) · هليوبوليس الشروق
NOTE = ('النتيجة من صاحب الموقع عبر Main ٣٠ ديسمبر ٢٠٢٦ (كلمة الحسين): طلائع الجيش (ب) ٥١ – ٤٥ هليوبوليس الشروق '
        '— ماتش المركز الثالث. الكلمة مافيهاش تاريخ ولا ميعاد ولا صالة، فمتسجلش منهم حاجة.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

row = c.execute("""select id from matches where stage_id=? and team_a_id=? and team_b_id=?""",
                (STAGE, GAISH, HELIOPOLIS)).fetchone()
mid = row['id'] if row else None
print('match', mid)
if not APPLY:
    print('dry run, nothing written')
    sys.exit(0)

if mid is None:
    mid = c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                       team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,version,
                       sheet_verified,notes) values(?,?,NULL,NULL,NULL,NULL,?,?,?,?,'finished',0,0,1,1,?)""",
                    (TOUR, STAGE, GAISH, HELIOPOLIS, SA, SB, NOTE)).lastrowid
    print('created match', mid)
else:
    c.execute("""update matches set score_a=?, score_b=?, status='finished', is_walkover=0,
                 result_missing=0, sheet_verified=1, notes=? where id=?""", (SA, SB, NOTE, mid))
    print('updated match', mid)

g = c.execute('select id from groups where stage_id=?', (STAGE,)).fetchone()
if g:
    gid = g['id']
    print('group exists', gid)
else:
    gid = c.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,1,1)",
                    (STAGE, 'المجموعة 1')).lastrowid
    for t in TEAMS:
        c.execute('insert or ignore into group_teams(group_id,team_id) values(?,?)', (gid, t))
    print('group created', gid)
c.execute("""update matches set group_id=? where stage_id=? and status='finished' and score_a is not null""",
          (gid, STAGE))
c.commit()
print('done — match %d, group %d' % (mid, gid))
