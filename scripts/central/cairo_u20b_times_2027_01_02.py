# -*- coding: utf-8 -*-
"""نهائي منطقة القاهرة شباب تحت ٢٠ (٢ يناير ٢٠٢٧) — تصحيح مواعيد الماتشين بقرار المالك.

الحسين عبر Main (٢ يناير ٢٠٢٧): المصرية للاتصالات × مصر للتأمين **٥:٠٠ م** (كانت ٦)،
والأهلي × الجزيرة **٧:٠٠ م** (كانت ٨). صالة ٣ — مجمع الصالات المغطاة باستاد القاهرة (venue 200)،
مرحلة 342 «الدورة المجمعة الثانية»، مجموعة 318.

idempotent: لو الوقت مطابق مبيعملش حاجة. Usage: cairo_u20b_times_2027_01_02.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
FIX = [(6014, '17:00', 'المصرية للاتصالات', 'مصر للتأمين'),
       (6015, '19:00', 'الاهلي', 'الجزيرة')]
D, ST, G = '2027-01-02', 342, 318

c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
changed = 0
for mid, tm, a, b in FIX:
    r = c.execute('select id,match_date,match_time,status from matches where id=?', (mid,)).fetchone()
    if not r:
        print('m-%d مش موجود' % mid); continue
    if r['match_time'] == tm:
        print('m-%d خلاص %s' % (mid, tm)); continue
    print('m-%d: %s → %s' % (mid, r['match_time'], tm))
    if APPLY:
        c.execute('update matches set match_time=? where id=?', (tm, mid))
        changed += 1
if APPLY:
    c.commit()
    print('اتعدل', changed)
    for cmd in ([sys.executable, '/tmp/central/day_pages.py', ROOT, D],
                [sys.executable, '/tmp/central/stage_hub.py', ROOT, str(ST)],
                [sys.executable, '/tmp/central/group_cards_rescore.py', ROOT, str(G)],
                [sys.executable, '/tmp/central/matches_strip_row.py', ROOT],
                [sys.executable, '/tmp/central/team_card_time_sync.py', ROOT, '--apply']):
        res = subprocess.run(cmd, capture_output=True, text=True)
        print(' ', cmd[1].split('/')[-1], (res.stdout or res.stderr or '').strip()[-120:])
c.close()
