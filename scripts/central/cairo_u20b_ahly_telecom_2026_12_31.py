# -*- coding: utf-8 -*-
"""القاهرة شباب تحت ٢٠ — الأهلي ٦٢ × ٤١ المصرية للاتصالات (٣١ ديسمبر ٢٠٢٦).

المالك (عبر Main، ١ يناير ٢٠٢٧ ١٠:٤٢ م): «ما الأهلي فاز امبارح على المصرية للاتصالات 62/41» —
الدورة المجمعة الثانية (مرحلة 342)، مجموعة المراكز ١–٤ (318). الماتش ده مكانش مسجل عندنا خالص.
الصالة مش معلنة في الرسالة فبتتسجل فاضية (مفيش تخمين). idempotent.
Usage: cairo_u20b_ahly_telecom_2026_12_31.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
T, ST, G, D = 13, 342, 318, '2026-12-31'
A, SA, B, SB = 1, 62, 22, 41          # الأهلي 62 — المصرية للاتصالات 41
NOTE = 'نتيجة من المالك (عبر Main) ١ يناير ٢٠٢٧: «الأهلي فاز امبارح على المصرية للاتصالات 62/41» — صالة الماتش مش معلنة'

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
ex = c.execute('''select id from matches where tournament_id=? and match_date=? and
                  ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))''', (T, D, A, B, B, A)).fetchone()
if ex:
    print('exists m-%d' % ex['id'])
    if APPLY and c.execute('select status from matches where id=?', (ex['id'],)).fetchone()['status'] != 'finished':
        c.execute('update matches set score_a=?,score_b=?,status=?,notes=? where id=?', (SA, SB, 'finished', NOTE, ex['id']))
        c.commit(); print('filled m-%d' % ex['id'])
else:
    print('add %s الأهلي %d–%d المصرية للاتصالات' % (D, SA, SB))
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,
                     score_a,score_b,status,notes) values(?,?,?,?,?,?,?,?,'finished',?)''',
                  (T, ST, G, D, A, B, SA, SB, NOTE))
        c.commit()
if APPLY:
    for cmd in ([sys.executable, '/tmp/central/recompute_group_standings.py', str(G)],
                [sys.executable, '/tmp/central/group_table_refresh.py', ROOT, str(G)],
                [sys.executable, '/tmp/central/stage_hub.py', ROOT, str(ST)],
                [sys.executable, '/tmp/central/day_pages.py', ROOT, D],
                [sys.executable, '/tmp/central/matches_strip_row.py', ROOT]):
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(' ', ' '.join(cmd[1:]).split('/')[-1], (r.stdout or '').strip()[-140:])
c.close()
