# -*- coding: utf-8 -*-
"""انسحاب م.ش. دمياط في ماتشَي تحت ١٤ بنين (الدقهلية ودمياط) — بكلمة المالك.

المالك عبر Main (٢٦ ديسمبر ٢٠٢٦): «ماشي» على إثبات ماتشين تحت ١٤ أولاد ضد م.ش. دمياط
(٢ أكتوبر و٢٠ نوفمبر) انسحاب 20–0 للخصم، زي قاعدة الانسحاب.

القاعدة: الفريق المنسحب صفر، والخصم ٢٠، وis_walkover=1. السكربت idempotent.

Usage: dk_u14b_walkovers_2026_12_26.py [--db PATH] [--apply]
"""
import sqlite3
import sys

DB = sys.argv[sys.argv.index('--db') + 1] if '--db' in sys.argv else '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
NOTE = ('انسحاب م.ش. دمياط — ٢٠–٠ للخصم بقاعدة الانسحاب، بكلمة المالك عبر Main ٢٦ ديسمبر ٢٠٢٦. '
        'الأسكور اللي كان على الصف قبل كده (٠-٢٠ / ٤٤-١٣) كان أسكور بنات من شيت البنات ومتشالش من غير كلمته.')
GAMES = [(3700, 0, 20), (3701, 20, 0)]   # (match_id, score_a, score_b) — الخصم هو جزيرة الورد

con = sqlite3.connect(DB)
c = con.cursor()
for mid, sa, sb in GAMES:
    row = c.execute('SELECT team_a_id, team_b_id, COALESCE(score_a,-1), COALESCE(score_b,-1), status FROM matches WHERE id=?', (mid,)).fetchone()
    if not row:
        print('missing match', mid)
        continue
    print('match %d: now %s-%s -> %d-%d' % (mid, row[2], row[3], sa, sb))
    if APPLY:
        c.execute("UPDATE matches SET score_a=?, score_b=?, status='finished', is_walkover=1, notes=? WHERE id=?",
                  (sa, sb, NOTE, mid))
if APPLY:
    con.commit()
print('done' + ('' if APPLY else ' (dry)'))
