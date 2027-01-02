# -*- coding: utf-8 -*-
"""عرض أسماء نهائيات القاهرة بدون لاحقة (أ)/(ب) — قرار المالك ٢ يناير ٢٠٢٧.

«(أ)/(ب) كانوا في الدور الأول بس، ومفيش أ/ب في الدور النهائي (المراكز ١–٤)».
فقط على صفحة المرحلة 345 وصفحة يوم ٢ يناير: «الاهلي (أ)» → «الأهلي» و«الزهور (أ)» → «الزهور».
سجلات الفرق وماتشات الدور الأول زي ما هي — السكربت بيغيّر النص المعروض بس. idempotent.
Usage: cairo_finals_display_2027_01_02.py [ROOT] [--apply]
"""
import os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
PAGES = ['p/st-345.html', 'p/day-2027-01-02.html']
MAP = [('الاهلي (أ)', 'الأهلي'), ('الزهور (أ)', 'الزهور')]

for rel in PAGES:
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print('missing', rel); continue
    s = open(path, encoding='utf8').read()
    orig = s
    n = 0
    for old, new in MAP:
        n += s.count(old)
        s = s.replace(old, new)
    if s != orig and APPLY:
        open(path, 'w', encoding='utf8').write(s)
    print('%s: %d replacement(s)%s' % (rel, n, '' if APPLY else ' [dry]'))
