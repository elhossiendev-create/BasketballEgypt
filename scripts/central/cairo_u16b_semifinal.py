# -*- coding: utf-8 -*-
"""Cairo U16 boys: quarterfinal-of-the-second-round page -> 'الدور قبل النهائي'.

Builds p/c-u16b-semifinal.html and en/p/en-c-u16b-semifinal.html from the shells of
p/cairo-u18b-super-finals-2026.html and en/p/en-c-u16b-boys.html.

Only what the federation confirmed is written: the eight qualified teams, their
second-round group, and the points recorded so far. No fixtures, no dates.
"""
import os
import re
import sqlite3

ROOT = '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
AR_URL = 'https://egybasketball.com/p/c-u16b-semifinal.html'
EN_URL = 'https://egybasketball.com/en/p/en-c-u16b-semifinal.html'
AR_TITLE = 'الدور قبل النهائي — منطقة القاهرة ناشئين تحت 16 سنة 2026/2027 | Egy Basketball'
EN_TITLE = 'Cairo U16 Boys semifinal round 2026/27: the eight qualified teams | Egy Basketball'
AR_DESC = ('المتأهلون للدور قبل النهائي في بطولة منطقة القاهرة ناشئين تحت 16 سنة موسم 2026/2027: '
           'ثمانية فرق، مجموعاتهم ونقاطهم، وجدول الدور قبل النهائي لسه مش منشور.')
EN_DESC = ('Cairo U16 boys 2026/27: the eight teams qualified for the semifinal round, their second-round '
           'groups and points; the semifinal fixtures are not published yet.')

GROUPS = [
    ('أ', 'A', 267, 'g-267.html', [(101, 'الاهلي (أ)', 'Al Ahly (A)'),
                              (21, 'وادي دجلة المعادي', 'Wadi Degla Maadi')]),
    ('ب', 'B', 268, 'g-268.html', [(102, 'الجزيرة (أ)', 'Gezira (A)'),
                              (103, 'هليوبوليس (أ)', 'Heliopolis (A)')]),
    ('ج', 'C', 269, 'g-269.html', [(105, 'المصرية للاتصالات (أ)', 'Telecom Egypt (A)'),
                              (104, 'طلائع الجيش (أ)', "Tala'ea El Gaish (A)")]),
    ('د', 'D', 270, 'g-270.html', [(106, 'بتروجيت (أ)', 'Petrojet (A)'),
                              (107, 'الزهور (أ)', 'Zohour (A)')]),
]

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row


def table(group_id):
    rows = db.execute("""select m.team_a_id a,m.team_b_id b,m.score_a sa,m.score_b sb
      from matches m where m.stage_id=34 and m.group_id=?""", (group_id,)).fetchall()
    agg = {}
    for r in rows:
        for tid in (r['a'], r['b']):
            agg.setdefault(tid, {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0})
        if r['sa'] is None or r['sb'] is None:
            continue
        A, B = agg[r['a']], agg[r['b']]
        A['p'] += 1
        B['p'] += 1
        A['f'] += r['sa']
        A['a'] += r['sb']
        B['f'] += r['sb']
        B['a'] += r['sa']
        if r['sa'] > r['sb']:
            A['w'] += 1
            B['l'] += 1
        else:
            B['w'] += 1
            A['l'] += 1
    order = sorted(agg, key=lambda t: (-(agg[t]['w'] * 2 + agg[t]['l']), -(agg[t]['f'] - agg[t]['a'])))
    return agg, {t: i + 1 for i, t in enumerate(order)}


def team_page(tid, lang='ar'):
    slug = db.execute("select slug from teams where id=?", (tid,)).fetchone()[0]
    page = 't-%s.html' % slug
    if lang == 'en':
        return page if os.path.exists(os.path.join(ROOT, 'en/p', page)) else None
    return page


