# -*- coding: utf-8 -*-
"""نهائيات إسكندرية تحت ١٨ بنات — ١ يناير ٢٠٢٧ (بوكس سكور FIBA رسمي).

Game 11 (17:00): سبورتنج ٦١ – ٦٨ الاتحاد السكندري — الأرباع (سبورتنج أولًا): 22-21، 11-19، 17-19، 11-9
Game 12 (21:27): سموحة ٦٥ – ٥٩ الأوليمبي — الأرباع (سموحة أولًا): 15-16، 3-6، 32-20، 15-17
بيعيد ضبط الساعة كمان (الكشف بيقول 17:00 و21:27). ممنوع إعلان بطل هنا (قرار المالك لسه مش واضح).
idempotent. Usage: alex_u18g_finals_2027_01_01.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
D = '2027-01-01'
FIX = [
    (5963, 61, 68, '17:00', 'Game 11 — الأرباع (سبورتنج أولًا): 22-21، 11-19، 17-19، 11-9'),
    (5964, 59, 65, '21:27', 'Game 12 — الأرباع (سموحة أولًا): 15-16، 3-6، 32-20، 15-17'),
]
SRC = 'بوكس سكور FIBA رسمي (Alexandria EBF) ١ يناير ٢٠٢٧ — عبر Main'

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
for mid, sa, sb, tm, note in FIX:
    r = c.execute('select id,status,score_a,score_b,match_time,group_id,stage_id from matches where id=?', (mid,)).fetchone()
    if not r:
        print('missing m-%d' % mid); continue
    print('m-%d %s → %d-%d، %s' % (mid, r['status'], sa, sb, tm))
    if APPLY:
        c.execute('update matches set score_a=?,score_b=?,status=?,match_time=?,notes=? where id=?',
                  (sa, sb, 'finished', tm, note + ' — ' + SRC, mid))
if APPLY:
    c.commit()
    gids = sorted({r['group_id'] for r in c.execute('select group_id from matches where id in (5963,5964)') if r['group_id']})
    sids = sorted({r['stage_id'] for r in c.execute('select stage_id from matches where id in (5963,5964)') if r['stage_id']})
    for g in gids:
        out = subprocess.run([sys.executable, '/tmp/central/recompute_group_standings.py', str(g)], capture_output=True, text=True)
        print((out.stdout or '').strip()[-400:])
        subprocess.run([sys.executable, '/tmp/central/group_table_refresh.py', ROOT, str(g)], capture_output=True)
    for s in sids:
        subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, str(s)], capture_output=True)
    subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, D], capture_output=True)
    subprocess.run([sys.executable, '/tmp/central/matches_strip_row.py', ROOT], capture_output=True)
    print('rebuilt', gids, sids)
c.close()
