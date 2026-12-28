# -*- coding: utf-8 -*-
"""Rebuild a stage page's match list in the Kooora-style day layout the owner asked for.

Owner via Main (28 Dec 2026): «كل يوم بعنوانه وتاريخه، وتحته الماتشات سطر سطر بشكل كورة
(الفريقين، الساعة أو النتيجة، الحالة، والصالة بلينك اللوكيشن)، نظيفة وواضحة على الموبايل
من غير كلام مقطوع. ولو في ترتيب للدورة يبقى تحتها.»

Everything comes from the DB (matches, teams, venues). No invented time, hall or result:
a value the DB does not hold simply does not print. The page shell is kept; only the
content block between the post body and the post footer is rewritten.

Usage: stage_page_kooora.py ROOT STAGE_ID
"""
import datetime
import html
import re
import sqlite3
import sys
import urllib.parse

DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
AR_DAYS = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس',
             'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_time(t):
    if not t:
        return ''
    h, m = [int(x) for x in t.split(':')[:2]]
    return '%d:%02d %s' % (h % 12 or 12, m, 'ص' if h < 12 else 'م')


def day_label(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_DAYS[dt.weekday()], dt.day, AR_MONTHS[dt.month - 1], dt.year)


ROW = ('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;background:#fff;'
       'border:1px solid #e9e9e9;border-radius:12px;padding:10px 12px;margin:8px 0">'
       '<a href="m-%d.html" style="flex:1 1 55%%;min-width:0;text-decoration:none;color:#1B2A41">'
       '<span style="display:block;font-weight:700;font-size:15px;line-height:1.5;word-break:break-word">%s</span>'
       '<span style="display:block;font-weight:700;font-size:15px;line-height:1.5;word-break:break-word">%s</span>'
       '</a>'
       '<span style="flex:0 0 auto;min-width:74px;text-align:center;font-weight:700;color:#E8590C;font-size:15px">%s</span>'
       '<span style="flex:1 1 100%%;font-size:12.5px;color:#666;line-height:1.6">%s</span>'
       '</div>')


def main():
    root, sid = sys.argv[1].rstrip('/'), int(sys.argv[2])
    page = '%s/p/st-%d.html' % (root, sid)
    c = sqlite3.connect(DB)
    stage = c.execute('select s.name_ar,t.name_ar from stages s join tournaments t on t.id=s.tournament_id '
                      'where s.id=?', (sid,)).fetchone()
    if not stage:
        print('stage %d not found' % sid)
        return 1
    rows = c.execute('select m.id,m.match_date,m.match_time,m.score_a,m.score_b,m.status,'
                     'ta.name_ar,tb.name_ar,v.name_ar,v.map_url '
                     'from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id '
                     'left join venues v on v.id=m.venue_id where m.stage_id=? '
                     'order by coalesce(m.match_date,"9999-12-31"),coalesce(m.match_time,"99:99"),m.id', (sid,)).fetchall()
    out = ['<div class="nw"><h2 class="pt" style="font-size:22px;color:#1B2A41">%s: %s</h2>'
           '<p>كل مباريات المرحلة يوم بيوم: الفريقين والساعة أو النتيجة والصالة.</p></div>'
           % (E(stage[1]), E(stage[0]))]
    day = None
    for mid, d, tm, sa, sb, st, na, nb, vn, vmap in rows:
        if d != day:
            day = d
            out.append('<h3 style="margin:22px 0 6px;font-size:17px;color:#E8590C;border-bottom:2px solid #F1D5BE;'
                       'padding-bottom:6px">%s</h3>' % E(day_label(d) if d else 'بدون تاريخ'))
        if st == 'finished' and sa is not None:
            centre = '%d – %d' % (sa, sb)
        else:
            centre = E(ar_time(tm))
        bits = []
        if vn:
            link = vmap
            if not link:
                link = 'https://www.google.com/maps/search/?api=1&query=' + urllib.parse.quote(vn)
            bits.append('📍 %s · <a href="%s" target="_blank" rel="noopener" style="color:#E8590C">'
                        'الموقع على الخريطة</a>' % (E(vn), E(link)))
        out.append(ROW % (mid, E(na or ''), E(nb or ''), centre, ' · '.join(bits)))
    out.append('<div class="nw"><p style="margin-top:18px"><a href="matches.html">كل المباريات</a></p></div>')
    body = ''.join(out)
    s = open(page, encoding='utf-8').read()
    start = s.find('<div class="nw">')
    end = s.find("<div class='post-bottom'>")
    if start < 0 or end < 0 or end < start:
        print('content markers not found in %s' % page)
        return 1
    open(page, 'w', encoding='utf-8').write(s[:start] + body + s[end:])
    print('st-%d: %d matches in %d days rewritten' % (sid, len(rows), len({r[1] for r in rows})))
    return 0


if __name__ == '__main__':
    sys.exit(main())
