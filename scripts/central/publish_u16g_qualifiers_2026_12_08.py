# -*- coding: utf-8 -*-
"""Publish the U16 girls Cairo qualifiers article (second round of the Super League): how qualification works,
the eight qualified teams, and the four group tables with rows 1-2 highlighted. All numbers from the DB.
Usage: publish_u16g_qualifiers_2026_12_08.py [ROOT]"""
import html, json, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 'cairo-u16g-qualifiers-2026-12-08'
PUB = '2026-12-08'
SID = 228
OG = SITE + '/img/og-default-ar.jpg'
E = lambda s: html.escape(str(s), quote=False)

AR_TITLE = 'المتأهلون للدور قبل النهائي: ناشئات 16 سنة منطقة القاهرة'
AR_DESC = ('الفرق الثمانية اللي صعدت للدور قبل النهائي في الدور الثاني من دوري السوبر لناشئات تحت 16 سنة '
           'بمنطقة القاهرة، وجداول المجموعات الأربع كاملة بعد التلات جولات مع تعليم المتأهلين.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

GROUPS = [dict(r) for r in c.execute(
    'select id,name_ar,ordinal from groups where stage_id=? order by ifnull(ordinal,id)', (SID,))]

CS = 'border:1px solid #e3d5c4;padding:5px 6px'


def table_rows(gid):
    agg, order = {}, []
    for na, nb, sa, sb in c.execute(
            """select ta.name_ar,tb.name_ar,m.score_a,m.score_b from matches m
               join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
               where m.stage_id=? and m.group_id=? and m.status='finished'""", (SID, gid)):
        for n in (na, nb):
            if n not in agg:
                agg[n] = {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0}
                order.append(n)
        if sa is None or sb is None:
            continue
        A, B = agg[na], agg[nb]
        A['p'] += 1; B['p'] += 1
        A['f'] += sa; A['a'] += sb
        B['f'] += sb; B['a'] += sa
        if sa > sb:
            A['w'] += 1; B['l'] += 1
        else:
            B['w'] += 1; A['l'] += 1
    return sorted(agg.items(), key=lambda kv: (-(kv[1]['w'] * 2 + kv[1]['l']), -(kv[1]['f'] - kv[1]['a'])))


HDR = ''.join('<th style="%s;background:#1B2A41;color:#fff;font-size:13px">%s</th>' % (CS, h)
              for h in ['#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'])

QUAL_BG, QUAL_BAR = '#E4F3E7', '#2E7D32'
OUT_BG, OUT_BAR = '#FFF4E8', '#E8590C'


def standings_html(rows):
    b = ''
    for i, (nm, s) in enumerate(rows, 1):
        d = s['f'] - s['a']
        qual = i <= 2
        bg, bar = (QUAL_BG, QUAL_BAR) if qual else (OUT_BG, OUT_BAR)
        badge = (' <span style="display:inline-block;background:%s;color:#fff;border-radius:10px;'
                 'padding:0 7px;font-size:11px;font-weight:700">تأهل</span>' % QUAL_BAR) if qual else ''
        b += ('<tr style="background:%s">'
              '<td style="%s;border-inline-start:4px solid %s;font-weight:700">%d</td>'
              '<td style="%s;text-align:right;font-weight:700">%s%s</td>'
              '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td>'
              '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">\u200e%+d\u200e</td>'
              '<td style="%s"><b>%d</b></td></tr>') % (
            bg, CS, bar, i, CS, E(nm), badge, CS, s['p'], CS, s['w'], CS, s['l'],
            CS, s['f'], CS, s['a'], CS, d, CS, s['w'] * 2 + s['l'])
    return ('<div style="overflow-x:auto;-webkit-overflow-scrolling:touch">'
            '<table dir="rtl" style="width:100%%;min-width:460px;border-collapse:collapse;font-size:13px;margin:6px 0 12px">'
            '<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>') % (HDR, b)


TABLES = {g['id']: table_rows(g['id']) for g in GROUPS}

# ---------------- body ----------------
parts = []
parts.append('<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">'
             'إعداد: الحسين محمود محمد</p>')
parts.append('<p class="byc" style="margin:0 0 12px;font-size:13px;color:#6b7280">للتواصل: '
             '<a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;'
             'font-weight:700">egyptbasketballhub@gmail.com</a></p>')
parts.append('<p>الدور الثاني من دوري السوبر لناشئات تحت 16 سنة بمنطقة القاهرة خلص بتلات جولات: '
             'الجمعة 4 ديسمبر، والأحد 6 ديسمبر، والثلاثاء 8 ديسمبر 2026. الـ16 فريق اتوزعوا على أربع مجموعات، '
             'وكل فريق لعب 3 مباريات.</p>')
parts.append('<p><b>إزاي التأهل:</b> أول وتاني كل مجموعة صعدوا للدور قبل النهائي (نصف النهائي)، '
             'والفرق اللي خدت المركز التالت والرابع كمّلت مشوارها في الدور ده. الفوز بنقطتين والخسارة بنقطة واحدة، '
             'ولو اتساوى فريقين في النقاط بيفرق فارق الأهداف (له ناقص عليه).</p>')

qual = []
for g in GROUPS:
    rows = TABLES[g['id']]
    if len(rows) >= 2:
        qual.append((g['name_ar'], rows[0], rows[1]))

parts.append('<h2>الفرق الثمانية اللي صعدت</h2>')
parts.append('<ul style="padding-inline-start:20px">%s</ul>' % ''.join(
    '<li><b>%s:</b> %s (%d نقطة) و%s (%d نقطة)</li>' % (
        E(g), E(a[0]), a[1]['w'] * 2 + a[1]['l'], E(b[0]), b[1]['w'] * 2 + b[1]['l'])
    for g, a, b in qual))

parts.append('<h2>جداول المجموعات الأربع</h2>')
parts.append('<div style="display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 4px;font-size:13px">'
             '<span style="display:inline-flex;align-items:center;gap:6px">'
             '<span style="width:14px;height:14px;border-radius:3px;background:%s;border:1px solid %s;display:inline-block"></span>'
             'المركز الأول والتاني: صعدوا للدور قبل النهائي</span>'
             '<span style="display:inline-flex;align-items:center;gap:6px">'
             '<span style="width:14px;height:14px;border-radius:3px;background:%s;border:1px solid %s;display:inline-block"></span>'
             'المركز التالت والرابع: كمّلوا مشوارهم في الدور</span></div>' % (QUAL_BG, QUAL_BAR, OUT_BG, OUT_BAR))
for g in GROUPS:
    parts.append('<h3 style="margin:14px 0 2px;color:#1B2A41">%s</h3>' % E(g['name_ar']))
    parts.append(standings_html(TABLES[g['id']]))

parts.append('<p style="margin:10px 0 4px">النتايج والترتيب بالتفصيل في صفحة البطولة: '
             '<a href="c-u16-girls.html">ناشئات تحت 16 سنة منطقة القاهرة</a>.</p>')
parts.append('<p class="src" style="font-size:13px;color:#6b7280">المصدر: نتايج مباريات الدور الثاني المسجلة '
             'في قاعدة بيانات الموقع، من بوسترات منطقة القاهرة لكرة السلة.</p>')
BODY = ''.join(parts)

# ---------------- page ----------------
shell = open(ROOT + '/p/news-assem-marei-lg-sk-2026-12-07.html', encoding='utf8').read()
i = shell.find("<div class='post-body")
j = shell.find("<div class='post-bottom'")
assert i > 0 and j > i
head = shell[:i]
new_url = '%s/p/news-%s.html' % (SITE, SLUG)
head = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % E(AR_TITLE), head, count=1, flags=re.S)
_MAP = {'description': AR_DESC, 'og:description': AR_DESC, 'twitter:description': AR_DESC,
        'og:title': AR_TITLE, 'twitter:title': AR_TITLE, 'og:url': new_url,
        'og:image': OG, 'twitter:image': OG, 'og:image:width': '1200', 'og:image:height': '630'}


