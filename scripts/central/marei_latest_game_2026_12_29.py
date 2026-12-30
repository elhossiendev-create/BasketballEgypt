# -*- coding: utf-8 -*-
"""Assem Marei — latest game line on his player page (Arabic + English), 29 Dec 2026.

Owner via Main (30 Dec 2026): he came back after missing two games with an eye injury, scored
18 points and grabbed 15 rebounds, but Changwon LG lost 74-76 to league leaders Anyang Jung Kwan
Jang on 29 Dec — a third straight defeat, after Anyang tied it with a three one second from the end
and scored the winner off an offensive rebound. Sources: MyDaily, Basket Korea, Yonhap.

Rewrites the <!--MRTD--> block in place, so the page never carries two "latest game" lines.

Usage: marei_latest_game_2026_12_29.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')

AR = ('<!--MRTD--><h2>أحدث مباراة</h2>'
      '<p><b>١٨ نقطة و١٥ متابعة:</b> مع تشانجوون LG أمام أنيانج جانجانج (٧٤–٧٦) في الدوري الكوري، '
      'الثلاثاء ٢٩ ديسمبر ٢٠٢٦ — رجع بعد غياب مباراتين بسبب إصابة في العين، والخسارة التالتة على التوالي للفريق. '
      'أنيانج (متصدر الدوري) عادل النتيجة بثلاثية قبل ثانية من النهاية، وسجل سلة الفوز من متابعة هجومية.</p>'
      '<p>وقبلها: تريبل دبل ١٧ نقطة و٢٣ متابعة و١٠ تمريرات و٥ استلاب أمام سوان kt (١٠١–٩٠) في الدوري الكوري، '
      'السبت ١٩ ديسمبر ٢٠٢٦.</p>'
      '<p style="font-size:13px;color:#666">المصدر: MyDaily وBasket Korea وYonhap (٢٩ ديسمبر ٢٠٢٦).</p>'
      '<h2>آخر أخباره</h2><ul>'
      '<li><a href="news-assem-marei-lg-samsung-2026-12-14.html">عاصم مرعي مع تشانجوون LG أمام سامسونج</a></li>'
      '<li><a href="news-assem-marei-lg-sk-2026-12-07.html">عاصم مرعي مع تشانجوون LG أمام SK</a></li>'
      '</ul><!--/MRTD-->')

EN = ('<!--MRTD--><h2>Latest game</h2>'
      '<p><b>18 points and 15 rebounds:</b> for Changwon LG against Anyang Jung Kwan Jang (74-76) in the '
      'Korean League, Tuesday 29 December 2026 — back after missing two games with an eye injury, and a '
      'third straight defeat for the team. League leaders Anyang tied it with a three one second from the '
      'end and scored the winner off an offensive rebound.</p>'
      '<p>Before that: a triple-double of 17 points, 23 rebounds, 10 assists and 5 steals against Suwon kt '
      '(101-90) in the Korean League, Saturday 19 December 2026.</p>'
      '<p style="font-size:13px;color:#666">Source: MyDaily, Basket Korea and Yonhap (29 December 2026).</p>'
      '<h2>Latest news</h2><ul>'
      '<li><a href="en-news-assem-marei-lg-samsung-2026-12-14.html">Assem Marei and Changwon LG against Samsung</a></li>'
      '<li><a href="en-news-assem-marei-lg-sk-2026-12-07.html">Assem Marei and Changwon LG against SK</a></li>'
      '</ul><!--/MRTD-->')

for path, blk in (('p/legend-assem-marei.html', AR), ('en/p/en-legend-assem-marei.html', EN)):
    fp = os.path.join(ROOT, path)
    if not os.path.exists(fp):
        print('skip', path)
        continue
    s = io.open(fp, encoding='utf8').read()
    if '<!--MRTD-->' in s:
        s = re.sub(r'<!--MRTD-->.*?<!--/MRTD-->', lambda m: blk, s, flags=re.S)
    else:
        i = s.find('<h2>')
        s = s[:i] + blk + s[i:] if i > 0 else s + blk
    io.open(fp, 'w', encoding='utf8').write(s)
    print('updated', path)
