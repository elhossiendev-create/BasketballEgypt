# -*- coding: utf-8 -*-
"""News article: the two Dakahlia/Damietta U20 boys results of 8 December 2026 + the group table.
Numbers from the DB (group 254), team name duplicates normalised for the table only. Usage: [ROOT]"""
import html, json, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 'dakahlia-u20-boys-standings-2026-12-08'
PUB = '2026-12-08'
TID, GID = 97, 254
OG = SITE + '/img/og-default-ar.jpg'
E = lambda s: html.escape(str(s), quote=False)

AR_TITLE = 'الدقهلية ودمياط تحت 20: جزيرة الورد في الصدارة بـ16 نقطة بعد الدور الثاني'
AR_DESC = ('ترتيب المجموعة الأولى لبطولة الدقهلية ودمياط تحت 20 سنة (بنين) بعد الدور الثاني: '
           'جزيرة الورد في الصدارة بـ16 نقطة بدون خسارة، والموهوبين 13 والحوار 12 وشباب بلقاس 10 '
           'وم ش ستاد المنصورة 9.')

NM = {'موهوبين الدقهلية': 'الموهوبين'}
nrm = lambda x: NM.get(x, x)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

# --- the two matches of the day ---
day_rows = [dict(r) for r in c.execute(
    """select m.id,m.match_date,m.match_time,m.score_a,m.score_b,ta.name_ar a,tb.name_ar b,v.name_ar v
       from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
       left join venues v on v.id=m.venue_id
       where m.tournament_id=? and m.group_id=? and m.match_date=? and m.status='finished'
       order by m.match_time,m.id""", (TID, GID, PUB))]

# --- group table, duplicates merged by name for display only ---
seen, agg = set(), {}
for m in c.execute(
        """select m.match_date,m.score_a,m.score_b,ta.name_ar a,tb.name_ar b from matches m
           join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
           where m.tournament_id=? and m.group_id=? and m.status='finished' and m.score_a is not null""", (TID, GID)):
    a, b = nrm(m['a']), nrm(m['b'])
    k = (m['match_date'], tuple(sorted([a, b])), tuple(sorted([m['score_a'], m['score_b']])))
    if k in seen:
        continue
    seen.add(k)
    for x in (a, b):
        agg.setdefault(x, {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0})
    A, B = agg[a], agg[b]
    A['p'] += 1; B['p'] += 1
    A['f'] += m['score_a']; A['a'] += m['score_b']
    B['f'] += m['score_b']; B['a'] += m['score_a']
    if m['score_a'] > m['score_b']:
        A['w'] += 1; B['l'] += 1
    else:
        B['w'] += 1; A['l'] += 1
TABLE = sorted(agg.items(), key=lambda kv: (-(kv[1]['w'] * 2 + kv[1]['l']), -(kv[1]['f'] - kv[1]['a'])))
print('matches of the day:', len(day_rows), '| unique group matches:', len(seen))

CS = 'border:1px solid #e3d5c4;padding:4px 3px;text-align:center'
HDR = ''.join('<th style="%s;background:#1B2A41;color:#fff;font-size:11px;white-space:nowrap">%s</th>' % (CS, h)
              for h in ['#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'])
b = ''
for i, (nm, s) in enumerate(TABLE, 1):
    d = s['f'] - s['a']
    b += ('<tr style="background:%s"><td style="%s;font-weight:700">%d</td>'
          '<td style="%s;text-align:right;font-weight:700">%s</td>'
          '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td>'
          '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">\u200e%+d\u200e</td>'
          '<td style="%s"><b>%d</b></td></tr>') % (
        '#FFF4E8' if i % 2 else '#fff', CS, i, CS, E(nm), CS, s['p'], CS, s['w'], CS, s['l'],
        CS, s['f'], CS, s['a'], CS, d, CS, s['w'] * 2 + s['l'])
STAND = ('<table dir="rtl" style="width:100%%;max-width:100%%;border-collapse:collapse;font-size:12px;'
         'margin:4px 0 12px;table-layout:auto"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>') % (HDR, b)


def artime(t):
    if not t:
        return ''
    hh, mm = t.split(':')[:2]
    h = int(hh)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mm, 'م' if h >= 12 else 'ص')


parts = []
parts.append('<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">'
             'إعداد: الحسين محمود محمد</p>')
parts.append('<p class="byc" style="margin:0 0 12px;font-size:13px;color:#6b7280">للتواصل: '
             '<a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;'
             'font-weight:700">egyptbasketballhub@gmail.com</a></p>')
