# -*- coding: utf-8 -*-
"""Port Said upcoming fixtures block: the region page gets the fixtures the region site published
(scheduled matches in the Port Said tournaments). Marker block, idempotent.
Usage: portsaid_fixtures.py ROOT"""
import html
import re
import sqlite3
import sys
import datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
E = html.escape
db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

TODAY = (datetime.datetime.utcnow() + datetime.timedelta(hours=2)).date().isoformat()
rows = db.execute("""select m.id,m.match_date,m.match_time,m.court,ta.name_ar a,tb.name_ar b,
                            t.name_ar tour
                     from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                     join tournaments t on t.id=m.tournament_id
                     left join clubs ca on ca.id=ta.club_id
                     left join clubs cb on cb.id=tb.club_id
                     where m.status='scheduled'
                       and (t.region_id=7 or ca.region_id=7 or cb.region_id=7)
                       and m.match_date>=?
                     order by m.match_date,m.match_time""",(TODAY,)).fetchall()

def ar_date(d):
    x = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (WD[x.weekday()], x.day, MON[x.month - 1], x.year)

def hm(t):
    h, mi = t.split(':')
    h = int(h)
    ap = 'ص' if h < 12 else 'م'
    h12 = h - 12 if h > 12 else h
    return '%d:%s %s' % (h12, mi, ap)

TD = '<td style="border:1px solid #bbb;padding:5px">%s</td>'
out = ['<h2>مباريات بورسعيد القادمة</h2>',
       '<p style="font-size:14px;color:#555">المواعيد من جدول مباريات منطقة بورسعيد الرسمي، والفرق بأسمائها الرسمية. '
       'الترتيب في صفحات المراحل على صفر أو على آخر جدول منشور.</p>',
       '<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">',
       '<thead><tr>' + ''.join('<th style="border:1px solid #bbb;padding:5px;background:#eee">%s</th>' % h
                               for h in ('اليوم', 'الوقت', 'المباراة', 'المرحلة', 'الملعب')) + '</tr></thead><tbody>']
last = None
for r in rows:
    d = ar_date(r['match_date'])
    out.append('<tr>' + TD % E(d if r['match_date'] != last else '') + TD % E(hm(r['match_time']))
               + TD % ('%s × %s' % (E(r['a']), E(r['b']))) + TD % E(r['tour']) + TD % E(r['court'] or '') + '</tr>')
    last = r['match_date']
out.append('</tbody></table></div>')
BLOCK = '<!--PS-FIXTURES-->' + ''.join(out) + '<!--/PS-FIXTURES-->'

p = ROOT + '/p/z-portsaid.html'
s = open(p, encoding='utf8').read()
if '<!--PS-FIXTURES-->' in s:
    s = re.sub(r'<!--PS-FIXTURES-->.*?<!--/PS-FIXTURES-->', lambda m: BLOCK, s, flags=re.S)
    state = 'updated'
else:
    m = re.search(r'<h2[^>]*>', s)
    # insert after the page intro heading block: right before the first standings section
    i = s.find('<h2 class="pt">')
    if i < 0:
        i = s.find('<h2>')
    if i < 0:
        raise SystemExit('no h2 found in z-portsaid.html')
    s = s[:i] + BLOCK + s[i:]
    state = 'inserted'
open(p, 'w', encoding='utf8').write(s)
print('z-portsaid.html', state, 'fixtures', len(rows))
