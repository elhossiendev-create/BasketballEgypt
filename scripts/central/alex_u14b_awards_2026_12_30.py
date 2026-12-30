# -*- coding: utf-8 -*-
"""«الجوائز الفردية» block on the Alexandria U14 boys finals stage page (p/st-324.html).

Owner via Main (30 Dec 2026): the zone's official individual awards for the 2026/2027 U14 boys
finals. Kept separate from the site's own EF rating on the box pages, which is not an award.
Written as a marked block so a rebuild replaces it instead of stacking copies.

Usage: alex_u14b_awards_2026_12_30.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
START = '<!--awards-start-->'
END = '<!--awards-end-->'

ROWS = [
    ('أفضل لاعب (MVP)', 'نادر إسلام', 'سموحة'),
    ('أفضل مدرب', 'أحمد جابر', 'الاتحاد'),
    ('أفضل صانع ألعاب', 'مالك الروبي', 'الاتحاد'),
    ('أفضل شوتنج جارد', 'كريم عصفوري', 'سموحة'),
    ('أفضل سمول فوروارد', 'مالك معاطى', 'سموحة'),
    ('أفضل باور فوروارد', 'عمر إبراهيم', 'الاتحاد'),
    ('أفضل سنتر', 'يوسف محمد', 'الاتحاد'),
]

rows_html = ''.join(
    '<tr><td style="padding:6px;border-bottom:1px solid #ddd">%s</td>'
    '<td style="padding:6px;border-bottom:1px solid #ddd;font-weight:700">%s</td>'
    '<td style="padding:6px;border-bottom:1px solid #ddd">%s</td></tr>' % r for r in ROWS)

BLOCK = (START +
         '<h2>الجوائز الفردية</h2>'
         '<div class="nw"><table><tr><th>الجائزة</th><th>اللاعب</th><th>الفريق</th></tr>'
         + rows_html +
         '</table>'
         '<p style="font-size:13px;color:#666;margin-top:8px">المصدر: منطقة الإسكندرية لكرة السلة — '
         'الجوائز الفردية الرسمية لنهائيات تحت ١٤ سنة ناشئين ٢٠٢٦/٢٠٢٧.</p>'
         '<p style="font-size:13px;color:#666">ملاحظة: «أفضل لاعب في المباراة» اللي في صفحات الإحصائيات '
         'هو تقييم الموقع بكفاءة اللاعب (EF) مش الجائزة الرسمية.</p></div>'
         + END)

path = os.path.join(ROOT, 'p/st-324.html')
s = io.open(path, encoding='utf8').read()
if START in s:
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: BLOCK, s, flags=re.S)
else:
    m = re.search(r'<h2>المباريات</h2>', s)
    if m:
        s = s[:m.start()] + BLOCK + s[m.start():]
    else:
        m2 = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', s, re.S)
        s = s[:m2.end()] + BLOCK + s[m2.end():] if m2 else s + BLOCK
io.open(path, 'w', encoding='utf8').write(s)
print('awards block written on p/st-324.html')
