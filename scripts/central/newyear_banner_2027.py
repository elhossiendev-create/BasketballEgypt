# -*- coding: utf-8 -*-
"""بانر تهنئة السنة الجديدة 2027 على الرئيسية، ويختفي لوحده بعد رأس السنة.

طلب المالك (٣١ ديسمبر ٢٠٢٦، عن طريق Main): بانر ١٦٠٠×٤٠٠ تحت البانر الرئيسي، في مكان يبان من غير ما
يزاحم المحتوى، ويختفي بعد رأس السنة (٥ يناير).

- البانر بيتحط بعد <main> في index.html بين علامتين، فالتشغيل التاني بيستبدله مش بيكرره.
- بعد ٥ يناير ٢٠٢٧ السكربت بيشيله من الصفحة (وكمان سكربت صغير جوه الصفحة بيخفيه لو الصفحة اتخزنت).
Usage: newyear_banner_2027.py ROOT [--apply]
"""
import datetime, io, os, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
CUT = datetime.date(2027, 1, 5)
START, END = '<!--NY2027:start-->', '<!--NY2027:end-->'
IMG = 'img/newyear-2027-banner.png'
BLOCK = (START +
         '<div id="ny2027" style="max-width:1100px;margin:6px auto 14px;padding:0 10px">'
         '<a href="p/matches.html" style="display:block;border-radius:14px;overflow:hidden;line-height:0">'
         '<img src="%s" alt="كل سنة وأنتم بخير — سنة جديدة سعيدة لكرة السلة المصرية 2027" '
         'style="width:100%%;height:auto;display:block" width="1600" height="400" loading="lazy"></a></div>'
         '<script>(function(){try{var cut=Date.parse("2027-01-04T22:00:00Z");'
         'if(Date.now()>cut){var e=document.getElementById("ny2027");if(e)e.remove();}}catch(_){}})();</script>'
         % IMG + END)

p = os.path.join(ROOT, 'index.html')
s = io.open(p, encoding='utf8').read(); o = s
if START in s and END in s:
    i = s.index(START); j = s.index(END) + len(END)
    s = s[:i] + s[j:]
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()
if today < CUT:
    anchor = "<main class='centered-bottom' id='main' role='main' tabindex='-1'>"
    k = s.index(anchor) + len(anchor)
    s = s[:k] + BLOCK + s[k:]
    print('banner inserted (today %s, hides after %s)' % (today, CUT))
else:
    print('banner removed (today %s >= %s)' % (today, CUT))
if APPLY and s != o:
    io.open(p, 'w', encoding='utf8').write(s)
print('applied' if APPLY else 'dry run')
