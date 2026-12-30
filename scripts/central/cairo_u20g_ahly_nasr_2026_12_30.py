# -*- coding: utf-8 -*-
"""Owner's confirmed result via Main (30 Dec 2026): Cairo U20 girls —
الاهلي 88 – 69 مدينة نصر, Wed 30 Dec 2026, صالة 153, round 2 of the second round robin.

Match 5946 already existed as a scheduled fixture (tournament 15, group 319); this records the
confirmed score. Idempotent. Usage: cairo_u20g_ahly_nasr_2026_12_30.py [--apply]
"""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
MID, SA, SB = 5946, 88, 69
NOTE = 'المصدر: صاحب الموقع عبر Main، ٣٠ ديسمبر ٢٠٢٦ — نتيجة مؤكدة (الأهلي ٨٨ – ٦٩ مدينة نصر).'
c = sqlite3.connect(DB)
r = c.execute('select id,team_a_id,team_b_id,match_date from matches where id=?', (MID,)).fetchone()
print('match', r)
if APPLY and r:
    c.execute("""update matches set score_a=?,score_b=?,status='finished',is_walkover=0,result_missing=0,
                 notes=case when coalesce(notes,'')='' then ? else notes end where id=?""", (SA, SB, NOTE, MID))
    c.commit()
    print('written')
print('applied' if APPLY else 'dry run')
