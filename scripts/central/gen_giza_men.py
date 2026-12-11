# -*- coding: utf-8 -*-
"""Giza region: دوري منطقة الجيزة — درجة أولى رجال (tournament 128) page.

The zone published the final order of the 2026/2027 first-division men's league
only - no match results, no scores, no final-match date. The title was decided by
the table (المركز الأول), not by a final game, so the page shows the order alone.

Individual awards are NOT on the page: the zone's post and the press disagree on
the names (حسن/حسين ياسر, فؤاد سعد/فؤاد أحمد, محمود سعد vs no MVP), so they stay out
until the user sends the honours poster (Main, 11 Dec 05:46).

Page name follows the region-4 convention in comp_link._cfg: z-gz-<code>.html,
so every team/club page links to it automatically. The region hub is rebuilt by
zone_home.py, which runs BEFORE this script in daily.sh, so the hub card is
re-inserted here each run (idempotent).

Usage: gen_giza_men.py [ROOT]
"""
import os, re, sys, html, sqlite3

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SLUG = 'z-gz-men-senior.html'
URL = 'https://egybasketball.com/p/' + SLUG
TITLE = 'دوري منطقة الجيزة درجة أولى رجال 2026/2027 — الترتيب | Egy Basketball'
DESC = 'دوري منطقة الجيزة درجة أولى رجال موسم 2026/2027: الترتيب النهائي — صيد الدقي البطل، نيو جيزة ثاني، 6 أكتوبر ثالث.'
E = lambda s: html.escape(s or '')

# published final order lives in imported_standings (rank + team_name, no numbers).
# club page per club name, for the link on each row.
CLUB_PAGE = {'صيد الدقي': 'club-c126.html', 'نيو جيزة': 'club-c128.html', '6 أكتوبر': 'club-c125.html'}

db = sqlite3.connect(DB)
row = db.execute("select id from tournaments where name_ar=?", ('دوري منطقة الجيزة — درجة أولى رجال',)).fetchone()
if not row:
    raise SystemExit('tournament not found in the DB')
TID = row[0]
rows = db.execute("select rank,team_name from imported_standings where tournament_id=? order by rank", (TID,)).fetchall()
if not rows:
    raise SystemExit('no imported_standings rows for tournament %d' % TID)
FINAL = [(nm, CLUB_PAGE.get(nm), i == 1) for i, (rk, nm) in enumerate(rows, 1)]

TH = 'style="background:#1B2A41;color:#FFF4E8;padding:7px 9px;text-align:right"'
TD = 'style="border:1px solid #f2d9bf;padding:7px 9px"'
CHIP = '<span style="background:#E8590C;color:#fff;border-radius:10px;padding:1px 8px;font-size:12px;margin-inline-start:6px">البطل</span>'

b = []
b.append('<h1 style="color:#1B2A41;font-size:26px;line-height:1.4;margin:6px 0 10px">دوري منطقة الجيزة — درجة أولى رجال</h1>')
b.append('<p>دوري منطقة الجيزة للدرجة الأولى رجال، موسم 2026/2027. الترتيب النهائي للبطولة، واللقب للمركز الأول في الجدول.</p>')
b.append('<h2 style="color:#1B2A41;margin:18px 0 8px">الترتيب النهائي</h2>')
b.append('<div class="tw"><table style="width:100%%;border-collapse:collapse;font-size:15px"><thead><tr>'
         '<th %s>#</th><th %s>النادي</th></tr></thead><tbody>' % (TH, TH))
for i, (name, href, champ) in enumerate(FINAL, 1):
    b.append('<tr><td %s><b>%d</b></td><td %s><a href="%s" style="color:#E8590C;font-weight:700">%s</a>%s</td></tr>'
             % (TD, i, TD, href, E(name), CHIP if champ else ''))
b.append('</tbody></table></div>')
b.append('<p style="font-size:13px;color:#555;margin-top:14px">المصدر: إعلان منطقة الجيزة لكرة السلة، ومتابعة صحفية للترتيب النهائي (9–11 ديسمبر 2026).</p>')
CONTENT = ''.join(b)

src = ROOT + '/p/c-first-men.html'
h = open(src, encoding='utf-8').read()
i = h.find('<div class="nw">')
k = h.find('<!--SHR-->')
if i < 0 or k < 0 or k < i:
    raise SystemExit('shell markers not found in ' + src)
head, tail = h[:i], h[k:]
head = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % TITLE, head, count=1)
head = re.sub(r'<link[^>]*rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % URL, head, count=1)
head = re.sub(r'<meta[^>]*name="description"[^>]*>', '<meta name="description" content="%s">' % DESC, head, count=1)
head = re.sub(r'<link[^>]*rel="alternate"[^>]*hreflang[^>]*>', '', head)
head = head.replace('c-first-men.html', SLUG)

out = ROOT + '/p/' + SLUG
open(out, 'w', encoding='utf-8').write(head + '<div class="nw">' + CONTENT + '</div>' + tail)
print('wrote', out)

# hub card (zone_home.py rebuilds z-giza.html first and does not know about standings-only competitions)
hub = ROOT + '/p/z-giza.html'
if os.path.exists(hub):
    s = open(hub, encoding='utf-8').read()
    if SLUG in s:
        print('hub link already present')
    else:
        m = re.search(r'(<section class="zh-s" id="champs">.*?<div class="zh-g">)', s, re.S)
        if m:
            card = '<div class="zh-c"><a class="l" href="%s">دوري منطقة الجيزة — درجة أولى رجال</a><small>الترتيب النهائي</small></div>' % SLUG
            s = s[:m.end()] + card + s[m.end():]
            open(hub, 'w', encoding='utf-8').write(s)
            print('hub link added')
        else:
            print('WARN: champs grid not found in z-giza.html')
