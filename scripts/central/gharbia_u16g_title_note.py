# -*- coding: utf-8 -*-
"""«البطل لسه معلق» note on the Gharbia U16 girls final stage (tournament 55, stage 125).

Owner via Main (29 Dec 2026): the official Gharbia-region poster says the final round ended with
Matrix beating Tanta, the two clubs level on points, so a play-off decides the title. The note states
the situation without claiming a champion and without announcing a date we do not have.

Idempotent: the block sits between <!--gtitle-start--> and <!--gtitle-end--> and is rewritten each run.
Usage: gharbia_u16g_title_note.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
START, END = '<!--gtitle-start-->', '<!--gtitle-end-->'
PAGE = 'p/st-125.html'
NOTE = ('لقب دوري الغربية تحت ١٦ بنات لسه معلق: ماتريكس وطنطا اتساووا في النقاط بعد ختام الدور النهائي، '
        'والبطل بيتحدد في مباراة فاصلة بينهم.')

block = ('%s<div dir="rtl" style="margin:14px 0;padding:10px 14px;background:#FFF4E8;'
         'border:2px solid #E8590C;border-radius:12px;font-size:15px;color:#1B2A41">%s</div>%s'
         % (START, NOTE, END))

path = os.path.join(ROOT, PAGE)
if not os.path.exists(path):
    print('missing', path)
    sys.exit(0)
s = io.open(path, encoding='utf8').read()
s = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
m = re.search(r'</h1>', s)
at = m.end() if m else s.find('<body')
s = s[:at] + '\n' + block + s[at:]
io.open(path, 'w', encoding='utf8').write(s)
print('gharbia u16 girls title note written on', PAGE)