def block(lang, letter, gid, gpage, teams):
    letter_en = {'أ': 'A', 'ب': 'B', 'ج': 'C', 'د': 'D'}[letter]
    agg, place = table(gid)
    rows = ''
    for tid, ar, en in teams:
        s = agg.get(tid, {'p': 0, 'w': 0, 'l': 0})
        name = ar if lang == 'ar' else en
        pts = s['w'] * 2 + s['l']
        tp = team_page(tid, lang)
        cell = ('<a href="%s">%s</a>' % (tp, name)) if tp else name
        if lang == 'ar':
            cells = (place.get(tid, 0), cell, s['p'], s['w'], s['l'], pts)
        else:
            cells = (place.get(tid, 0), cell, s['p'], s['w'], s['l'], pts)
        rows += ('<tr><td style="border:1px solid #bbb;padding:6px">%d</td>'
                 '<td style="border:1px solid #bbb;padding:6px">%s</td>'
                 '<td style="border:1px solid #bbb;padding:6px">%d</td>'
                 '<td style="border:1px solid #bbb;padding:6px">%d</td>'
                 '<td style="border:1px solid #bbb;padding:6px">%d</td>'
                 '<td style="border:1px solid #bbb;padding:6px"><b>%d</b></td></tr>') % cells
    if lang == 'ar':
        head = ('<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">المركز</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">الفريق</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">لعب</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">فوز</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">خسارة</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">نقاط</th>')
        cap = 'المجموعة %s' % letter
        note = ' <a href="%s">(ترتيب المجموعة كامل)</a>' % gpage
    else:
        head = ('<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">Place</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">Team</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">P</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">W</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">L</th>'
                '<th style="border:1px solid #bbb;padding:6px;background:#1B2A41;color:#FFF4E8">Pts</th>')
        cap = 'Group %s' % letter_en
        note = ''
    direction = 'rtl' if lang == 'ar' else 'ltr'
    return ('<h3 style="margin:14px 0 6px">%s</h3><div class="tw"><table dir="%s" '
            'style="width:100%%;border-collapse:collapse;font-size:15px"><thead><tr>%s</tr></thead>'
            '<tbody>%s</tbody></table></div><p><small>%s</small></p>') % (cap + note, direction, head, rows, '')


def body(lang):
    blocks = ''.join(block(lang, g[0], g[2], g[3], g[4]) for g in GROUPS)
    if lang == 'ar':
        return ('<div class="nw" style="direction:rtl;text-align:right;line-height:1.9;font-size:17px">'
                '<p><b>ثمانية فرق وصلت للدور قبل النهائي</b> في بطولة منطقة القاهرة ناشئين تحت 16 سنة، '
                'موسم 2026/2027، بعد نهاية الدور الثاني. التأهل للأول والثاني من كل مجموعة من المجموعات الأربع، '
                'والتأكيد وصل من اتحاد كرة السلة بالقاهرة يوم الخميس 10 ديسمبر 2026.</p>'
                '<div class="bx" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;'
                'padding:10px 12px;margin:12px 0"><b>جدول الدور قبل النهائي لسه مش منشور من الاتحاد.</b> '
                'الصفحة هتتحدث بالمواعيد والصالات وأي ترتيب للمباريات أول ما ينشر. مفيش مباراة ولا موعد '
                'مكتوب هنا بالتخمين.</div>'
                '<h2>المتأهلون ونقاطهم</h2>'
                '<p>كل فريق مكتوب معاه مجموعته في الدور الثاني ومركزه ونقاطه المسجلة لحد دلوقتي.</p>'
                '%s'
                '<div class="bx" style="background:#fff;border:1px solid #E8590C;border-radius:10px;'
                'padding:10px 12px;margin:12px 0"><b>ملاحظة على الأرقام:</b> النقاط دي محسوبة على 16 ماتش '
                'مسجلين في الدور الثاني (8 يوم 7 ديسمبر و8 يوم 9 ديسمبر). جولة السبت 5 ديسمبر (8 مباريات) '
                'نتيجتها مش متاحة عندنا لسه ومش محسوبة في الجدول، فترتيب <b>المجموعة أ</b> مش نهائي في '
                'السجلات، والمتأهلين فيها مؤكدين من الاتحاد.</div>'
                '<p><small>مصدر التأهل: تأكيد اتحاد كرة السلة بالقاهرة للأول والثاني من كل مجموعة '
                '(10 ديسمبر 2026).</small></p>'
                '<p>روابط: <a href="c-u16-boys.html">صفحة البطولة</a> | <a href="st-34.html">مرحلة الدور الثاني</a> | '
                '<a href="g-267.html">المجموعة أ</a> | <a href="g-268.html">المجموعة ب</a> | '
                '<a href="g-269.html">المجموعة ج</a> | <a href="g-270.html">المجموعة د</a></p>'
                '</div>') % blocks
    return ('<div class="nw" style="line-height:1.9;font-size:17px">'
            '<p><b>Eight teams have reached the semifinal round</b> of the Cairo U16 boys championship '
            '2026/27 after the second round. The top two of each of the four groups qualify; the '
            'qualifiers were confirmed by the Cairo Basketball Federation on Thursday 10 December 2026.</p>'
            '<div class="bx" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;'
            'padding:10px 12px;margin:12px 0"><b>The semifinal schedule is not published by the '
            'federation yet.</b> This page will carry the fixtures, halls and order as soon as it is out. '
            'No match or date here is guessed.</div>'
            '<h2>The qualified teams and their points</h2>'
            '<p>Each team is listed with its second-round group, its place and the points recorded so far.</p>'
            '%s'
            '<div class="bx" style="background:#fff;border:1px solid #E8590C;border-radius:10px;'
            'padding:10px 12px;margin:12px 0"><b>About the numbers:</b> the points cover the 16 recorded '
            'second-round games (8 on 7 December and 8 on 9 December). The eight matches of Saturday '
            '5 December have no result on record yet and are not counted, so <b>group A</b> is not final in '
            'the records; its qualifiers are confirmed by the federation.</div>'
            '<p><small>Qualification source: Cairo Basketball Federation confirmation of the top two in '
            'each group (10 December 2026).</small></p>'
            '<p>Links: <a href="en-c-u16-boys.html">tournament page</a> | '
            '<a href="en-s-cairo-u16.html">Cairo U16</a></p>'
            '</div>') % blocks


