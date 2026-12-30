# -*- coding: utf-8 -*-
"""Champion badge for the Alexandria U14 boys finals (tournament 2, stage 324).

Owner's word via Main (30 Dec 2026) after the official FIBA sheets of 29 Dec: الاتحاد is the
champion, then سموحة, الأوليمبي and سبورتنج (ASC). The line is written as a marked block on the
stage page after every rebuild, so it never duplicates. The ranking is the table the recorded
results produce.

Usage: alex_u14b_champion_badge_2026_12_30.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
START = '<!--champ-badge-start-->'
END = '<!--champ-badge-end-->'
BADGE = (START +
         '<div class="champ" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
         'padding:12px 16px;margin:12px 0;font-weight:800;color:#1B2A41">'
         '🏆 بطل نهائيات الإسكندرية ناشئين تحت ١٤ سنة 2026/2027: الاتحاد السكندري'
         '<div style="font-weight:600;margin-top:6px">الترتيب النهائي: ١ الاتحاد السكندري · ٢ سموحة · ٣ الأوليمبي · ٤ سبورتنج (ASC)</div>'
         '</div>' + END)

path = os.path.join(ROOT, 'p/st-324.html')
s = io.open(path, encoding='utf8').read()
s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
m = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', s, re.S)
if not m:
    print('no anchor in st-324')
    sys.exit(1)
s = s[:m.end()] + BADGE + s[m.end():]
io.open(path, 'w', encoding='utf8').write(s)
print('badge written on p/st-324.html')
