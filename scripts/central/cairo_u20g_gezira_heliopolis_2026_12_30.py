# -*- coding: utf-8 -*-
"""Owner's poster via Main (31 Dec 2026): Cairo U20 girls — الجزيرة 75 – 36 هليوبوليس,
Wed 30 Dec 2026 (round 2 of the second round robin, stage 343, group 319).
Idempotent. Usage: cairo_u20g_gezira_heliopolis_2026_12_30.py [--apply]
"""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
MID, SA, SB = 5945, 75, 36
NOTE = 'المصدر: بوستر رسمي أرسله صاحب الموقع عبر Main، ٣١ ديسمبر ٢٠٢٦ — الجزيرة ٧٥–٣٦ هليوبوليس (٣٠ ديسمبر ٢٠٢٦).'
c = sqlite3.connect(DB)
r = c.execute('select id,team_a_id,team_b_id,match_date,score_a,score_b,status from matches where id=?', (MID,)).fetchone()
print('match', r)
if APPLY and r:
    c.execute("""update matches set score_a=?,score_b=?,status='finished',is_walkover=0,result_missing=0,
                 notes=case when coalesce(notes,'')='' then ? else notes end where id=?""", (SA, SB, NOTE, MID))
    c.commit(); print('written')
print('applied' if APPLY else 'dry run')
