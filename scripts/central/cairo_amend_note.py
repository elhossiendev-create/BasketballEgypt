# -*- coding: utf-8 -*-
"""Insert/refresh the "تعديل هام على الجدول" note on Cairo mini pages whose poster carried an amendment.
Marker-based and idempotent; the note removes itself once the fixture date has passed.
Run after matches_strip.py (which rebuilds the card region after <!--MS-->).
"""
import sys, datetime, io
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
today = datetime.date.today().isoformat()
# page -> (fixture date, arabic day label, extra note or '')
PAGES = {
    'c-u13-boys.html': ('2026-12-05', 'السبت 5 ديسمبر 2026', ''),
    'c-u13-girls.html': ('2026-12-05', 'السبت 5 ديسمبر 2026', ''),
    'c-u12-boys.html': ('2026-12-04', 'الجمعة 4 ديسمبر 2026', ''),
    'c-u10-girls.html': ('2026-12-04', 'الجمعة 4 ديسمبر 2026',
                         ' ومباريات هذه الفئة تُقام بنظام 3×3 على نصف ملعب، وكل مباراة على الملعب المرقّم المذكور (1 أو 2 أو 3) داخل النادي.'),
}
A = '<!--amend-->'; B = '<!--/amend-->'
for page, (d, label, extra) in PAGES.items():
    p = ROOT + '/p/' + page
    try:
        s = open(p, encoding='utf8').read()
    except IOError:
        print('missing', page); continue
    # drop any previous note
    while A in s and B in s:
        i = s.index(A); j = s.index(B) + len(B)
        s = s[:i] + s[j:]
    if today <= d:
        note = (A + '<p style="border-right:4px solid #E8590C;background:#FFF4E8;padding:8px 10px;margin:8px 0;font-size:14px">'
                '<b>تعديل هام على الجدول:</b> جدول مباريات ' + label + ' المعروض هنا هو الجدول المعدّل، والمواعيد المعروضة أدناه هي المواعيد الجديدة بعد التعديل، وفق جدول منطقة القاهرة المعلن.' + extra + '</p>' + B)
        if '<!--MS-->' in s:
            s = s.replace('<!--MS-->', note + '<!--MS-->', 1)
        else:
            print('no MS marker', page); continue
    open(p, 'w', encoding='utf8').write(s)
    print('note', 'set' if today <= d else 'cleared', page)
