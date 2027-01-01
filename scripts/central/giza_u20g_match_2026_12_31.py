# -*- coding: utf-8 -*-
"""شابات ٢٠ جيزة — ماتش ٣١ ديسمبر ٢٠٢٦: ٦ أكتوبر ٨٢–٦١ الزمالك (قرار المالك عبر Main، ١ يناير ٢٠٢٧).

سجل نتيجة بس، بدون صفحة ماتش. الصالة: «صالة جامعة مصر» (176) — نفس صالة باقي الجولة النهائية.
idempotent. Usage: giza_u20g_match_2026_12_31.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
T, ST, D, VEN, A, B, SA, SB = 50, 326, '2026-12-31', 176, 207, 209, 82, 61   # 6 أكتوبر × الزمالك

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
ex = c.execute('''select id from matches where tournament_id=? and match_date=? and
                  ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))''', (T, D, A, B, B, A)).fetchone()
if ex:
    print('exists m-%d' % ex['id'])
else:
    print('add %s ٦ أكتوبر %d–%d الزمالك' % (D, SA, SB))
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,score_a,score_b,status)
                     values(?,?,?,?,?,?,?,?,?, 'finished')''', (T, ST, D, None, VEN, A, B, SA, SB))
        c.commit()
        print('id', c.execute('select last_insert_rowid()').fetchone()[0])
if APPLY:
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, '326'])
    subprocess.run([sys.executable, '/home/sandbox/basketball/gm/scripts/central/giza_u20g_champion_2027_01_01.py', ROOT, '--apply'])
    subprocess.run([sys.executable, '/tmp/central/mk_day_page.py', ROOT, D])
    subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, D])
c.close()