def share_block(lang, url, title):
    from urllib.parse import quote
    u = quote(url, safe='/')
    ttl = quote(title, safe='')
    if lang == 'ar':
        labels = ('📲 واتساب', 'فيسبوك', 'إكس', 'تيليجرام', '🔗 نسخ الرابط', '✓ تم النسخ')
    else:
        labels = ('📲 WhatsApp', 'Facebook', 'X', 'Telegram', '🔗 Copy link', '✓ Copied')
    rel = 'noopener' if lang == 'ar' else 'noopener nofollow'
    return ('<div class="nsh"><a class="wa" target="_blank" rel="%s" href="https://wa.me/?text=%s%%0A%s">%s</a>'
            '<a class="wa" target="_blank" rel="%s" href="https://www.facebook.com/sharer/sharer.php?u=%s">%s</a>'
            '<a class="wa" target="_blank" rel="%s" href="https://twitter.com/intent/tweet?text=%s&amp;url=%s">%s</a>'
            '<a class="wa" target="_blank" rel="%s" href="https://t.me/share/url?url=%s&amp;text=%s">%s</a>'
            '<button type="button" class="cp" data-u="%s" data-t="%s" data-l="%s" data-ok="%s">%s</button></div>') % (
        rel, ttl, u, labels[0], rel, u, labels[1], rel, ttl, u, labels[2], rel, u, ttl, labels[3],
        url, title.replace('"', '&quot;'), labels[4], labels[5], labels[4])


def finalize(html, lang, url, title, desc, partner):
    from urllib.parse import quote
    # one clean breadcrumb, no inherited structured data
    if lang == 'ar':
        crumbs = [('الرئيسية', 'https://egybasketball.com/'),
                  ('منطقة القاهرة', 'https://egybasketball.com/p/cairo.html'),
                  ('ناشئين 16 سنة', 'https://egybasketball.com/p/c-u16-boys.html'),
                  ('الدور قبل النهائي', url)]
    else:
        crumbs = [('Home', 'https://egybasketball.com/en/'),
                  ('Cairo', 'https://egybasketball.com/en/p/en-cairo.html'),
                  ('U16 boys', 'https://egybasketball.com/en/p/en-c-u16-boys.html'),
                  ('Semifinal round', url)]
    ld = '{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[%s]}' % ','.join(
        '{"@type":"ListItem","position":%d,"name":"%s","item":"%s"}' % (i + 1, n, u)
        for i, (n, u) in enumerate(crumbs))
    html = re.sub(r"<script type=['\"]application/ld\+json['\"]>.*?</script>", '', html, flags=re.S)
    html = html.replace('</head>', "<script type='application/ld+json'>%s</script>\n</head>" % ld)
    # title + descriptions
    html = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, html, count=1)
    for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        html = re.sub(r'<meta[^>]*%s[^>]*content="[^"]*"[^>]*>' % re.escape(attr),
                      lambda m: m.group(0).replace(re.search(r'content="([^"]*)"', m.group(0)).group(1), desc), html)
    for attr in ('property="og:title"', 'name="twitter:title"'):
        html = re.sub(r'<meta[^>]*%s[^>]*content="[^"]*"[^>]*>' % re.escape(attr),
                      lambda m: m.group(0).replace(re.search(r'content="([^"]*)"', m.group(0)).group(1), title), html)
    html = re.sub(r'<link[^>]*rel="canonical"[^>]*>', '<link data-seo="1" rel="canonical" href="%s">' % url, html, count=1)
    html = re.sub(r'<meta[^>]*property="og:url"[^>]*>', '<meta data-seo="1" property="og:url" content="%s">' % url, html, count=1)
    # hreflang trio
    ar_url, en_url = ('https://egybasketball.com/p/c-u16b-semifinal.html',
                      'https://egybasketball.com/en/p/en-c-u16b-semifinal.html')
    html = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*/>\s*', '', html)
    trio = ('<link rel="alternate" hreflang="ar" href="%s"/>\n<link rel="alternate" hreflang="en" href="%s"/>\n'
            '<link rel="alternate" hreflang="x-default" href="%s"/>\n</head>') % (ar_url, en_url, ar_url)
    html = html.replace('</head>', trio, 1)
    # og/twitter image back to the site default (the shell carried the U18 finals poster)
    img = 'https://egybasketball.com/img/og-default-ar.jpg' if lang == 'ar' else 'https://egybasketball.com/img/og-default.jpg'
    html = re.sub(r'<meta[^>]*property="og:image"[^>]*>', "<meta content='%s' property='og:image'/>" % img, html, count=1)
    html = re.sub(r'<meta[^>]*name="twitter:image"[^>]*>', "<meta content='%s' name='twitter:image'/>" % img, html, count=1)
    # share block
    sb = share_block(lang, url, title)
    html = re.sub(r'<div class="nsh">.*?</div>', sb, html, count=1, flags=re.S)
    return html


