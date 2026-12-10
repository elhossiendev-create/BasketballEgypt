# -*- coding: utf-8 -*-
"""Cairo region U18 boys Super League finals (2026/2027): fixtures page built from the DB stage
(نهائيات دوري السوبر, tournament 9) plus two zeroed ranking-band tables. Idempotent.
Usage: cairo_u18b_super_finals.py ROOT
"""
import sys, re, html, json, datetime, sqlite3

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
sys.argv = [sys.argv[0], ROOT]
src = open('/tmp/central/news_pages.py', encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E = html.escape

SLUG = 'cairo-u18b-super-finals-2026.html'
U = 'https://egybasketball.com/p/' + SLUG
T = 'نهائيات منطقة القاهرة ناشئين 18 سنة — دوري السوبر 2026/2027: الجدول والمواعيد'
H1 = 'نهائيات منطقة القاهرة لكرة السلة — نهائي دوري السوبر — مرحلة 18 سنة ناشئين 2026 - 2027'
D = ('جدول مباريات نهائيات منطقة القاهرة لكرة السلة، دوري السوبر، مرحلة 18 سنة ناشئين، موسم 2026/2027: '
     'ثلاثة أيام (10 و12 و14 ديسمبر 2026) في صالة جامعة العاصمة (حلوان سابقاً)، 12 مباراة مقسمة على '
     'مجموعتي الترتيب من الأول إلى الرابع ومن الخامس إلى الثامن.')
IMG = 'cairo-u18b-super-finals-2026-og.jpg'
VENUE = 'صالة جامعة العاصمة - حلوان سابقاً'
TABLES = [('cairo-u18b-super-finals-2026-12-10.jpg', 'جدول الخميس 10 ديسمبر 2026'),
          ('cairo-u18b-super-finals-2026-12-12.jpg', 'جدول السبت 12 ديسمبر 2026'),
          ('cairo-u18b-super-finals-2026-12-14.jpg', 'جدول الاثنين 14 ديسمبر 2026')]
BAND_A = 'الترتيب من الأول إلى الرابع'
BAND_B = 'الترتيب من الخامس إلى الثامن'
SHOW = {'الاهلي': 'الأهلي', 'مصر للتامين': 'مصر للتأمين', 'وادي دجلة المعادي': 'دجلة المعادي'}
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MONTH = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
st = db.execute("select id from stages where tournament_id=9 and name_ar='نهائيات دوري السوبر'").fetchone()
SID = st['id']
rows = db.execute("""select m.id,m.match_date,m.match_time,m.group_id,g.name_ar band,
                            ta.name_ar a,tb.name_ar b,m.score_a,m.score_b,m.status
                     from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                     join groups g on g.id=m.group_id
                     where m.stage_id=? and m.status!='cancelled'
                     order by m.match_date,m.match_time""", (SID,)).fetchall()

def nm(x):
    return SHOW.get(x, x)

def ar_date(d):
    y, m, dd = d.split('-')
    x = datetime.date.fromisoformat(d)
    return '%s %d %s %s' % (WD[x.weekday()], int(dd), MONTH[int(m) - 1], y)

def hm(t):
    h, mi = t.split(':')
    h = int(h)
    ap = 'ص' if h < 12 else 'م'
    h12 = h - 12 if h > 12 else h
    return '%d:%s %s' % (h12, mi, ap)

TH = '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th>'
TD = '<td style="padding:6px;border-bottom:1px solid #eee">%s</td>'

def standings(band, teams):
    rec = {t: {'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0, 'pts': 0} for t in teams}
    for r in rows:
        if r['band'] != band or r['status'] != 'finished' or r['score_a'] is None:
            continue
        a, b = nm(r['a']), nm(r['b'])
        if a not in rec or b not in rec:
            continue
        for t, f, ag in ((a, 1, r['score_a']), (b, 0, r['score_b'])):
            rec[t]['p'] += 1
            rec[t]['w'] += f
            rec[t]['l'] += 1 - f
            rec[t]['pf'] += ag
            rec[t]['pa'] += r['score_b'] if f else r['score_a']
            rec[t]['pts'] += 2 if f else 1
    order = sorted(teams, key=lambda t: (-rec[t]['pts'], -(rec[t]['pf'] - rec[t]['pa']), -rec[t]['pf']))
    out = ['<table style="width:100%;border-collapse:collapse;margin:8px 0">',
           '<thead><tr>' + ''.join(TH % h for h in ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'نقاط')) + '</tr></thead><tbody>']
    for i, t in enumerate(order, 1):
        x = rec[t]
        out.append('<tr>' + TD % i + TD % E(t) + TD % x['p'] + TD % x['w'] + TD % x['l']
                   + TD % ('<b>%d</b>' % x['pts']) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)

def fixtures(day):
    out = ['<table style="width:100%;border-collapse:collapse;margin:8px 0">',
           '<thead><tr>' + ''.join(TH % h for h in ('الوقت', 'المباراة', 'المجموعة', 'الملعب')) + '</tr></thead><tbody>']
    for r in day:
        if r['status'] == 'finished' and r['score_a'] is not None:
            wa, wb = nm(r['a']), nm(r['b'])
            if r['score_b'] > r['score_a']:
                wa, wb = wb, wa
            sa, sb = max(r['score_a'], r['score_b']), min(r['score_a'], r['score_b'])
            match = ('<b>%s</b> <span dir="ltr" style="display:inline-block">%d - %d</span> <b>%s</b>'
                     % (E(wa), sa, sb, E(wb)))
        else:
            match = '%s × %s' % (E(nm(r['a'])), E(nm(r['b'])))
        out.append('<tr>' + TD % ('<span dir="ltr" style="display:inline-block">%s</span>' % E(hm(r['match_time'])))
                   + TD % match + TD % E(r['band']) + TD % E(VENUE) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)

days = {}
for r in rows:
    days.setdefault(r['match_date'], []).append(r)

imgs = ''.join(
    '<figure style="margin:0;flex:1 1 220px;max-width:300px"><img src="../img/%s" width="1080" height="1350" alt="%s" '
    'style="width:100%%;height:auto;border-radius:8px;border:1px solid #eee"><figcaption '
    'style="font-size:.85em;color:#555;margin-top:4px">%s (من جداول منطقة القاهرة)</figcaption></figure>' % (f, cap, cap)
    for f, cap in TABLES)

body = ('<p>نهائيات منطقة القاهرة لكرة السلة، نهائي دوري السوبر، مرحلة 18 سنة ناشئين، موسم 2026/2027، بتقام على ثلاثة أيام: '
        'الخميس 10 ديسمبر، والسبت 12 ديسمبر، والاثنين 14 ديسمبر 2026، على ' + E(VENUE) + '. '
        'كل يوم فيه أربع مباريات بنفس المواعيد: 2:00 م و4:00 م و6:00 م و8:00 م، والمباريات مقسومة على مجموعتي ترتيب '
        'زي ما جت في جداول المنطقة: الترتيب من الأول إلى الرابع، والترتيب من الخامس إلى الثامن.</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px;margin:10px 0">' + imgs + '</div>'
        '<h2>ترتيب المجموعة الأولى (من الأول إلى الرابع)</h2>'
        + standings(BAND_A, ['الأهلي', 'الجزيرة', 'المصرية للاتصالات', 'الزهور']) +
        '<h2>ترتيب المجموعة الثانية (من الخامس إلى الثامن)</h2>'
        + standings(BAND_B, ['الشمس', 'دجلة المعادي', 'بتروجيت', 'مصر للتأمين']))

for d in sorted(days):
    body += '<h2>%s</h2>' % E(ar_date(d)) + fixtures(days[d])

played = [r for r in rows if r['status'] == 'finished' and r['score_a'] is not None]
if played:
    note = ('اتلعبت %d مباراة في النهائيات لحد دلوقتي، والترتيب في الجدولين محسوب من نتائجها '
            '(فوز بنقطتين وخسارة بنقطة). باقي المباريات مواعيدها زي ما هي في الجداول فوق، '
            'وبنضيف نتيجتها هنا أول ما تُنشر.' % len(played))
else:
    note = ('الترتيب في الجدولين لسه على صفر لأن مفيش مباراة اتلعبت في النهائيات لحد دلوقتي. '
            'المواعيد والتقسيم مأخوذة من جداول رسمية لمنطقة القاهرة لكرة السلة (10 و12 و14 ديسمبر 2026)، '
            'وبنضيف النتائج هنا أول ما تُنشر.')
body += ('<p style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:8px;padding:10px 12px;line-height:1.9">'
         + note + '</p>'
         '<p style="font-size:.9em;color:#555">المصدر: جداول اتحاد كرة السلة – منطقة القاهرة</p>'
         '<p class="dt">إعداد: الحسين محمود محمد</p>')

today = datetime.date.today().isoformat()
kw = 'نهائيات منطقة القاهرة, ناشئين 18 سنة, دوري السوبر 2026/2027, كرة السلة المصرية, صالة جامعة العاصمة, جدول المباريات'
jl = json.dumps([{"@context": "https://schema.org", "@type": "WebPage", "name": T, "description": D, "url": U,
                  "inLanguage": "ar-EG", "dateModified": today,
                  "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": "https://egybasketball.com/"}}],
                ensure_ascii=False)
pg = mk(SLUG, T, D, '<div class="nw">%s</div>' % body, IMG, 1200, 630, kw, jl, today)
crumbs = ('<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← '
          '<a href="https://egybasketball.com/p/cairo.html">منطقة القاهرة</a> ← '
          '<a href="https://egybasketball.com/p/c-u18-boys.html">ناشئين 18 سنة</a> ← <span>نهائيات دوري السوبر</span></nav>')
pg = pg.replace("<h1 class='post-title entry-title'>", crumbs + "<h1 class='post-title entry-title'>", 1)
pg = re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)", lambda m: m.group(1) + E(H1) + m.group(3), pg, count=1, flags=re.S)
pg = re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>', '', pg).replace('<!--seo-custom-->', '')
pg = re.sub(r"<meta[^>]*(?:property=['\"]og:(?:title|description|type|url|locale)['\"]|name=['\"]twitter:(?:title|description)['\"]|name=['\"]description['\"])[^>]*>", '', pg)
tag = ('<!--seo-custom--><link data-seo="1" rel="canonical" href="%s"><meta data-seo="1" name="description" content="%s">'
       '<meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:description" content="%s">'
       '<meta data-seo="1" property="og:type" content="article"><meta data-seo="1" property="og:url" content="%s">'
       '<meta data-seo="1" property="og:locale" content="ar_EG">'
       '<meta data-seo="1" name="twitter:title" content="%s"><meta data-seo="1" name="twitter:description" content="%s">') % (
    U, E(D, True), E(T, True), E(D, True), U, E(T, True), E(D, True))
