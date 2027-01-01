# -*- coding: utf-8 -*-
"""إسكندرية — نهائيات ١٦ سنة ناشئات ١ يناير ٢٠٢٧ (بوكس سكور رسمي).

١) الاتحاد ٦٢ – ٦٩ الأوليمبي (صالة الاتحاد، ١٣:٠١، Game 9) — الأرباع 13-17، 13-12، 23-22، 13-18
٢) سبورتنج ٥٦ – ٨٥ سموحة (١٣:٣٠، Game 7) — الأرباع 14-19، 21-19، 11-36، 10-11
بتتسجل في مرحلة «١٦ سنة ناشئات» (stage 281، بطولة 8) كسجلات نتايج — بدون أي صفحات جديدة.
الصالة في الملاحظة (فيه سجلين لصالة الاتحاد في الداتابيز، فمش بنخمّن venue_id).
idempotent. Usage: alex_u16g_finals_2027_01_01.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
T, ST, D = 8, 281, '2027-01-01'
ROWS = [
    (44, 40, 62, 69, '13:01', 'صالة الاتحاد', 'Game 9 — الأرباع: 13-17، 13-12، 23-22، 13-18 (الاتحاد–الأوليمبي)'),
    (33, 39, 56, 85, '13:30', None, 'Game 7 — الأرباع: 14-19، 21-19، 11-36، 10-11 (سبورتنج–سموحة)'),
]
SRC = 'بوكس سكور رسمي (Alexandria EBF) ١ يناير ٢٠٢٧'

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
n = 0
for a, b, sa, sb, tm, ven, note in ROWS:
    ex = c.execute('''select id from matches where tournament_id=? and match_date=? and
                      ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))''', (T, D, a, b, b, a)).fetchone()
    if ex:
        print('exists m-%d' % ex['id']); continue
    print('add %s %d–%d %s' % (D, sa, sb, tm))
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,score_a,score_b,status,notes)
                     values(?,?,?,?,?,?,?,?, 'finished', ?)''',
                  (T, ST, D, tm, a, b, sa, sb, ('%s — %s' % (note, SRC)) + (' — الصالة: %s' % ven if ven else '')))
        n += 1
if APPLY:
    c.commit()
    print('added', n)
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, str(ST)])
    subprocess.run([sys.executable, '/tmp/central/mk_day_page.py', ROOT, D])
    subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, D])
c.close()
