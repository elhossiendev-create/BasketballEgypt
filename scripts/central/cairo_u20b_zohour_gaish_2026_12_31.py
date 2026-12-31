# -*- coding: utf-8 -*-
"""القاهرة ٢٠ سنة شباب — الزهور ٦٥ – ٥٥ طلائع الجيش (بوستر الاتحاد، وصل من المالك ٣١ ديسمبر ٢٠٢٦).

البوستر بيقول «مرحلة تمت» بس مافيهوش تاريخ، فالماتش بيتسجل من غير تاريخ (مفيش تخمين) في مرحلة
«الدور النهائي» (٢٥٩) ومجموعة المراكز ٥–٨ (٢٩٠) اللي الفريقين فيها.
Idempotent. Usage: cairo_u20b_zohour_gaish_2026_12_31.py [--apply]
"""
import sqlite3, sys
APPLY = '--apply' in sys.argv
c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
A, B, STAGE, GROUP = 26, 2, 259, 290      # الزهور · طلائع الجيش
r = c.execute("select id from matches where stage_id=? and team_a_id=? and team_b_id=? and match_date is null", (STAGE, A, B)).fetchone()
if r:
    print('exists m-%d' % r['id'])
    if APPLY:
        c.execute("update matches set score_a=65, score_b=55, status='finished' where id=?", (r['id'],))
else:
    print('creating new match')
    if APPLY:
        mid = c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,
                           score_a,score_b,status,notes) values(13,?,?,null,null,null,?,?,65,55,'finished',?)""",
                        (STAGE, GROUP, A, B, 'الزهور ٦٥ – ٥٥ طلائع الجيش (بوستر الاتحاد، المالك ٣١ ديسمبر ٢٠٢٦)')).lastrowid
        print('new m-%d' % mid)
if APPLY:
    c.commit()
print('applied' if APPLY else 'dry run')
