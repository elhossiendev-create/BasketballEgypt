# -*- coding: utf-8 -*-
"""Cairo region U16 girls — الدور الثاني fixtures of Tuesday 08/12/2026, from the two official
Cairo zone posters (four groups, two matches each). Page + link blocks. Idempotent.
Usage: cairo_u16g_round2_2026_12_08.py ROOT
"""
import sys, re, html, json, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
sys.argv = [sys.argv[0], ROOT]
src = open('/tmp/central/news_pages.py', encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E = html.escape

SLUG = 'cairo-u16g-round2-2026-12-08.html'
U = 'https://egybasketball.com/p/' + SLUG
T = 'ناشئات 16 سنة القاهرة — الدور الثاني: مباريات الثلاثاء 8 ديسمبر 2026'
H1 = 'منطقة القاهرة ناشئات تحت 16 سنة — الدور الثاني — مباريات الثلاثاء 8 ديسمبر 2026'
D = ('مباريات ناشئات تحت 16 سنة بمنطقة القاهرة في الدور الثاني، الثلاثاء 8 ديسمبر 2026: '
     '8 مباريات على أربع مجموعات (أ، ب، ج، د) بمواعيد 06:00 و07:30، مع الملاعب زي ما جت في بوستر المنطقة.')
IMG = 'cairo-u16g-round2-2026-12-08-og.jpg'
POSTERS = [('cairo-u16g-round2-2026-12-08-p1.jpg', 'بوستر مباريات الثلاثاء 8 ديسمبر 2026 — الجزء الأول'),
           ('cairo-u16g-round2-2026-12-08-p2.jpg', 'بوستر مباريات الثلاثاء 8 ديسمبر 2026 — الجزء الثاني')]

GROUPS = [
    ('المجموعة أ', [('06:00', 'النصر (أ)', 'الجزيرة (ب)', 'هليوبوليس'),
                    ('07:30', 'هليوبوليس (أ)', 'الجزيرة (أ)', 'هليوبوليس')]),
    ('المجموعة ب', [('06:00', 'وادي دجلة', 'القاهرة الجديدة (أ)', 'دجلة المعادي'),
                    ('07:30', 'الزهور (أ)', 'الشمس (أ)', 'دجلة المعادي')]),
    ('المجموعة ج', [('06:00', 'مصر للبترول', 'م.ش.التجمع الاول (أ)', 'مصر للبترول'),
                    ('07:30', 'الاهلي (أ)', 'السكة الحديد أ', 'مصر للبترول')]),
    ('المجموعة د', [('06:00', 'الشمس (ب)', 'الزهور (ب)', 'الشمس'),
                    ('07:30', 'مدينة نصر', 'مصر للتامين', 'الشمس')]),
]

TH = '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th>'
TD = '<td style="padding:6px;border-bottom:1px solid #eee">%s</td>'


def table(rows):
    out = ['<table style="width:100%;border-collapse:collapse;margin:8px 0">',
           '<thead><tr>' + ''.join(TH % h for h in ('الوقت', 'المباراة', 'الملعب')) + '</tr></thead><tbody>']
    for t, a, b, v in rows:
        out.append('<tr>' + '<td style="padding:6px;border-bottom:1px solid #eee"><span dir="ltr" style="display:inline-block">%s</span></td>' % E(t) +
                   TD % E('%s × %s' % (a, b)) + TD % E(v) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


body = ('<p>الدور الثاني لناشئات تحت 16 سنة بمنطقة القاهرة، الثلاثاء 8 ديسمبر 2026: 8 مباريات على أربع مجموعات، '
        'مباراتين في كل مجموعة، بمواعيد 06:00 و07:30. المواعيد والمجموعات والملاعب كلها من بوسترات منطقة القاهرة لكرة السلة.</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px;margin:10px 0">%s</div>' % ''.join(
            '<figure style="margin:0;flex:1 1 220px;max-width:320px"><img src="../img/%s" width="959" height="1198" alt="%s" style="width:100%%;height:auto;border-radius:8px;border:1px solid #eee">'
            '<figcaption style="font-size:.85em;color:#555;margin-top:4px">%s (بوستر رسمي من منطقة القاهرة)</figcaption></figure>' % (f, cap, cap)
            for f, cap in POSTERS) +
        ''.join('<h2>%s</h2>%s' % (E(g), table(rows)) for g, rows in GROUPS) +
        '<p style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:8px;padding:10px 12px;line-height:1.9">'
        'مفيش نتائج لسه في الدور الثاني النهارده، وأول ما تظهر النتائج بنضيفها في صفحة ناشئات 16 سنة. '
        'أسماء الفرق مكتوبة هنا زي ما هي في قاعدة بيانات الموقع (بالفرق بين (أ) و(ب))، والبوستر بيكتب بعضها من غير اللاحقة.</p>'
        '<p><a href="c-u16-girls.html">كل مباريات وترتيب منطقة القاهرة ناشئات تحت 16 سنة</a></p>'
        '<p class="dt">إعداد: الحسين محمود محمد</p>'
        '<p class="src">المصدر: بوسترات مباريات منطقة القاهرة لكرة السلة (CAIRO BASKETBALL ZONE) — ناشئات 16 سنة، الدور الثاني، الثلاثاء 08 ديسمبر 2026.</p>')

today = datetime.date.today().isoformat()
kw = 'ناشئات 16 سنة, منطقة القاهرة, الدور الثاني, مباريات 8 ديسمبر 2026, كرة السلة المصرية, جدول المباريات'
jl = json.dumps([{"@context": "https://schema.org", "@type": "WebPage", "name": T, "description": D, "url": U,
                  "inLanguage": "ar-EG", "dateModified": today,
                  "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": "https://egybasketball.com/"}}], ensure_ascii=False)
pg = mk(SLUG, T, D, '<div class="nw">%s</div>' % body, IMG, 1200, 630, kw, jl, today)
crumbs = ('<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← '
          '<a href="https://egybasketball.com/p/cairo.html">منطقة القاهرة</a> ← '
          '<a href="https://egybasketball.com/p/c-u16-girls.html">ناشئات 16 سنة</a> ← <span>الدور الثاني — 8 ديسمبر</span></nav>')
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

MARK = '<!--CAIRO-U16G-R2-DEC08-->'
BLOCK = (MARK + '<div class="nw"><p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:8px;'
         'padding:10px 12px;line-height:1.9;font-size:15px"><b>مباريات ناشئات 16 سنة النهارده (الثلاثاء 8 ديسمبر 2026):</b> '
         '<a href="%s" style="color:#E8590C;font-weight:700">8 مباريات في الدور الثاني بأربع مجموعات — المواعيد والملاعب</a>.</p></div>') % SLUG
for rel in ('p/c-u16-girls.html', 'p/matches.html', 'p/cairo.html'):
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