def build(lang):
    if lang == 'ar':
        shell_path = os.path.join(ROOT, 'p/cairo-u18b-super-finals-2026.html')
        out = os.path.join(ROOT, 'p/c-u16b-semifinal.html')
        crumbs = ('<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a>'
                  ' ← <a href="https://egybasketball.com/p/cairo.html">منطقة القاهرة</a> ← '
                  '<a href="https://egybasketball.com/p/c-u16-boys.html">ناشئين 16 سنة</a> ← <span>الدور قبل النهائي</span></nav>'
                  '<h1 class="post-title entry-title">الدور قبل النهائي — منطقة القاهرة ناشئين تحت 16 سنة 2026/2027</h1>')
        url, title, desc = AR_URL, AR_TITLE, AR_DESC
    else:
        shell_path = os.path.join(ROOT, 'en/p/en-c-u16-boys.html')
        out = os.path.join(ROOT, 'en/p/en-c-u16b-semifinal.html')
        crumbs = ('<h1 class="pt" style="font-size:26px;line-height:1.4;margin:12px 0 6px">'
                  'Cairo U16 boys semifinal round 2026/27: the eight qualified teams</h1>')
        url, title, desc = EN_URL, EN_TITLE, EN_DESC
    t = open(shell_path, encoding='utf-8').read()
    article = t.find('<article')
    h1 = t.find('<h1', article)
    m = re.search(r"<div[^>]*class=['\"][^'\"]*post-body[^'\"]*['\"][^>]*>", t[h1:h1 + 8000])
    content_start = h1 + m.end()
    share_start = t.find('<!--SHR-->', content_start)
    if share_start < 0:
        share_start = t.rfind('<div class="nsh">', content_start, t.find('post-bottom'))
    crumb_start = t.find('<nav class="crumbs"', article) if lang == 'ar' else h1
    html = t[:crumb_start] + crumbs + t[content_start:content_start] + body(lang) + t[share_start:]
    html = finalize(html, lang, url, title, desc, None)
    open(out, 'w', encoding='utf-8').write(html)
    print('wrote', out, len(html))


def link_pages():
    jobs = [('p/c-u16-boys.html', '<a href="c-u16b-semifinal.html" style="display:inline-block;background:#E8590C;'
                                 'color:#fff;padding:8px 14px;border-radius:8px;font-weight:800;text-decoration:none">'
                                 'المتأهلون للدور قبل النهائي — الثمانية فرق</a>',
             'c-u16b-semifinal.html'),
            ('en/p/en-c-u16-boys.html', '<a href="en-c-u16b-semifinal.html" style="display:inline-block;background:#E8590C;'
                                        'color:#fff;padding:8px 14px;border-radius:8px;font-weight:800;text-decoration:none">'
                                        'Semifinal round: the eight qualified teams</a>',
             'en-c-u16b-semifinal.html')]
    for rel, link, key in jobs:
        path = os.path.join(ROOT, rel)
        t = open(path, encoding='utf-8').read()
        if key in t:
            print('link already on', rel)
            continue
        m = re.search(r"<div class='post-body entry-content float-container'[^>]*>", t)
        if not m:
            print('BODY MARKER MISSING', rel)
            continue
        t = t[:m.end()] + '<p style="margin:8px 0">' + link + '</p>' + t[m.end():]
        open(path, 'w', encoding='utf-8').write(t)
        print('linked from', rel)


build('ar')
build('en')
link_pages()