def _meta(m):
    tag = m.group(0)
    k = re.search(r'(?:name|property)=["\']([^"\']+)["\']', tag)
    if k and k.group(1) in _MAP:
        val = E(_MAP[k.group(1)]).replace('"', '&quot;')
        if re.search(r'content=["\'][^"\']*["\']', tag):
            return re.sub(r'content=["\'][^"\']*["\']', 'content="%s"' % val, tag, count=1)
    return tag


head = re.sub(r'<meta[^>]*>', _meta, head)
head = re.sub(r"<link[^>]*rel=['\"]canonical['\"][^>]*>", '<link rel="canonical" href="%s">' % new_url, head)
head = re.sub(r'<script[^>]*application/ld\+json[^>]*>(?:(?!</script>).)*?</script>', '', head, flags=re.S)
head = re.sub(r"<link[^>]*rel=['\"]alternate['\"][^>]*>", '', head)
_old_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", head, re.S)
_old_t = html.unescape(re.sub(r'<[^>]+>', '', _old_h1.group(1))).strip() if _old_h1 else None
if _old_t:
    head = head.replace(_old_h1.group(1), E(AR_TITLE))
    head = head.replace(_old_t, AR_TITLE)
head = re.sub(r'(<meta[^>]*name=["\']keywords["\'] content=["\'])[^"\']*(["\'])',
              lambda m: m.group(1) + 'ناشئات تحت 16 سنة, دوري السوبر, الدور قبل النهائي, منطقة القاهرة, ترتيب, كرة السلة' + m.group(2),
              head, count=1)
jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                 "mainEntityOfPage": {"@type": "WebPage", "@id": new_url},
                 "headline": AR_TITLE[:110], "description": AR_DESC,
                 "datePublished": PUB + 'T23:45:00+02:00', "dateModified": PUB + 'T23:45:00+02:00',
                 "inLanguage": 'ar',
                 "image": {"@type": "ImageObject", "url": OG, "width": 1200, "height": 630},
                 "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                 "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}},
                ensure_ascii=False)
crumb = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE + "/"},
    {"@type": "ListItem", "position": 2, "name": "الأخبار", "item": SITE + "/p/news.html"},
    {"@type": "ListItem", "position": 3, "name": AR_TITLE, "item": new_url}]}, ensure_ascii=False)
head = head.replace('</head>', '<script type="application/ld+json">%s</script>'
                              '<script type="application/ld+json">%s</script></head>' % (jl, crumb), 1)

sys.path.insert(0, '/tmp/central')
import news_links as nl
try:
    body = nl.linkify(BODY, ROOT)
except Exception as e:
    print('linkify skip', e)
    body = BODY

page = head + "<div class='post-body entry-content float-container'>" + body + shell[j:]
open(ROOT + '/p/news-%s.html' % SLUG, 'w', encoding='utf8').write(page)
print('wrote p/news-%s.html (%d bytes)' % (SLUG, len(page)))

# ---------------- news index ----------------
idx = ROOT + '/p/news.html'
s = open(idx, encoding='utf8').read()
if 'news-%s.html' % SLUG in s:
    print('index already has the item')
else:
    li = ('<li><a href="news-%s.html">%s</a><br><small>8 ديسمبر 2026</small><br>%s</li>' % (SLUG, AR_TITLE, AR_DESC))
    m = re.search(r'<ul class="nl">', s)
    s = s[:m.end()] + li + s[m.end():]
    open(idx, 'w', encoding='utf8').write(s)
    print('index entry added')

# ---------------- sitemap ----------------
sm = ROOT + '/sitemap-news.xml'
x = open(sm, encoding='utf8').read()
if new_url in x:
    print('sitemap already has the item')
else:
    entry = ('<url><loc>%s</loc><lastmod>%s</lastmod>'
             '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
             '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>\n' % (new_url, PUB, new_url, new_url))
    m = re.search(r'(<urlset[^>]*>\s*\n)', x)
    x = x[:m.end()] + entry + x[m.end():]
    open(sm, 'w', encoding='utf8').write(x)
    print('sitemap entry added')

# ---------------- link from the competition page (inside the qualifiers block) ----------------
cp = ROOT + '/p/c-u16-girls.html'
p = open(cp, encoding='utf8').read()
rel = 'news-%s.html' % SLUG
p = re.sub(r'<p class="qfl"[^>]*>.*?</p>\s*', '', p, flags=re.S)
k = p.find('id="u16g-qf"')
if k > 0 and rel not in p:
    end = p.find('</div>', k)
    ins = ('<p class="qfl" style="margin:8px 0 0"><b>المتأهلون للدور قبل النهائي:</b> '
           '<a href="%s">اقرأ الخبر بجداول المجموعات الأربع والفرق المتأهلة</a>.</p>' % rel)
    p = p[:end] + ins + p[end:]
    open(cp, 'w', encoding='utf8').write(p)
    print('competition page link added')
else:
    print('competition page link present or qf block missing')

for g, a, b in qual:
    print(g, '|', a[0], a[1]['w'] * 2 + a[1]['l'], '|', b[0], b[1]['w'] * 2 + b[1]['l'])
