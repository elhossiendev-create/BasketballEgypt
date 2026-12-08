# -*- coding: utf-8 -*-
"""Cairo region U18 girls Super League finals (2026/2027): fixtures page from the three EBF posters.
Two tables (ranking band 1-4 and 5-8), three days, venue line. Idempotent.
Usage: cairo_u18g_super_finals.py ROOT
"""
import sys, re, html, json, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
sys.argv = [sys.argv[0], ROOT]
src = open('/tmp/central/news_pages.py', encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E = html.escape

SLUG = 'cairo-u18g-super-finals-2026.html'
U = 'https://egybasketball.com/p/' + SLUG
T = 'نهائيات منطقة القاهرة ناشئات 18 سنة — دوري السوبر 2026/2027: الجدول والمواعيد'
H1 = 'نهائيات منطقة القاهرة لكرة السلة — نهائي دوري السوبر — مرحلة 18 سنة ناشئات 2026 - 2027'
D = ('جدول مباريات نهائيات منطقة القاهرة لكرة السلة، دوري السوبر، مرحلة 18 سنة ناشئات، موسم 2026/2027: '
     'ثلاثة أيام (9 و11 و13 ديسمبر 2026) في صالة جامعة العاصمة (حلوان سابقاً)، مقسمة على مجموعتي الترتيب من الأول إلى الرابع ومن الخامس إلى الثامن.')
IMG = 'cairo-u18g-super-finals-2026-og.jpg'
POSTERS = [('cairo-u18g-super-finals-2026-12-09.jpg', 'بوستر الأربعاء 9 ديسمبر 2026'),
           ('cairo-u18g-super-finals-2026-12-11.jpg', 'بوستر الجمعة 11 ديسمبر 2026'),
           ('cairo-u18g-super-finals-2026-12-13.jpg', 'بوستر الأحد 13 ديسمبر 2026')]
VENUE = 'صالة جامعة العاصمة - حلوان سابقاً'

BAND_A = 'الترتيب من الأول الي الرابع'
BAND_B = 'الترتيب من الخامس الي الثامن'
# (day label, date, time, team1, team2)
A = [('الأربعاء', '9 ديسمبر 2026', '6:00 PM', 'الأهلي', 'هليوبوليس'),
     ('الأربعاء', '9 ديسمبر 2026', '8:00 PM', 'الجزيرة', 'مصر للبترول'),
     ('الجمعة', '11 ديسمبر 2026', '6:00 PM', 'الأهلي', 'مصر للبترول'),
     ('الجمعة', '11 ديسمبر 2026', '8:00 PM', 'هليوبوليس', 'الجزيرة'),
     ('الأحد', '13 ديسمبر 2026', '6:00 PM', 'مصر للبترول', 'هليوبوليس'),
     ('الأحد', '13 ديسمبر 2026', '8:00 PM', 'الأهلي', 'الجزيرة')]
B = [('الأربعاء', '9 ديسمبر 2026', '2:00 PM', 'مدينة نصر', 'الزهور'),
     ('الأربعاء', '9 ديسمبر 2026', '4:00 PM', 'مصر للتأمين', 'الشمس'),
     ('الجمعة', '11 ديسمبر 2026', '2:00 PM', 'مدينة نصر', 'الشمس'),
     ('الجمعة', '11 ديسمبر 2026', '4:00 PM', 'الزهور', 'مصر للتأمين'),
     ('الأحد', '13 ديسمبر 2026', '2:00 PM', 'الشمس', 'الزهور'),
     ('الأحد', '13 ديسمبر 2026', '4:00 PM', 'مدينة نصر', 'مصر للتأمين')]

TH = ('<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th>')


def table(rows):
    out = ['<table style="width:100%;border-collapse:collapse;margin:8px 0">',
           '<thead><tr>' + ''.join(TH % h for h in ('اليوم', 'التاريخ', 'الوقت', 'المباراة', 'الملعب')) + '</tr></thead><tbody>']
    for d, dt, t, a, b in rows:
        out.append('<tr>' + ''.join('<td style="padding:6px;border-bottom:1px solid #eee">%s</td>' % E(v)
                                    for v in (d, dt)) +
                   '<td style="padding:6px;border-bottom:1px solid #eee"><span dir="ltr" style="display:inline-block">%s</span></td>' % E(t) +
                   ''.join('<td style="padding:6px;border-bottom:1px solid #eee">%s</td>' % E(v)
                           for v in ('%s × %s' % (a, b), VENUE)) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


body = ('<p>نهائيات منطقة القاهرة لكرة السلة، نهائي دوري السوبر، مرحلة 18 سنة ناشئات، موسم 2026/2027، بتقام على ثلاثة أيام: '
        'الأربعاء 9 ديسمبر، والجمعة 11 ديسمبر، والأحد 13 ديسمبر 2026، على ' + E(VENUE) + '. '
        'كل يوم فيه أربع مباريات بنفس المواعيد: 2:00 PM و4:00 PM و6:00 PM و8:00 PM، والمباريات مقسومة على مجموعتي ترتيب زي ما جت في بوسترات المنطقة.</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px;margin:10px 0">%s</div>' % ''.join('<figure style="margin:0;flex:1 1 220px;max-width:300px"><img src="../img/%s" width="864" height="1080" alt="%s" style="width:100%%;height:auto;border-radius:8px;border:1px solid #eee">''<figcaption style="font-size:.85em;color:#555;margin-top:4px">%s (بوستر رسمي من منطقة القاهرة)</figcaption></figure>' % (f, cap, cap) for f, cap in POSTERS) +
        '<h2>مباريات الترتيب من الأول الي الرابع</h2>' + table(A) +
        '<p style="font-size:.9em;color:#555">الفرق: الأهلي، الجزيرة، هليوبوليس، مصر للبترول.</p>'
        '<h2>مباريات الترتيب من الخامس الي الثامن</h2>' + table(B) +
        '<p style="font-size:.9em;color:#555">الفرق: مدينة نصر، الزهور، مصر للتأمين، الشمس.</p>'
        '<p style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:8px;padding:10px 12px;line-height:1.9">'
        'المواعيد والتقسيم مأخوذة من بوسترات رسمية لمنطقة القاهرة لكرة السلة (9 و11 و13 ديسمبر 2026). '
        'مفيش نتائج ولا ترتيب نهائي لسه، وبنضيفهم هنا أول ما يُنشروا.</p>'
        '<p class="dt">إعداد: الحسين محمود محمد</p>'
        '<p class="src">المصدر: بوسترات نهائيات منطقة القاهرة — دوري السوبر مرحلة 18 سنة ناشئات 2026/2027 (الاتحاد المصري لكرة السلة، منطقة القاهرة).</p>')

today = datetime.date.today().isoformat()
kw = 'نهائيات منطقة القاهرة, ناشئات 18 سنة, دوري السوبر 2026/2027, كرة السلة المصرية, صالة جامعة العاصمة, جدول المباريات'
jl = json.dumps([{"@context": "https://schema.org", "@type": "WebPage", "name": T, "description": D, "url": U,
                  "inLanguage": "ar-EG", "dateModified": today,
                  "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": "https://egybasketball.com/"}}], ensure_ascii=False)
pg = mk(SLUG, T, D, '<div class="nw">%s</div>' % body, IMG, 1200, 630, kw, jl, today)
crumbs = ('<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← '
          '<a href="https://egybasketball.com/p/cairo.html">منطقة القاهرة</a> ← '
          '<a href="https://egybasketball.com/p/c-u18-girls.html">ناشئات 18 سنة</a> ← <span>نهائيات دوري السوبر</span></nav>')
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

MARK = '<!--CAIRO-U18G-SUPER-FINALS-->'
BLOCK = (MARK + '<div class="nw"><p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:8px;'
         'padding:10px 12px;line-height:1.9;font-size:15px"><b>نهائيات دوري السوبر ناشئات 18 سنة:</b> '
         '<a href="%s" style="color:#E8590C;font-weight:700">الجدول الكامل والمواعيد (9 و11 و13 ديسمبر)</a> — %s.</p></div>') % (SLUG, VENUE)
for rel in ('p/matches.html', 'p/c-u18-girls.html', 'p/cairo.html'):
    p = ROOT + '/' + rel
    s = open(p, encoding='utf-8').read()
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
print('page ok', len(pg))
