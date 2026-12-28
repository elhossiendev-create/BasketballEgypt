# -*- coding: utf-8 -*-
"""Champion badge for the Gharbia U14 girls league (tournament 125, stage 251).

The owner gave the word on 28 Dec 2026 after the official final-round poster: ماتريكس is the
champion, unbeaten (3 wins of 3). This writes the badge as a marked block on the stage page,
replacing it on every run so the numbers stay the table's numbers.

Usage: gharbia_u14g_champion_badge.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
START = '<!--champ-badge-start-->'
END = '<!--champ-badge-end-->'
BADGE = (START +
         '<div class="champ" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
         'padding:12px 16px;margin:12px 0;font-weight:800;color:#1B2A41">'
         '🏆 بطل دوري منطقة الغربية ناشئات تحت ١٤ سنة 2026/2027: ماتريكس — بدون هزيمة (٣ فوز من ٣)</div>'
         + END)

path = os.path.join(ROOT, 'p/st-251.html')
s = io.open(path, encoding='utf8').read()
s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
m = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', s, re.S)
if not m:
    print('no anchor')
else:
    s = s[:m.end()] + BADGE + s[m.end():]
    io.open(path, 'w', encoding='utf8').write(s)
    print('badge written')