if TABLE:
    lead = TABLE[0]
    parts.append('<p>بطولة الدقهلية ودمياط تحت 20 سنة (بنين) - المجموعة الأولى خلصت الدورين الأول والتاني، '
                 'و%s في الصدارة بـ%d نقطة من %d مباريات، من غير أي خسارة.</p>' % (
                     E(lead[0]), lead[1]['w'] * 2 + lead[1]['l'], lead[1]['p']))
    chase = TABLE[1:]
    if chase:
        parts.append('<p>وراها %s. الفوز بنقطتين والخسارة بنقطة واحدة، والفارق بين الفرق دلوقتي %d نقطة '
                     'بين الأول والخامس.</p>' % (
                         '، '.join('%s %d نقطة' % (E(nm), s['w'] * 2 + s['l']) for nm, s in chase),
                         (lead[1]['w'] * 2 + lead[1]['l']) - (chase[-1][1]['w'] * 2 + chase[-1][1]['l'])))
parts.append('<h2>آخر النتايج اللي ظبطت الترتيب</h2>')
parts.append('<p>الثلاثاء 8 ديسمبر 2026، في ختام الدور الثاني (ماتشات العودة):</p>')
for m in day_rows:
    v = (' — صالة %s' % E(m['v'])) if m['v'] else ''
    parts.append('<p style="margin:6px 0;font-size:15px"><b>%s</b> <span dir="ltr" style="background:#1B2A41;'
                 'color:#fff;border-radius:8px;padding:0 8px;font-weight:800;unicode-bidi:isolate;'
                 'display:inline-block">%d - %d</span> <b>%s</b>%s</p>' % (
        E(nrm(m['a'])), m['score_a'], m['score_b'], E(nrm(m['b'])), v))
parts.append('<h2>ترتيب المجموعة الأولى</h2>')
parts.append('<p style="margin:0 0 4px;font-size:13px;color:#555">الترتيب بعد كل مباريات الدورين: كل فريق لعب '
             '8 مباريات. الفوز نقطتين والخسارة نقطة واحدة، ولو اتساوى فريقين في النقاط بيفرق فارق الأهداف '
             '(له ناقص عليه).</p>')
parts.append(STAND)
parts.append('<p>مفيش أي مباراة في المجموعة من غير نتيجة: العشرين مباراة كلهم اتلعبوا ونتايجهم مسجلة. '
             'اللي لسه من غير مواعيد هو دور النهائي، وفيه 3 خانات بس من غير فرق معلنة، وهنضيفها أول ما تنزل. '
             'كل مباريات وترتيب البطولة: <a href="z-dk-u20-boys.html">الدقهلية ودمياط تحت 20 (بنين)</a> · '
             '<a href="z-dakahlia.html">منطقة الدقهلية ودمياط</a>.</p>')
parts.append('<p class="src" style="font-size:13px;color:#6b7280">المصدر: شيت لجنة مسابقات منطقة الدقهلية ودمياط، '
             'نتايج الدورين الأول والتاني موسم 2026/2027.</p>')
BODY = ''.join(parts)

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
              lambda m: m.group(1) + 'الدقهلية ودمياط, تحت 20, كرة السلة, نتائج, المجموعة الأولى' + m.group(2), head, count=1)
jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                 "mainEntityOfPage": {"@type": "WebPage", "@id": new_url},
                 "headline": AR_TITLE[:110], "description": AR_DESC,
                 "datePublished": PUB + 'T23:20:00+02:00', "dateModified": PUB + 'T23:20:00+02:00',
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

idx = ROOT + '/p/news.html'
s = open(idx, encoding='utf8').read()
if 'news-%s.html' % SLUG in s:
    print('index already has the item')
else:
    li = '<li><a href="news-%s.html">%s</a><br><small>8 ديسمبر 2026</small><br>%s</li>' % (SLUG, AR_TITLE, AR_DESC)
    m = re.search(r'<ul class="nl">', s)
    s = s[:m.end()] + li + s[m.end():]
    open(idx, 'w', encoding='utf8').write(s)
    print('index entry added')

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

# link from the competition page and the zone hub (keep any existing note)
for pg in ('z-dk-u20-boys.html', 'z-dakahlia.html'):
    p = ROOT + '/p/' + pg
    if not __import__('os').path.exists(p):
        print('missing page', pg); continue
    t = open(p, encoding='utf8').read()
    if 'news-%s.html' % SLUG in t:
        print('already linked from', pg); continue
    note = ('<p class="nlk2" style="margin:10px 0;padding:8px 12px;background:#FFF4E8;border-right:4px solid #1B2A41">'
            '<b>ترتيب المجموعة الأولى:</b> <a href="news-%s.html">جزيرة الورد في الصدارة بـ16 نقطة بعد الدور الثاني</a></p>' % SLUG)
    k = t.find("<div class='post-body")
    if k > 0:
        k = t.find('>', k) + 1
        t = t[:k] + note + t[k:]
        open(p, 'w', encoding='utf8').write(t)
        print('linked from', pg)

print('table:', [(nm, s['p'], s['w'], s['l'], s['w'] * 2 + s['l']) for nm, s in TABLE])
