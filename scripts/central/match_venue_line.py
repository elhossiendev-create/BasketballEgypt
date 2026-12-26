# -*- coding: utf-8 -*-
"""سطر الملعب على صفحة الماتش: «الوقت | 📍 اسم الملعب + خريطة» لماتش مربوط بصالة في القاعدة.

الصفحة بتتبني وقت الإنشاء، فماتش اتضاف قبل ما يتربط بصالة بيفضل من غير ملعب. السكربت بيدوّر
على صفحات الماتشات اللي ليها venue_id ومكتوب فيها الوقت من غير ملعب، ويضيف السطر بنفس شكل
باقي الصفحات (Google Maps search link). idempotent: لو الملعب مكتوب مايعملش حاجة.

Usage: match_venue_line.py ROOT [--apply]
"""
import html
import io
import os
import re
import sqlite3
import sys
import urllib.parse

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'

con = sqlite3.connect(DB)
rows = con.execute("""select m.id, v.name_ar from matches m join venues v on v.id=m.venue_id
    where m.venue_id is not null""").fetchall()
fixed = 0
for mid, vname in rows:
    p = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
    if not os.path.exists(p):
        continue
    s = io.open(p, encoding='utf8').read()
    if vname in s:
        continue
    m = re.search(r'<small>([^<]*?\d[^<]*?)</small>', s)
    if not m or '|' in m.group(1):   # already carries a venue line
        continue
    maps = 'https://www.google.com/maps/search/?api=1&query=' + urllib.parse.quote(vname)
    line = '%s | 📍 %s <a class="mp" href="%s" target="_blank" rel="noopener">الموقع على الخريطة</a>' % (
        html.escape(m.group(1)), html.escape(vname), html.escape(maps, quote=True))
    s2 = s[:m.start()] + '<small>' + line + '</small>' + s[m.end():]
    print('match %d: %s' % (mid, vname))
    fixed += 1
    if APPLY:
        io.open(p, 'w', encoding='utf8').write(s2)
print('pages %s: %d' % ('updated' if APPLY else 'to update', fixed))
