# -*- coding: utf-8 -*-
"""سوبر ليج (دوري أليانز، t132) — مواعيد ٢ يناير ٢٠٢٧ من منصة الاتحاد الرسمية (١ يناير ٣:٢١ م).

المنصة عرضت المواعيد فعلاً (مش 12:00 AM): دمنهور×المصرية الاتصالات ٤:٠٠ م · أصحاب الجياد×الجزيرة ٦:٠٠ م ·
هليوبوليس×الأوليمبي ٨:٠٠ م · الزمالك×الأهلي ٨:٠٠ م. الصالات زي ما هي في الداتابيز.
idempotent. Usage: alianz_times_2027_01_02.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
FIX = [(5207, '16:00'), (5209, '18:00'), (5208, '20:00'), (5185, '20:00')]

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
n = 0
for mid, tm in FIX:
    r = c.execute('select id,match_date,match_time from matches where id=?', (mid,)).fetchone()
    if not r:
        print('missing', mid); continue
    print('m-%d %s: %r → %s' % (mid, r['match_date'], r['match_time'], tm))
    if APPLY and r['match_time'] != tm:
        c.execute('update matches set match_time=? where id=?', (tm, mid)); n += 1
if APPLY:
    c.commit()
    print('updated', n)
    for mid, _ in FIX:
        subprocess.run([sys.executable, '/tmp/central/match_page_extras.py', ROOT, str(mid)])
    subprocess.run([sys.executable, '/tmp/central/mk_day_page.py', ROOT, '2027-01-02'])
    subprocess.run([sys.executable, '/tmp/central/day_pages.py', ROOT, '2027-01-02'])
c.close()
