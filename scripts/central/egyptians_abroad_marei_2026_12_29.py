# -*- coding: utf-8 -*-
"""Egyptians-abroad page: Assem Marei's latest-game card (Arabic + English), 29 Dec 2026 game.

Owner via Main (30 Dec 2026). Replaces the stale 14 Dec line with the 29 Dec game:
Changwon LG 74-76 Anyang Jung Kwan Jang — 18 points, 15 rebounds, back after two games out with an
eye injury, a third straight defeat. Sources: MyDaily, Basket Korea, Yonhap.

Usage: egyptians_abroad_marei_2026_12_29.py [ROOT]
"""
import io
import os
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')

AR = [
    ('<p class="row"><b>آخر ماتش:</b> 14 ديسمبر 2026 — تشانجوون LG 83 مقابل 69 سول سامسونج (فوز)</p>',
     '<p class="row"><b>آخر ماتش:</b> 29 ديسمبر 2026 — تشانجوون LG 74 مقابل 76 أنيانج جانجانج (خسارة)</p>'),
    ('<p class="row"><b>أرقامه:</b> 26 نقطة · 19 متابعة — الأعلى في المباراة من الفريقين</p>',
     '<p class="row"><b>أرقامه:</b> 18 نقطة · 15 متابعة — رجع بعد غياب مباراتين بسبب إصابة في العين</p>'),
    ('<p class="row prev">قبلها: 12 ديسمبر — 10 نقاط و14 متابعة في الفوز 94 مقابل 81 على أولسان موبيس · 7 ديسمبر — 14 نقطة و14 متابعة و6 تمريرات في الفوز 85 مقابل 61 على سول SK</p>',
     '<p class="row prev">قبلها: 14 ديسمبر — 26 نقطة و19 متابعة في الفوز 83 مقابل 69 على سول سامسونج · '
     '12 ديسمبر — 10 نقاط و14 متابعة في الفوز 94 مقابل 81 على أولسان موبيس · 7 ديسمبر — 14 نقطة و14 متابعة '
     'و6 تمريرات في الفوز 85 مقابل 61 على سول SK</p>'),
    ('<p class="row prev">LG في ثالث فوز على التوالي بعد مباراة 14 ديسمبر، وسجله 11–10 وخامس الترتيب.</p>',
     '<p class="row prev">دي الخسارة التالتة على التوالي لتشانجوون LG؛ أنيانج جانجانج (متصدر الدوري) عادل '
     'النتيجة بثلاثية قبل ثانية من النهاية وسجل سلة الفوز من متابعة هجومية.</p>'),
]

path = os.path.join(ROOT, 'p/egyptians-abroad.html')
s = io.open(path, encoding='utf8').read()
done = 0
for old, new in AR:
    if old in s:
        s = s.replace(old, new, 1)
        done += 1
    elif new in s:
        done += 1
io.open(path, 'w', encoding='utf8').write(s)
print('ar replacements applied:', done, 'of', len(AR))
