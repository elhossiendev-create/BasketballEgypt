#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Placement stage page for the men's Super League 2026/27 (tournament 132, stage 278).

Built from the database only: rounds 1-14, each round's confirmed matches with date, time and hall,
teams linked to their pages, «لم يُعلن» for fixtures that are not published (no guesses),
a team record table on the site's scoring rule, SEO headings per round, and JSON-LD
(SportsEvent per match, SportsOrganization per team, BreadcrumbList).
Reuses the shell of p/s-cairo-u14g.html. Idempotent.
Usage: superleague_placement_page.py [ROOT]
"""
import datetime, html, io, json, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 'super-league-men-placement-2026-2027'
TID, SID = 132, 278
E = html.escape

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
WIN, LOSS = rule['win_pts'], rule['loss_pts']

ms = [dict(r) for r in c.execute("""
    SELECT m.id, m.match_date, m.match_time, m.round_no, m.status, m.score_a, m.score_b,
           ta.id ta, tb.id tb, ta.name_ar a, tb.name_ar b, ta.slug sa, tb.slug sb, v.name_ar venue
    FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
    LEFT JOIN venues v ON v.id=m.venue_id
    WHERE m.tournament_id=? AND m.stage_id=? AND m.status!='cancelled'
    ORDER BY COALESCE(m.round_no,999), m.match_date, m.match_time, m.id""", (TID, SID))]

teams = {}
for r in ms:
    teams[r['ta']] = (r['a'], r['sa'])
    teams[r['tb']] = (r['b'], r['sb'])
rec = {tid: dict(name=nm, slug=sl, p=0, w=0, l=0, pts=0) for tid, (nm, sl) in teams.items()}
for r in ms:
    if r['status'] == 'finished' and r['score_a'] is not None:
        a, b = rec[r['ta']], rec[r['tb']]
        a['p'] += 1; b['p'] += 1
        if r['score_a'] > r['score_b']:
            a['w'] += 1; b['l'] += 1
        else:
            b['w'] += 1; a['l'] += 1
for v in rec.values():
    v['pts'] = v['w'] * WIN + v['l'] * LOSS

MO = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
AR_D = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
ORD = {1:'الأولى',2:'الثانية',3:'الثالثة',4:'الرابعة',5:'الخامسة',6:'السادسة',7:'السابعة',8:'الثامنة',
       9:'التاسعة',10:'العاشرة',11:'الحادية عشرة',12:'الثانية عشرة',13:'الثالثة عشرة',14:'الرابعة عشرة'}
def fdate(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)
def ftime(t):
    if not t: return 'لم يُعلن'
    h, m = t.split(':')[:2]; h = int(h)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), m, 'م' if h >= 12 else 'ص')

rounds = {}
for r in ms:
    rounds.setdefault(r['round_no'], []).append(r)

def tlink(tid):
    slug = teams[tid][1]
    return ('<a href="t-%s.html" style="color:#1B2A41;font-weight:700;text-decoration:none;'
            'border-bottom:2px solid #E8590C">%s</a>' % (E(slug), E(teams[tid][0])))

CARD = ('<div style="border:1px solid #E6E9EF;border-radius:14px;padding:14px 16px;background:#fff;'
        'box-shadow:0 1px 3px rgba(16,24,40,.06)">{body}</div>')
MATCH = ('<div style="display:flex;gap:10px;align-items:flex-start;padding:9px 0;border-bottom:1px dashed #EDF0F4">'
         '<span style="flex:0 0 auto;background:#1B2A41;color:#fff;border-radius:8px;font-size:12px;font-weight:700;'
         'padding:3px 8px;white-space:nowrap">{time}</span>'
         '<span style="flex:1 1 auto;line-height:1.75">{teams}<br><span style="color:#667085;font-size:13px">'
         '📍 {venue} · {date}</span></span></div>')

h = ['<div class="wrap"><nav class="crumbs" aria-label="مسار التنقل">'
     '<a href="https://egybasketball.com/">الرئيسية</a> ← '
     '<a href="competitions-2026-27.html">البطولات</a> ← '
     '<a href="egyptian-basketball-superleague-men-2026-2027.html">دوري السوبر رجال</a> ← '
     '<span>المرحلة الترتيبية</span></nav>']
Y = '<bdi>2026–2027</bdi>'
h.append('<p class="upd">جدول مباريات دوري السوبر لكرة السلة رجال ' + Y + ' — المرحلة الترتيبية: ١٤ جولة بين '
         '١٨ ديسمبر ٢٠٢٦ و١ فبراير ٢٠٢٧ بمشاركة ٨ فرق. كل ماتش معلن مكتوب بموعده وصالته، '
         'واللي لسه مش معلن مكتوب «لم يُعلن» — مفيش مواعيد مفترضة ولا فرق مخمنة. '
         'المصدر: جدول المرحلة الترتيبية المعلن من النادي (صورة الجدول، ١٧ ديسمبر ٢٠٢٦).</p>')

TEMPL = [
 'في الجولة {o}: {ms}. وباقي لقاءات الجولة ({n}) لسه مش معلنة.',
 'جدول مباريات الجولة {o}: {ms}. الـ{n} ماتشات الباقية في الجولة من غير موعد معلن لحد الآن.',
 'لقاءات الجولة {o} بمواعيدها وصالاتها: {ms}. والباقي ({n} لقاء) لم يُعلن بعد.',
 'مباريات الجولة {o} المعلنة: {ms}. و{n} لقاءات تانية في نفس الجولة لسه من غير إعلان.',
]
unknown_total = 0
h.append('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px;margin:18px 0">')
for rnd in sorted(rounds):
    ordn = ORD.get(rnd, str(rnd))
    body = ['<h2 style="font-size:17px;margin:0 0 4px;color:#1B2A41">الجولة %s – مواعيد ونتائج</h2>' % ordn,
            '<div style="color:#667085;font-size:13px;margin-bottom:6px">%s</div>' % E(fdate(rounds[rnd][0]['match_date']))]
    for r in rounds[rnd]:
        body.append(MATCH.format(time=E(ftime(r['match_time'])),
                                 teams='%s <span style="color:#98A2B3">×</span> %s' % (tlink(r['ta']), tlink(r['tb'])),
                                 venue=E(r['venue'] or 'لم يُعلن'), date=E(fdate(r['match_date']))))
    missing = max(0, (len(teams) // 2) - len(rounds[rnd]))
    if missing:
        unknown_total += missing
        body.append('<div style="padding:9px 0;color:#B54708;font-size:13px">باقي مباريات الجولة (%d ماتش): '
                    '<b>لم يُعلن</b></div>' % missing)
    brief = '، '.join('%s × %s (%s، %s)' % (r['a'], r['b'], ftime(r['match_time']), fdate(r['match_date']))
                      for r in rounds[rnd])
    body.append('<p style="margin:10px 0 0;font-size:13.5px;line-height:1.8;color:#344054">%s</p>'
                % E(TEMPL[(rnd - 1) % len(TEMPL)].format(o=ordn, ms=brief, n=missing)))
    h.append(CARD.format(body=''.join(body)))
h.append('</div>')

h.append('<h2 style="margin:26px 0 6px;color:#1B2A41">ترتيب الفرق في المرحلة الترتيبية</h2>')
h.append('<p class="upd">المرحلة لسه ما بدأتش فكل الفرق صفر؛ الجدول بيتحدث تلقائيًا مع كل نتيجة تتسجل '
         '(فوز %d نقطة وخسارة %d نقطة زي باقي جداول الموقع). كل فريق اسمه لينك لصفحته.' % (WIN, LOSS))
h.append('<div style="overflow-x:auto"><table class="stt"><thead><tr><th>#</th><th>الفريق</th>'
         '<th>لعب</th><th>فاز</th><th>خسر</th><th>النقاط</th></tr></thead><tbody>')
order = sorted(rec.values(), key=lambda v: (-v['pts'], -v['w'], v['name']))
for i, v in enumerate(order, 1):
    h.append('<tr><td>%d</td><td class="t"><a href="t-%s.html">%s</a></td><td>%d</td><td>%d</td><td>%d</td>'
             '<td class="pt">%d</td></tr>' % (i, E(v['slug']), E(v['name']), v['p'], v['w'], v['l'], v['pts']))
h.append('</tbody></table></div>')

h.append('<h2 style="margin:24px 0 6px;color:#1B2A41">كل مباريات المرحلة الترتيبية</h2><ul class="fx">')
for rnd in sorted(rounds):
    for r in rounds[rnd]:
        h.append('<li><span class="tm">ج%d · %s</span> <a href="m-%d.html">%s × %s</a> '
                 '<span class="br">%s · %s</span></li>'
                 % (rnd, E(ftime(r['match_time'])), r['id'], E(r['a']), E(r['b']),
                    E(r['venue'] or 'لم يُعلن'), E(fdate(r['match_date']))))
h.append('</ul>')
h.append('<p style="margin:16px 0"><a href="egyptian-basketball-superleague-men-2026-2027.html">صفحة البطولة</a> · '
         '<a href="matches.html">كل المباريات</a> · <a href="results.html">النتائج</a> · '
         '<a href="tournaments.html">كل البطولات</a></p></div>')
BODY = ''.join(h)

# ---------------------------------------------------------------- JSON-LD
def iso_start(r):
    if r['match_time']:
        return '%sT%s:00+02:00' % (r['match_date'], r['match_time'])
    return r['match_date']

events = []
for rnd in sorted(rounds):
    for r in rounds[rnd]:
        events.append({
            '@context': 'https://schema.org', '@type': 'SportsEvent',
            'name': '%s × %s — دوري السوبر رجال 2026–2027، الجولة %s' % (r['a'], r['b'], ORD.get(rnd, rnd)),
            'startDate': iso_start(r),
            'eventStatus': 'https://schema.org/EventScheduled',
            'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
            'sport': 'Basketball',
            'url': '%s/p/m-%d.html' % (SITE, r['id']),
            'location': {'@type': 'Place', 'name': r['venue'] or 'لم يُعلن',
                         'address': {'@type': 'PostalAddress', 'addressLocality': 'القاهرة', 'addressCountry': 'EG'}},
            'homeTeam': {'@type': 'SportsTeam', 'name': r['a'], 'url': '%s/p/t-%s.html' % (SITE, r['sa'])},
            'awayTeam': {'@type': 'SportsTeam', 'name': r['b'], 'url': '%s/p/t-%s.html' % (SITE, r['sb'])},
            'organizer': {'@type': 'SportsOrganization', 'name': 'الاتحاد المصري لكرة السلة'},
            'competitor': [{'@type': 'SportsTeam', 'name': r['a']}, {'@type': 'SportsTeam', 'name': r['b']}],
        })
orgs = [{'@context': 'https://schema.org', '@type': 'SportsOrganization', 'name': v['name'],
         'url': '%s/p/t-%s.html' % (SITE, v['slug']), 'sport': 'Basketball'} for v in order]
crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
    {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': SITE + '/'},
    {'@type': 'ListItem', 'position': 2, 'name': 'البطولات', 'item': SITE + '/p/competitions-2026-27.html'},
    {'@type': 'ListItem', 'position': 3, 'name': 'دوري السوبر رجال',
     'item': SITE + '/p/egyptian-basketball-superleague-men-2026-2027.html'},
    {'@type': 'ListItem', 'position': 4, 'name': 'المرحلة الترتيبية', 'item': '%s/p/%s.html' % (SITE, SLUG)},
]}
LD = ''.join('<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)
             for o in events + orgs + [crumbs])

shell = io.open(ROOT + '/p/s-cairo-u14g.html', encoding='utf-8').read()
hero = ('<div class="hero"><div class="ribbon">دوري السوبر المصري رجال · <bdi>2026–2027</bdi></div>'
        '<h1>جدول مباريات دوري السوبر لكرة السلة رجال <bdi>2026–2027</bdi> — المرحلة الترتيبية</h1>'
        '<p>مواعيد المباريات وصالاتها في ١٤ جولة، لقاءات كل جولة، وترتيب الفرق — من ١٨ ديسمبر ٢٠٢٦ '
        'إلى ١ فبراير ٢٠٢٧</p></div>')
shell = re.sub(r'<div class="hero">.*?(?=<div class="wrap">)', hero, shell, count=1, flags=re.S)
start = shell.find('<div class="wrap">')
end = shell.find('<div class="foot">')
assert start > 0 and end > start, 'shell markers not found'
out = shell[:start] + BODY + '\n' + shell[end:]
TITLE = ('جدول مباريات دوري السوبر لكرة السلة رجال 2026–2027 — مواعيد ونتائج المرحلة الترتيبية '
         '| Egy Basketball')
DESC = ('جدول مباريات دوري السوبر لكرة السلة رجال 2026–2027: مواعيد المباريات وصالاتها في المرحلة '
        'الترتيبية، لقاءات كل جولة من الأولى للرابعة عشرة، نتائج المباريات فور تسجيلها، وترتيب الفرق — القاهرة.')
CANON = '%s/p/%s.html' % (SITE, SLUG)
out = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % TITLE, out, count=1, flags=re.S)
out = re.sub(r'(<meta name="description" content=").*?(")', lambda m: m.group(1) + DESC + m.group(2), out, count=1, flags=re.S)
out = re.sub(r'(<link rel="canonical" href=").*?(")', lambda m: m.group(1) + CANON + m.group(2), out, count=1)
out = re.sub(r'(<meta property="og:url" content=").*?(")', lambda m: m.group(1) + CANON + m.group(2), out, count=1)
out = re.sub(r'(<meta property="og:title" content=").*?(")', lambda m: m.group(1) + TITLE + m.group(2), out, count=1)
out = re.sub(r'(<meta property="og:description" content=").*?(")', lambda m: m.group(1) + DESC + m.group(2), out, count=1)
OGIMG = SITE + '/img/og-default.jpg'
out = re.sub(r'(<meta name="twitter:title" content=").*?(")', lambda m: m.group(1) + TITLE + m.group(2), out, count=1)
out = re.sub(r'(<meta name="twitter:description" content=").*?(")', lambda m: m.group(1) + DESC + m.group(2), out, count=1)
if 'name="twitter:description"' not in out:
    out = out.replace('</head>', '<meta name="twitter:description" content="%s"/>' % DESC, 1)
if 'name="twitter:title"' not in out:
    out = out.replace('</head>', '<meta name="twitter:title" content="%s"/>' % TITLE, 1)
out = re.sub(r'(<meta property="og:image" content=").*?(")', lambda m: m.group(1) + OGIMG + m.group(2), out, count=1)
out = re.sub(r'(<meta name="twitter:image" content=").*?(")', lambda m: m.group(1) + OGIMG + m.group(2), out, count=1)
out = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index,follow,max-image-preview:large">', out, count=1)
if 'name="robots"' not in out:
    out = out.replace('</head>', '<meta name="robots" content="index,follow,max-image-preview:large"></head>', 1)
# hreflang alternates + JSON-LD before </head>
out = re.sub(r'<script type="application/ld\+json">.*?</script>', '', out, flags=re.S)
webpage = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': TITLE, 'description': DESC,
           'url': CANON, 'inLanguage': 'ar', 'isPartOf': {'@type': 'WebSite', 'name': 'Egy Basketball',
           'url': SITE + '/'}}
LD = ('<script type="application/ld+json">%s</script>' % json.dumps(webpage, ensure_ascii=False)) + LD
alt = ('<link rel="alternate" hreflang="ar" href="%s"/>'
       '<link rel="alternate" hreflang="x-default" href="%s"/>' % (CANON, CANON))
out = out.replace('</head>', alt + LD + '</head>', 1)
io.open(ROOT + '/p/' + SLUG + '.html', 'w', encoding='utf-8').write(out)
print('wrote p/%s.html — %d rounds, %d matches, %d unknown slots, %d teams, %d json-ld blocks'
      % (SLUG, len(rounds), len(ms), unknown_total, len(teams), len(events) + len(orgs) + 1))
