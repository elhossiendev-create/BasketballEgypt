#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Explain the Murtabit men's final on its stage page: two legs, then the decider.

The owner asked (via Main, 16 Dec 2026) for this to live in the build, not only in a database
note, because the nightly rebuilds pages and the note would otherwise disappear.
Idempotent: the block sits between <!--MBFN:start--> and <!--MBFN:end-->.
Usage: murtabit_final_note.py ROOT
"""
import io, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGE = ROOT + '/p/st-123.html'
START, END = '<!--MBFN:start-->', '<!--MBFN:end-->'
NOTE = ('<p style="font-size:15px;background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;'
        'padding:10px 14px;margin:10px 0">النهائي اتلعب على مباراتين ذهاب وإياب: الاتحاد السكندري '
        '٦٩-٦٣ يوم ٢٥ نوفمبر، و٩٦-٨٤ يوم ٢٧ نوفمبر. وبعد ما تعادلت نقاط الفريقين في مجموع منافسات '
        'الرجال والمرتبط تحت ١٦ سنة، اتلعبت <b>مباراة فاصلة</b> يوم ٣٠ نوفمبر كسبها الاتحاد ٨٠-٧٦ '
        'وحسم بيها اللقب.</p>')

try:
    s = io.open(PAGE, encoding='utf-8').read()
except FileNotFoundError:
    print('st-123.html missing, nothing to do'); raise SystemExit(0)
block = START + NOTE + END
if START in s:
    s = s[:s.index(START)] + block + s[s.index(END) + len(END):]
else:
    i = s.find('post-body entry-content float-container')
    if i == -1:
        print('insertion point not found'); raise SystemExit(0)
    j = s.index('>', i) + 1
    s = s[:j] + block + s[j:]
io.open(PAGE, 'w', encoding='utf-8').write(s)
print('st-123.html: final note written')