pg = pg.replace('</head>', tag + '</head>', 1)
open(ROOT + '/p/' + SLUG, 'w', encoding='utf8').write(pg)

MARK = '<!--CAIRO-U18B-SUPER-FINALS-->'
BLOCK = (MARK + '<div class="nw"><p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:8px;'
         'padding:10px 12px;line-height:1.9;font-size:15px"><b>نهائيات دوري السوبر ناشئين 18 سنة:</b> '
         '<a href="%s" style="color:#E8590C;font-weight:700">الجدول الكامل والمواعيد (10 و12 و14 ديسمبر)</a> — %s.</p></div>') % (SLUG, VENUE)
for rel in ('p/c-u18-boys.html', 'p/cairo.html', 'p/v-166.html'):
    p = ROOT + '/' + rel
    try:
        s = open(p, encoding='utf-8').read()
    except IOError:
        print(rel, 'MISSING')
        continue
    if MARK in s:
        s = re.sub(re.escape(MARK) + r'.*?</p></div>', lambda m: BLOCK, s, count=1, flags=re.S)
        print(rel, 'updated')
    else:
        m = re.search(r'</h1>', s)
        if not m:
            print(rel, 'NO H1, skipped')
            continue
        s = s[:m.end()] + BLOCK + s[m.end():]
        print(rel, 'inserted')
    open(p, 'w', encoding='utf-8').write(s)
print('page ok', len(pg), 'matches', len(rows))
