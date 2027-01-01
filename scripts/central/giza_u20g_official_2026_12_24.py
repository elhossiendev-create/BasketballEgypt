# -*- coding: utf-8 -*-
"""جيزة شابات ٢٠ — نتيجة الكشف الرسمي ٢٤ ديسمبر ٢٠٢٦ (بوستر منطقة الجيزة، صالة جامعة مصر).

الكشف الرسمي بيكسب على قراءة البث: صيد الدقى ٦٨–٥٢ ٦ أكتوبر · الزمالك ٣٧–٧٨ نيو جيزة.
السكربت يثبّت النتيجتين على السجلين m-5833 و m-5834 (idempotent) ويعيد بناء صفحة المرحلة وصفحة اليوم.
بدون أي صفحات ماتشات جديدة.
Usage: giza_u20g_official_2026_12_24.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
FIX = [(5833, 68, 52), (5834, 37, 78)]   # (match, score_a, score_b) — الكشف الرسمي

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
for mid, sa, sb in FIX:
    r = c.execute('select id,match_date,venue_id,score_a,score_b,status from matches where id=?', (mid,)).fetchone()
    if not r:
        print('missing m-%d' % mid); continue
    print('m-%d %s %s → %d–%d' % (mid, r['match_date'], ('%s–%s' % (r['score_a'], r['score_b'])) if r['score_a'] is not None else 'بدون نتيجة', sa, sb))
    if APPLY:
        c.execute("update matches set score_a=?, score_b=?, status='finished' where id=?", (sa, sb, mid))
if APPLY:
    c.commit()
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, '326'])
    subprocess.run([sys.executable, '/tmp/central/mk_day_page.py', ROOT, '2026-12-24'])
    subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, '2026-12-24'])
c.close()
