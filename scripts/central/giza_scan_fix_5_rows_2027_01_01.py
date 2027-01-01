# -*- coding: utf-8 -*-
"""تصحيح ٥ سطور من مسح جيزة (الملف المصحح ١ يناير ٢٠٢٧): النتيجة كانت مقلوبة.

السكوربورد بيقرأ من الشمال لليمين وكل رقم جنب فريقه؛ الـ٥ سطور دي اتسجلت مقلوبة:
m-6006 صيد الدقي×الزمالك ٥٦–٧٧ → ٧٧–٥٦ · m-6008 ٦ أكتوبر×الزمالك ٤٠–٥٣ → ٥٣–٤٠ ·
m-6009 نيو جيزة×الزمالك ٣٩–٦٥ → ٦٥–٣٩ · m-6010 صيد الدقي×٦ أكتوبر ٢٣–٧٢ → ٧٢–٢٣ ·
m-6011 نيو جيزة×٦ أكتوبر ٣٩–٦٨ → ٦٨–٣٩.
m-5987 و m-5993 و m-5988 اتأكدوا صح زي ما هم. مفيش صفحات جديدة.
Usage: giza_scan_fix_5_rows_2027_01_01.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
FIX = {6006: (77, 56), 6008: (53, 40), 6009: (65, 39), 6010: (72, 23), 6011: (68, 39)}

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
for mid, (sa, sb) in FIX.items():
    r = c.execute('select id,match_date,score_a,score_b from matches where id=?', (mid,)).fetchone()
    print('m-%d %s: %s–%s → %d–%d' % (mid, r['match_date'], r['score_a'], r['score_b'], sa, sb))
    if APPLY:
        c.execute('update matches set score_a=?,score_b=? where id=?', (sa, sb, mid))
if APPLY:
    c.commit()
    subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, '326'])
    subprocess.run([sys.executable, '/home/sandbox/basketball/gm/scripts/central/giza_u20g_champion_2027_01_01.py', ROOT, '--apply'])
    for d in ('2026-12-24', '2026-12-26', '2026-12-29', '2026-12-30'):
        subprocess.run([sys.executable, '/tmp/central/mk_day_page.py', ROOT, d])
        subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, d])
c.close()
