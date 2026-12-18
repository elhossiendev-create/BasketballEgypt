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

def set_social(head, title):
    """Keep og:title / twitter:title in step with the page's own <title>."""
    plain = title.replace(' | Egy Basketball', '')
    for pat, tag in ((r'<meta[^>]*property=["\']og:title["\'][^>]*>', 'property="og:title"'),
                     (r'<meta[^>]*name=["\']twitter:title["\'][^>]*>', 'name="twitter:title"')):
        new = '<meta %s content="%s">' % (tag, plain)
        if re.search(pat, head):
            head = re.sub(pat, new, head, count=1)
        else:
            head = head.replace('</title>', '</title>' + new, 1)
    return head


# published final order lives in imported_standings (rank + team_name, no numbers).
# club page per club name, for the link on each row.
CLUB_PAGE = {'صيد الدقي': 'club-c126.html', 'نيو جيزة': 'club-c128.html', '6 أكتوبر': 'club-c125.html'}

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row

COMPS = [
    dict(tid=None, name='دوري منطقة الجيزة — درجة أولى رجال', slug='z-gz-men-senior.html',
         title='دوري منطقة الجيزة درجة أولى رجال 2026/2027 — الترتيب والنتائج | Egy Basketball',
         desc='دوري منطقة الجيزة درجة أولى رجال موسم 2026/2027: الترتيب النهائي (صيد الدقي البطل، نيو جيزة، 6 أكتوبر) والنتائج.',
         standings=True),
    dict(tid=None, name='دوري منطقة الجيزة — درجة أولى سيدات', slug='z-gz-women-senior.html',
         title='دوري منطقة الجيزة درجة أولى سيدات 2026/2027 — النتائج | Egy Basketball',
         desc='دوري منطقة الجيزة درجة أولى سيدات موسم 2026/2027: نتائج الدور النهائي.',
         standings=False),
]
CLUB_PAGE = {'صيد الدقي': 'club-c126.html', 'نيو جيزة': 'club-c128.html', '6 أكتوبر': 'club-c125.html', 'الزمالك': 'club-c127.html'}
TH = 'style="background:#1B2A41;color:#FFF4E8;padding:7px 9px;text-align:right"'
TD = 'style="border:1px solid #f2d9bf;padding:7px 9px"'
CHIP = '<span style="background:#E8590C;color:#fff;border-radius:10px;padding:1px 8px;font-size:12px;margin-inline-start:6px">البطل</span>'



def _award_card(img, alt, label, name):
    return ('<figure style="margin:0;border:1px solid #f2d9bf;border-radius:12px;overflow:hidden;background:#FFF4E8">'
            '<img src="/img/%s" alt="%s" loading="lazy" style="width:100%%;height:auto;display:block">'
            '<figcaption style="padding:10px 12px">'
            '<b style="color:#E8590C;display:block;font-size:14px">%s</b>'
            '<span style="color:#1B2A41;font-weight:700;font-size:17px">%s</span>'
            '</figcaption></figure>') % (img, alt, label, name)

AWARDS_HTML = (
    '<h2 style="color:#1B2A41;margin:22px 0 8px">جوائز الأفراد — مرحلة أولى درجة أولى رجال</h2>'
    '<p style="font-size:15px;color:#333;margin:0 0 10px">أعلنت منطقة الجيزة لكرة السلة جوائز الدور النهائي من مرحلة أولى درجة أولى رجال كالتالي:</p>'
    '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:12px 0 6px">'
    + _award_card('giza-awards-2026-mvp-mahmoud-saad.jpg','بوستر تكريم منطقة الجيزة لكرة السلة: أفضل لاعب MVP محمود سعد','أفضل لاعب (MVP)','محمود سعد')
    + _award_card('giza-awards-2026-three-points-fouad-saad.jpg','بوستر تكريم منطقة الجيزة لكرة السلة: هداف الرمية الثلاثية فؤاد سعد','هداف الرمية الثلاثية','فؤاد سعد')
    + _award_card('giza-awards-2026-top-scorer-hassan-yasser.jpg','بوستر تكريم منطقة الجيزة لكرة السلة: هداف البطولة حسن ياسر','هداف البطولة','حسن ياسر')
    + '</div>'
)

