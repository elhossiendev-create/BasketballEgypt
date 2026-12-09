#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Alexandria U18 girls finals page (p/s-alexandria-u18g.html), built from the DB.

Source of truth: matches of tournament 12 «بطولة الإسكندرية ناشئات تحت 18 سنة», stage «النهائيات»,
scored win 2 / loss 1. Results come from the federation poster «نهائي بطولات الأهم» (Alexandria
Basketball Zone) and, for the Smouha-Olympic game, from the official box-score sheet.

Usage: alex_u18g_finals_page.py [ROOT]
"""
import datetime
import html
import os
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 's-alexandria-u18g'
URL = SITE + '/p/' + SLUG + '.html'
TID = 12
E = html.escape

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute("""
    SELECT m.id, m.match_date, m.match_time, m.score_a, m.score_b, m.status, m.notes,
           ta.id ta, tb.id tb, ta.name_ar a, tb.name_ar b
    FROM matches m JOIN stages s ON s.id = m.stage_id
    JOIN teams ta ON ta.id = m.team_a_id JOIN teams tb ON tb.id = m.team_b_id
    WHERE m.tournament_id = ? AND s.name_ar = 'النهائيات' AND m.status != 'cancelled'
    ORDER BY m.match_date, COALESCE(m.match_time,''), m.id""", (TID,))]

MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو',
      8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']


def fmt_date(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)


def played(r):
    return r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None


st = {}
for r in rows:
    for tid, name in ((r['ta'], r['a']), (r['tb'], r['b'])):
        st.setdefault(tid, {'name': name, 'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0})
    if played(r):
        A, B = r['score_a'], r['score_b']
        sa, sb = st[r['ta']], st[r['tb']]
        sa['p'] += 1; sb['p'] += 1
        sa['pf'] += A; sa['pa'] += B; sb['pf'] += B; sb['pa'] += A
        if A > B:
            sa['w'] += 1; sb['l'] += 1
        else:
            sb['w'] += 1; sa['l'] += 1
tbl = []
for v in st.values():
    v['pts'] = v['w'] * 2 + v['l']
    v['diff'] = v['pf'] - v['pa']
    tbl.append(v)
tbl.sort(key=lambda v: (-v['pts'], -v['diff'], -v['pf']))

pending = [r for r in rows if not played(r)]
# a 4-team round-robin is 6 games: only call it complete when the whole set is recorded
complete = bool(rows) and not pending and len(rows) >= 6

TITLE = 'نهائيات بطولة الإسكندرية ناشئات تحت 18 سنة 2026-2027: النتائج والترتيب | Egy Basketball'
DESC = ('نتائج وترتيب نهائيات بطولة الإسكندرية ناشئات تحت 18 سنة 2026-2027: سموحة والأوليمبي '
        'والاتحاد السكندري وسبورتنج، من نتائج الاتحاد المصري لكرة السلة.')

CSS = '''
:root{--or:#E8590C;--nv:#1B2A41;--cr:#FFF4E8}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#FAF6F1;color:#1B2A41;line-height:1.9;direction:rtl}
.topbar{background:var(--nv);padding:10px 18px;display:flex;justify-content:space-between;align-items:center}
.topbar a{color:#fff;text-decoration:none;font-weight:700}
.topbar .brand{color:var(--or);font-size:20px}
.hero{background:linear-gradient(135deg,var(--or) 0%,#C2410C 45%,var(--nv) 100%);color:#fff;padding:34px 18px 36px;text-align:center}
.hero .ribbon{display:inline-block;background:rgba(255,255,255,.16);border:1.5px solid rgba(255,255,255,.55);border-radius:999px;padding:4px 18px;font-size:14px;margin-bottom:12px}
.hero h1{font-size:26px;line-height:1.5;max-width:820px;margin:0 auto 8px}
.hero p{max-width:720px;margin:0 auto;font-size:16px;color:#FFE8D6}
.wrap{max-width:900px;margin:0 auto;padding:22px 16px 56px}
h2{color:var(--nv);margin:22px 0 8px;font-size:20px}
.stt{width:100%;border-collapse:collapse;margin:8px 0 14px;font-size:15px;direction:rtl;table-layout:fixed}
.stt th{background:#1B2A41;color:#fff;padding:8px 6px;text-align:center;font-size:14px}
.stt td{padding:8px 6px;border-top:1px solid #f2d9bf;text-align:center;background:#fff}
.stt tr:nth-child(even) td{background:#FFF4E8}
.stt td.t{text-align:right;font-weight:700}
.stt td.pt{font-weight:800;color:var(--or)}
.stt th:nth-child(1),.stt td:nth-child(1){width:34px}
.fx{list-style:none;padding:0;margin:0 0 10px}
.fx li{background:#fff;border:1px solid #f2d9bf;border-radius:12px;padding:8px 12px;margin:0 0 8px;font-size:15px}
.fx a{color:var(--nv);text-decoration:none;font-weight:700}
.fx .br{float:left;color:#8A6A4F;font-size:13px}
.note{background:var(--cr);border:2px solid var(--or);border-radius:14px;padding:12px 16px;margin:18px 0;font-size:15px}
.note a{color:var(--or);font-weight:800;text-decoration:none}
.foot{background:var(--nv);color:#FFE8D6;text-align:center;padding:18px;font-size:14px}
.foot a{color:var(--or);font-weight:700}
.crumbs{font-size:14px;color:#8A6A4F;margin-bottom:10px}
.crumbs a{color:var(--or);text-decoration:none}
.upd{font-size:14px;color:#8A6A4F;margin:0 0 14px}
@media(max-width:600px){.stt{font-size:12px}.stt th,.stt td{padding:6px 3px}.hero h1{font-size:21px}}
'''

nav = ('<nav dir="rtl" style="background:#1B2A41;padding:8px 10px;text-align:center;font-size:14px;font-weight:700;line-height:2">'
       + ''.join('<a href="/%s" style="color:#fff;text-decoration:none;margin:0 8px;display:inline-block;padding:2px 4px">%s</a>' % (h, t)
                 for h, t in [('', 'الرئيسية'), ('p/news.html', 'الأخبار'), ('p/matches.html', 'المباريات'),
                              ('p/results.html', 'النتائج'), ('p/standings.html', 'الترتيب'),
                              ('p/teams.html', 'الفرق'), ('p/tournaments.html', 'البطولات')])
       + '</nav>')

head_table = ('<table class="stt"><thead><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فاز</th><th>خسر</th>'
              '<th>له</th><th>عليه</th><th>الفرق</th><th>النقاط</th></tr></thead><tbody>')
body_rows = []
for i, v in enumerate(tbl, 1):
    badge = ''
    if i == 1 and complete:
        badge = (' <span style="display:inline-block;background:#E8590C;color:#fff;font-size:12px;font-weight:700;'
                 'padding:2px 8px;border-radius:10px;vertical-align:middle">البطل</span>')
    body_rows.append('<tr%s><td>%d</td><td class="t">%s%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td>'
                     '<td>%d</td><td>\u200e%+d\u200e</td><td class="pt">%d</td></tr>'
                     % (' style="background:#FFF1E4"' if badge else '', i, E(v['name']), badge,
                        v['p'], v['w'], v['l'], v['pf'], v['pa'], v['diff'], v['pts']))
table_html = head_table + ''.join(body_rows) + '</tbody></table>'

res = ['<h2>النتائج المسجلة</h2><ul class="fx">']
for r in rows:
    if not played(r):
        res.append('<li>%s × %s — %s <span class="br">لم تُسجل</span></li>'
                   % (E(r['a']), E(r['b']), E(fmt_date(r['match_date']))))
        continue
    box = (' <a href="box-%d.html" style="color:#E8590C">بوكس سكور</a>' % r['id']
           if os.path.exists(os.path.join(ROOT, 'p', 'box-%d.html' % r['id'])) else '')
    res.append('<li>%s \u200e%d – %d\u200e %s%s <span class="br">%s</span></li>'
               % (E(r['a']), r['score_a'], r['score_b'], E(r['b']), box, E(fmt_date(r['match_date']))))
res.append('</ul>')

pend_note = ''
if not complete:
    pend_note = ('<p class="note" style="border-color:#8A6A4F"><b>الجدول ناقص:</b> باقي مباريات الدورة '
                 'المجمعة لم تُسجل بعد، والترتيب بيتحسب من النتائج المسجلة بس.</p>')

champ = ''
if complete and tbl:
    champ = ('<p class="note"><b>بطل الدورة المجمعة:</b> %s — %d نقطة من %d مباريات.</p>'
             % (E(tbl[0]['name']), tbl[0]['pts'], tbl[0]['p']))

page = ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n<meta name="description" content="%s">\n'
        '<link rel="canonical" href="%s">\n'
        '<meta name="robots" content="index,follow,max-image-preview:large">\n'
        '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
        '<meta property="og:type" content="article">\n<meta property="og:url" content="%s">\n'
        '<meta property="og:locale" content="ar_EG">\n'
        '<meta property="og:image" content="%s/img/og-default-ar.jpg">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<style>%s</style>\n</head>\n<body>\n' % (E(TITLE), E(DESC), URL, E(TITLE), E(DESC), URL, SITE, CSS)
        + nav
        + '<div class="topbar"><a class="brand" href="%s">إيجي باسكتبول</a>'
          '<a href="z-alexandria.html">منطقة الإسكندرية</a></div>' % SITE
        + '<div class="hero"><div class="ribbon">ناشئات تحت 18 سنة · منطقة الإسكندرية · 2026-2027</div>'
          '<h1>نهائيات بطولة الإسكندرية ناشئات تحت 18 سنة</h1>'
          '<p>الدورة المجمعة — البطل هو صاحب أعلى نقاط في الجدول</p></div>'
        + '<div class="wrap">'
        + '<nav class="crumbs"><a href="%s/">الرئيسية</a> ← <a href="z-alexandria.html">منطقة الإسكندرية</a>'
          ' ← <span>ناشئات تحت 18 سنة</span></nav>' % SITE
        + '<p class="upd">النتائج من جداول الاتحاد المصري لكرة السلة — منطقة الإسكندرية «نهائي بطولات الأهم»، '
          'ومباراة سموحة × الأوليمبي من ورقة الإحصاء الرسمية. الترتيب محسوب من النتائج المسجلة (فوز 2 نقطة، خسارة 1).</p>'
        + champ + table_html
        + (pend_note if not complete else '')
        + ''.join(res)
        + '<div class="note">صفحات مرتبطة: <a href="z-alexandria.html">منطقة الإسكندرية</a> · '
          '<a href="t-alex-smouha-u18-girls.html">سموحة — ناشئات تحت 18</a> · '
          '<a href="t-alex-olympi-u18-girls.html">الأوليمبي — ناشئات تحت 18</a> · '
          '<a href="t-alex-sporting-u18-girls.html">سبورتنج — ناشئات تحت 18</a> · '
          '<a href="t-alex-ittihad-u18-girls-a.html">الاتحاد السكندري أ — ناشئات تحت 18</a></div>'
        + '</div>\n'
        + '<div class="foot">على <a href="%s">Egy Basketball</a> · كل أخبار كرة السلة المصرية</div>\n</body>\n</html>\n' % SITE)

out = os.path.join(ROOT, 'p', SLUG + '.html')
open(out, 'w', encoding='utf-8').write(page)
print('wrote', out, len(page), 'bytes ·', len(rows), 'matches ·', 'complete' if complete else 'partial')
