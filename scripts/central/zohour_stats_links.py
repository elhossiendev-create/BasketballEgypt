#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لينك صفحة إحصائيات الزهور (نهائيات تحت ١٤ بنات) من صفحة البطولة وصفحة الفريق، عربي وإنجليزي.

Owner via Main (23 Dec 2026): «ولينك من صفحة البطولة وصفحة الماتشات». The Cairo U14 finals have no
per-tournament matches page (p/matches.html is the site-wide fixtures list), so the link lives on the
competition page, the team page and the stats index (p/stats.html via stats_section.py).

Usage: zohour_stats_links.py ROOT [--apply]
"""
import os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith('/') else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
MARK_A = '<!--ZOHOUR-STATS-->'
MARK_B = '<!--/ZOHOUR-STATS-->'
STYLE = ("background:#FFF4E8;border:2px solid #E8590C;border-radius:12px;padding:10px 14px;"
         "margin:12px 0;font-weight:700")
TARGETS = [
    ('p/c-u14-girls.html', '<p style="%s"><a href="zohour-u14g-finals-stats.html">إحصائيات لاعبات الزهور في النهائيات — كل الأعمدة الرسمية (تسجيل، ثلاثيات، رمية حرة، ريباوند، أسيست، ستيل، بلوك، أخطاء، نقاط، EF والترتيب)</a></p>'),
    ('en/p/en-c-u14-girls.html', '<p style="%s"><a href="en-zohour-u14g-finals-stats.html">Zohour U14 girls finals stats — every official column (FG, 3P, FT, rebounds, assists, steals, blocks, fouls, points, EF and ranking)</a></p>'),
    ('p/t-tm-00026.html', '<p style="%s"><a href="zohour-u14g-finals-stats.html">إحصائيات لاعبات الزهور في نهائيات منطقة القاهرة تحت ١٤ (٢٦/٢٧)</a></p>'),
]
n = 0
for path, tpl in TARGETS:
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        print('missing', path)
        continue
    s = open(p, encoding='utf8').read()
    blk = MARK_A + (tpl % STYLE) + MARK_B
    if MARK_A in s:
        import re
        s2 = re.sub(re.escape(MARK_A) + r'.*?' + re.escape(MARK_B), blk, s, flags=0 if False else 16)
    else:
        i = s.find('post-body entry-content')
        j = s.find('>', i) + 1 if i > 0 else -1
        if j <= 0:
            print('no anchor', path)
            continue
        s2 = s[:j] + blk + s[j:]
    if s2 != s:
        if APPLY:
            open(p, 'w', encoding='utf8').write(s2)
        n += 1
        print(('written ' if APPLY else 'dry ') + path)
print('pages changed:', n)