def content_for(tid, name, with_standings):
    b = ['<h1 style="color:#1B2A41;font-size:26px;line-height:1.4;margin:6px 0 10px">%s</h1>' % E(name)]
    b.append('<p>%s، موسم 2026/2027.</p>' % E(name))
    if with_standings:
        rows = db.execute("select rank,team_name from imported_standings where tournament_id=? order by rank", (tid,)).fetchall()
        if rows:
            b.append('<h2 style="color:#1B2A41;margin:18px 0 8px">الترتيب النهائي</h2>')
            b.append('<div class="tw"><table style="width:100%%;border-collapse:collapse;font-size:15px"><thead><tr><th %s>#</th><th %s>النادي</th></tr></thead><tbody>' % (TH, TH))
            for i, (rk, nm) in enumerate(rows, 1):
                href = CLUB_PAGE.get(nm)
                cell = ('<a href="%s" style="color:#E8590C;font-weight:700">%s</a>' % (href, E(nm))) if href else E(nm)
                b.append('<tr><td %s><b>%d</b></td><td %s>%s%s</td></tr>' % (TD, i, TD, cell, CHIP if i == 1 else ''))
            b.append('</tbody></table></div>')
    ms = db.execute("""select m.id,m.match_date,m.score_a,m.score_b,ta.name_ar a,tb.name_ar b,v.name_ar vn,s.name_ar sn
                       from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                       left join venues v on v.id=m.venue_id left join stages s on s.id=m.stage_id
                       where m.tournament_id=? and m.status='finished' order by m.match_date,m.id""", (tid,)).fetchall()
    if ms:
        b.append('<h2 style="color:#1B2A41;margin:20px 0 8px">النتائج</h2>')
        b.append('<div class="tw"><table style="width:100%%;border-collapse:collapse;font-size:15px"><thead><tr>'
                 '<th %s>التاريخ</th><th %s>الماتش</th><th %s>النتيجة</th><th %s>الملعب</th></tr></thead><tbody>' % (TH, TH, TH, TH))
        for m in ms:
            b.append('<tr><td %s dir="ltr">%s</td><td %s><a href="m-%d.html" style="color:#1B2A41">%s × %s</a><small style="color:#666;display:block">%s</small></td>'
                     '<td %s><b>%s مقابل %s</b></td><td %s>%s</td></tr>'
                     % (TD, m['match_date'], TD, m['id'], E(m['a']), E(m['b']), E(m['sn'] or ''), TD, m['score_a'], m['score_b'], TD, E(m['vn'] or '')))
        b.append('</tbody></table></div>')
    if with_standings:
        # جوائز الأفراد — من بوستر التكريم الرسمي اللي بعته المستخدم (Main، 11 ديسمبر 2026 3:38 م)
        b.append(AWARDS_HTML)
    b.append('<p style="font-size:13px;color:#555;margin-top:14px">المصادر: كروت وإعلانات منطقة الجيزة لكرة السلة (ديسمبر 2026)' + ('، ومنطقة الجيزة لكرة السلة — بوستر التكريم الرسمي (جوائز الأفراد)' if with_standings else '') + '.</p>')
    return ''.join(b)


src = ROOT + '/p/c-first-men.html'
h = open(src, encoding='utf-8').read()
i = h.find('<div class="nw">')
k = h.find('<!--SHR-->')
if i < 0 or k < 0 or k < i:
    raise SystemExit('shell markers not found in ' + src)
head, tail = h[:i], h[k:]
head = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % TITLE, head, count=1)
head = set_social(head, TITLE)
head = re.sub(r'<link[^>]*rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % URL, head, count=1)
head = re.sub(r'<meta[^>]*name="description"[^>]*>', '<meta name="description" content="%s">' % DESC, head, count=1)
head = re.sub(r'<link[^>]*rel="alternate"[^>]*hreflang[^>]*>', '', head)
head = head.replace('c-first-men.html', SLUG)

for comp in COMPS:
    r = db.execute("select id from tournaments where name_ar=?", (comp['name'],)).fetchone()
    if not r:
        print('SKIP (مفيش بطولة):', comp['name']); continue
    tid = r[0]
    body = content_for(tid, comp['name'], comp['standings'])
    head = h[:i]
    head = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % comp['title'], head, count=1)
    head = set_social(head, comp['title'])
    head = re.sub(r'<link[^>]*rel="canonical"[^>]*>', '<link rel="canonical" href="https://egybasketball.com/p/%s">' % comp['slug'], head, count=1)
    head = re.sub(r'<meta[^>]*name="description"[^>]*>', '<meta name="description" content="%s">' % comp['desc'], head, count=1)
    head = re.sub(r'<link[^>]*rel="alternate"[^>]*hreflang[^>]*>', '', head)
    head = head.replace('c-first-men.html', comp['slug'])
    open(ROOT + '/p/' + comp['slug'], 'w', encoding='utf-8').write(head + '<div class="nw">' + body + '</div>' + tail)
    print('wrote', comp['slug'])

# hub cards (zone_home.py rebuilds z-giza.html first and does not know about standings-only competitions)
hub = ROOT + '/p/z-giza.html'
if os.path.exists(hub):
    s2 = open(hub, encoding='utf-8').read()
    for comp in COMPS:
        if comp['slug'] in s2: continue
        m2 = re.search(r'(<section class="zh-s" id="champs">.*?<div class="zh-g">)', s2, re.S)
        if not m2: print('WARN: champs grid not found'); break
        card = '<div class="zh-c"><a class="l" href="%s">%s</a><small>الترتيب والنتائج</small></div>' % (comp['slug'], E(comp['name']))
        s2 = s2[:m2.end()] + card + s2[m2.end():]
        print('hub link added', comp['slug'])
    open(hub, 'w', encoding='utf-8').write(s2)
