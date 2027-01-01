# -*- coding: utf-8 -*-
"""شابات ٢٠ القاهرة (t15) — الماتشات المتبقية تتنقل للأحد ٣ يناير ٢٠٢٧ (قرار المالك ١ يناير ٢٠٢٧).

المالك (عبر Main، ١١:٢٢ م): «السيدات تحت ٢٠ يوم الأحد ٣ يناير، والأولاد تحت ٢٠ يوم السبت ٢ يناير».
بينقل أي ماتش شابات ٢٠ لسه scheduled بتاريخ غير ٣ يناير إلى ٣ يناير مع الحفاظ على نفس الساعة،
وبيعيد بناء صفحات الأيام المتأثرة + المرحلة + جدول المجموعة. ماتشات الشباب (t13) مش بتتلمس.
idempotent. Usage: cairo_u20g_to_sunday_2027_01_03.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
T, NEW = 15, '2027-01-03'
c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
rows = c.execute("""select m.id,m.match_date,m.match_time,ta.name_ar a,tb.name_ar b,m.stage_id,m.group_id
                    from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                    where m.tournament_id=? and m.status!='finished' and m.match_date<>? order by m.match_date""",
                 (T, NEW)).fetchall()
old_dates = sorted({r['match_date'] for r in rows if r['match_date']})
for r in rows:
    print('m-%d %s %s %s × %s → %s' % (r['id'], r['match_date'], r['match_time'] or '', r['a'], r['b'], NEW))
if APPLY and rows:
    for r in rows:
        c.execute('update matches set match_date=? where id=?', (NEW, r['id']))
    c.commit()
    print('moved', len(rows))
if APPLY:
    gids = sorted({r['group_id'] for r in rows if r['group_id']})
    sids = sorted({r['stage_id'] for r in rows if r['stage_id']})
    for g in gids:
        subprocess.run([sys.executable, '/tmp/central/recompute_group_standings.py', str(g)], capture_output=True)
        subprocess.run([sys.executable, '/tmp/central/group_table_refresh.py', ROOT, str(g)], capture_output=True)
    for s in sids:
        subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, str(s)], capture_output=True)
    for d in sorted(set(old_dates) | {NEW}):
        subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, d], capture_output=True)
        print('  day', d, 'rebuilt')
c.close()
