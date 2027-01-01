# -*- coding: utf-8 -*-
"""القاهرة ناشئات تحت ١٦ — نتيجة بوستر الاتحاد (١ يناير ٢٠٢٧): مدينة نصر ٧٣–٦٣ وادي دجلة المعادي.

البوستر: «نهائيات منطقة كرة السلة القاهرة ٢٠٢٦–٢٠٢٧ — انتهاء المباراة — مرحلة تحت ١٦ سنة آنسات».
الماتش موجود عندنا: m-5858 (١ يناير ٢٠٢٧، ١٦:٠٠، صالة مصر للبترول). بنسجل النتيجة بس + نعيد بناء صفحته
وصفحة المرحلة وصفحة اليوم. مفيش صفحات جديدة.
Usage: cairo_u16g_final_2027_01_01.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
MID, SA, SB = 5858, 73, 63

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
r = c.execute('select id,match_date,score_a,score_b from matches where id=?', (MID,)).fetchone()
print('m-%d %s: %s → %d–%d' % (MID, r['match_date'], ('%s–%s' % (r['score_a'], r['score_b'])) if r['score_a'] is not None else 'بدون نتيجة', SA, SB))
if APPLY:
    c.execute("update matches set score_a=?,score_b=?,status='finished' where id=?", (SA, SB, MID))
    c.commit()
    subprocess.run([sys.executable, '/tmp/central/refresh_finished_match_pages.py', ROOT, '--apply'])
    subprocess.run([sys.executable, '/tmp/central/match_result_inject.py', ROOT, '--apply'])
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, '328'])
    subprocess.run([sys.executable, '/tmp/central/mk_day_page.py', ROOT, '2027-01-01'])
    subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, '2027-01-01'])
c.close()
