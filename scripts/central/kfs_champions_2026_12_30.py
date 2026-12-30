# -*- coding: utf-8 -*-
"""Owner's official poster (30 Dec 2026, via Main) — «حصاد الموسم — دوري منطقة كفر الشيخ 2026-2027».
The three girls' competitions have no matches stored yet, so nothing but the poster's own champions
and runners-up is written: no table, no score, no invented number. Club names are kept exactly as
the poster prints them.

Idempotent (<!--kfs-champ-start--> / <!--kfs-champ-end--> per page).
Usage: kfs_champions_2026_12_30.py [ROOT]
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
START, END = '<!--kfs-champ-start-->', '<!--kfs-champ-end-->'
JOBS = [
    ('p/z-kfs-u18-girls.html', 'دوري الأنسات تحت ١٨ سنة', 'نادي سيتي', 'نادي دسوق'),
    ('p/z-kfs-u16-girls.html', 'دوري البنات تحت ١٦ سنة', 'نادي دسوق', 'مركز التنمية الشبابية بدسوق'),
    ('p/z-kfs-u14-girls.html', 'دوري البنات تحت ١٤ سنة', 'مركز شباب الشمارقة', 'نادي سيتي'),
]
for rel, comp, champ, runner in JOBS:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel); continue
    s = io.open(p, encoding='utf8').read()
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
    block = (START +
             '<div class="champ" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
             'padding:12px 16px;margin:12px 0;font-weight:800;color:#1B2A41">'
             '🏆 %s 2026/2027 — البطل: %s'
             '<div style="font-weight:600;margin-top:6px">الوصيف: %s</div>'
             '<div style="font-weight:500;margin-top:6px;font-size:14px;color:#5a4632">'
             'المصدر: البوستر الرسمي لفرع كفر الشيخ — «حصاد الموسم» لدوري منطقة كفر الشيخ ٢٠٢٦-٢٠٢٧. '
             'جدول المباريات هيتنشر أول ما نتايج الدوري توصل.</div>'
             '</div>' + END) % (comp, champ, runner)
    m = re.search(r"<h1 class='post-title entry-title'>.*?</h1>", s, re.S)
    if not m:
        print('no h1 in', rel); continue
    s = s[:m.end()] + block + s[m.end():]
    io.open(p, 'w', encoding='utf8').write(s)
    print('badge written on', rel)
