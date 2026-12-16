#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final preliminary-round table for Gharbia U18 girls (tournament 113), from the official
Gharbia region poster the owner sent (via Main, 16 Dec 2026). Our database holds only 3 of the
42 preliminary matches and no «سيتي كفر الشيخ» record, so the numbers are the federation's, kept
verbatim, and the page says so. The top four are the teams already in the final stage (st-260).
Idempotent: the block sits between <!--GHU18G:start--> and <!--GHU18G:end-->.
Usage: gharbia_u18g_table.py ROOT
"""
import io, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGE = ROOT + '/p/st-225.html'
START, END = '<!--GHU18G:start-->', '<!--GHU18G:end-->'
# (rank, name, team page or '', played, won, lost, for, against, diff, points)
ROWS = [
    (1, 'طنطا أ', 't-tm-00336.html', 12, 11, 1, 646, 328, '+318', 23),
    (2, 'بلدية المحلة', 't-tm-00338.html', 12, 11, 1, 649, 379, '+270', 23),
    (3, 'كفر الزيات', 't-tm-00606.html', 12, 8, 4, 478, 416, '+62', 20),
    (4, 'سيتي طنطا', 'club-c348.html', 12, 6, 6, 475, 440, '+35', 18),
    (5, 'سيتي كفر الشيخ', '', 12, 3, 9, 375, 576, '-201', 15),
    (6, '٢٣ يوليو', 't-tm-00611.html', 12, 2, 10, 276, 481, '-205', 13),
    (7, 'العبد', 't-tm-00610.html', 12, 1, 11, 266, 545, '-279', 13),
]

def build():
    head = ('<h2 style="font-size:20px;color:#1B2A41;margin:18px 0 6px">'
            'الترتيب النهائي للدور التمهيدي — المصدر: منطقة الغربية</h2>'
            '<table style="border-collapse:collapse;width:100%;margin:8px 0">'
            '<tr><th>#</th><th>الفريق</th><th>لعب</th><th>فوز</th><th>خسارة</th>'
            '<th>له</th><th>عليه</th><th>الفارق</th><th>النقاط</th></tr>')
    out = [head]
    for r, name, page, pl, w, l, f, a, d, pts in ROWS:
        who = '<a href="%s">%s</a>' % (page, name) if page else name
        out.append('<tr><td>%d</td><td style="text-align:right">%s</td><td>%d</td><td>%d</td>'
                   '<td>%d</td><td>%d</td><td>%d</td><td>%s</td><td><b>%d</b></td></tr>'
                   % (r, who, pl, w, l, f, a, d, pts))
    out.append('</table>')
    out.append('<p style="font-size:14px;color:#5A6B80">الترتيب محسوب من نتايج الاتحاد (بيان منطقة '
               'الغربية الرسمي)، مش من قاعدة الموقع، لحد ما نكمّل نتايج الدور التمهيدي عندنا. '
               '«طنطا» في البيان هي «طنطا أ». سيتي كفر الشيخ مالهاش ماتشات مسجلة عندنا.</p>')
    out.append('<p style="font-size:14px;color:#5A6B80">المتأهلون للأدوار النهائية (أول ٤): '
               'طنطا أ، بلدية المحلة، كفر الزيات، سيتي طنطا.</p>')
    out.append('<p style="font-size:14px;color:#5A6B80">سجلنا فيه ٣ ماتشات من الدور التمهيدي لحد '
               'الآن، وباقي النتايج بتتضاف أول ما توصل.</p>')
    return START + ''.join(out) + END

s = io.open(PAGE, encoding='utf-8').read()
block = build()
if START in s:
    s = s[:s.index(START)] + block + s[s.index(END) + len(END):]
else:
    for anchor in ('<h2>المباريات</h2>', '<div class="mc'):
        if anchor in s:
            s = s.replace(anchor, block + anchor, 1)
            break
    else:
        i = s.find('<div class="nw">')
        if i == -1:
            print('st-225.html: no insertion point, table not written'); raise SystemExit(0)
        j = s.find('</div>', i) + 6
        s = s[:j] + block + s[j:]
io.open(PAGE, 'w', encoding='utf-8').write(s)
print('st-225.html: preliminary table written')
