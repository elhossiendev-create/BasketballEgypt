#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scoreboard video page (owner request 2026-12-07).
Writes p/v-scoreboard.html from scratch: video/v-scoreboard mp4 + poster + og card.
Usage: v_scoreboard.py [ROOT]

RULE (owner, 2026-12-07): video pages carry no technical spec lines in the visible text.
No resolution (1080x1920), no file format (mp4), no player wording, no duration in the caption.
The reader wants the video and what it says, not how it is encoded. The guard below fails the
build if such a line creeps back in."""
import html, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
SITE = 'https://egybasketball.com'
SLUG = 'v-scoreboard'
URL = SITE + '/p/' + SLUG + '.html'
MP4 = '/video/scoreboard-v4c-2026-12-07.mp4'
POSTER = '/img/scoreboard-v4c-poster.jpg'
OG = '/img/scoreboard-v4c-og.jpg'

TITLE = 'بلاش تبص للسكور بورد كل دقيقة — فيديو | Egy Basketball'
H1 = 'بلاش تبص للسكور بورد كل دقيقة'
DESC = 'فيديو قصير بصوت الحسين محمود محمد عن السكور بورد: اللي بيبص على اللوحة كل دقيقة بينسى يلعب، والنتيجة بتتطور مع المجهود من الملعب.'
PUB = '2026-12-07'

CSS = '''
:root{--or:#E8590C;--nv:#1B2A41;--cr:#FFF4E8}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#FAF6F1;color:#1B2A41;line-height:1.9;direction:rtl}
.topbar{background:var(--nv);padding:10px 18px;display:flex;justify-content:space-between;align-items:center}
.topbar a{color:#fff;text-decoration:none;font-weight:700}
.topbar .brand{color:var(--or);font-size:20px}
.hero{background:linear-gradient(135deg,var(--or) 0%,#C2410C 45%,var(--nv) 100%);color:#fff;padding:38px 18px 40px;text-align:center}
.hero .ribbon{display:inline-block;background:rgba(255,255,255,.16);border:1.5px solid rgba(255,255,255,.55);border-radius:999px;padding:4px 18px;font-size:14px;margin-bottom:14px}
.hero h1{font-size:27px;line-height:1.5;max-width:820px;margin:0 auto 10px}
.hero p{max-width:720px;margin:0 auto;font-size:16px;color:#FFE8D6}
.wrap{max-width:900px;margin:0 auto;padding:26px 16px 56px}
.art p{font-size:17px;margin:14px 0}
.art h2{font-size:21px;color:var(--or);margin:26px 0 8px}
.vidfig{margin:16px 0 10px;text-align:center}
.vidfig video{width:100%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41}
.vidfig figcaption{font-size:13px;color:#8A6A4F;margin-top:8px}
.refbox{background:var(--cr);border:2px solid var(--or);border-radius:16px;padding:16px 20px;margin:26px 0}
.refbox a{color:var(--or);font-weight:700;text-decoration:none;display:block;padding:3px 0}
.foot{background:var(--nv);color:#FFE8D6;text-align:center;padding:18px;font-size:14px}
.foot a{color:var(--or);font-weight:700}
.crumbs{font-size:14px;color:#8A6A4F;margin-bottom:10px}
.crumbs a{color:var(--or);text-decoration:none}
@media(max-width:520px){.hero h1{font-size:22px}.art p{font-size:16px}}
'''

NAV = ('<nav dir="rtl" style="background:#1B2A41;padding:8px 10px;text-align:center;font-size:14px;font-weight:700;line-height:2">'
       '<div style="direction:rtl">'
       + ''.join('<a href="/%s" style="color:#fff;text-decoration:none;margin:0 8px;display:inline-block;padding:2px 4px">%s</a>' % (h, t)
                 for h, t in [('', 'الرئيسية'), ('p/news.html', 'الأخبار'), ('p/matches.html', 'المباريات'),
                              ('p/results.html', 'النتائج'), ('p/standings.html', 'الترتيب'), ('p/teams.html', 'الفرق'),
                              ('p/clubs.html', 'الأندية'), ('p/tournaments.html', 'البطولات')])
       + '</div></nav>')

VIDEO_JL = {
    "@context": "https://schema.org", "@type": "VideoObject",
    "name": H1, "description": DESC,
    "thumbnailUrl": SITE + POSTER,
    "uploadDate": PUB,
    "duration": "PT17S",
    "contentUrl": SITE + MP4,
    "width": 1080, "height": 1920,
    "inLanguage": "ar",
    "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE},
}
PAGE_JL = {
    "@context": "https://schema.org", "@type": "WebPage",
    "name": H1, "description": DESC, "url": URL, "inLanguage": "ar",
    "isPartOf": {"@type": "WebSite", "name": "Egy Basketball", "url": SITE},
}
CRUMB_JL = {
    "@context": "https://schema.org", "@type": "BreadcrumbList",
    "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": H1},
    ],
}

def esc(s):
    return html.escape(s, quote=False)

head = ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>' + esc(TITLE) + '</title>\n'
        '<meta name="description" content="' + html.escape(DESC) + '">\n'
        '<link rel="canonical" href="' + URL + '">\n'
        '<meta name="robots" content="index,follow,max-image-preview:large">\n'
        '<meta property="og:title" content="' + html.escape(TITLE) + '">\n'
        '<meta property="og:description" content="' + html.escape(DESC) + '">\n'
        '<meta property="og:type" content="video.other">\n'
        '<meta property="og:url" content="' + URL + '">\n'
        '<meta property="og:locale" content="ar_EG">\n'
        '<meta property="og:image" content="' + SITE + OG + '">\n'
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
        '<meta property="og:video" content="' + SITE + MP4 + '">\n'
        '<meta property="og:video:width" content="1080"><meta property="og:video:height" content="1920">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="' + html.escape(TITLE) + '">\n'
        '<meta name="twitter:description" content="' + html.escape(DESC) + '">\n'
        '<meta name="twitter:image" content="' + SITE + OG + '">\n'
        + ''.join('<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + '</script>\n'
                  for j in (VIDEO_JL, PAGE_JL, CRUMB_JL))
        + '<style>' + CSS + '</style>\n</head>\n<body>\n')

body = (NAV + '\n'
        '<div class="topbar"><a class="brand" href="' + SITE + '">إيجي باسكتبول</a>'
        '<a href="/p/matches.html">المباريات</a></div>\n'
        '<div class="hero"><div class="ribbon">فيديو · 7 ديسمبر 2026</div>'
        '<h1>' + esc(H1) + '</h1>'
        '<p>فيديو قصير بصوت الحسين محمود محمد</p></div>\n'
        '<div class="wrap"><div class="art">'
        '<nav class="crumbs" aria-label="مسار التنقل"><a href="' + SITE + '/">الرئيسية</a> ← <span>' + esc(H1) + '</span></nav>'
        '<figure class="vidfig">'
        '<video controls playsinline preload="metadata" poster="' + POSTER + '">'
        '<source src="' + MP4 + '" type="video/mp4">'
        'متصفحك لا يدعم تشغيل الفيديو. <a href="' + MP4 + '">تحميل الفيديو</a></video>'
        '<figcaption>فيديو: بلاش تبص للسكور بورد كل دقيقة</figcaption></figure>'
        '<p>اللي بيبص على السكور بورد كل دقيقة بينسى يلعب. اللوحة بتتحرك طول الماتش، لكن اللي بيصنع النتيجة هو المجهود اللي في الملعب.</p>'
        '<h2>تكملة على الموقع</h2>'
        '<div class="refbox">'
        '<a href="/p/matches.html">مباريات اليوم ومواعيد الماتشات</a>'
        '<a href="/p/results.html">النتائج المسجلة لكل البطولات</a>'
        '<a href="/p/standings.html">جداول الترتيب</a>'
        '</div></div></div>\n'
        '<div class="foot">فيديو على <a href="' + SITE + '">Egy Basketball</a> · كل أخبار كرة السلة المصرية</div>\n'
        '</body>\n</html>\n')


FORBIDDEN = ['بجودة', 'صيغة', 'المشغل', 'mp4', '1080×', '1920×']

def assert_no_spec_lines(page_html):
    """Owner rule: no technical spec prose on video pages (see module docstring)."""
    import re
    clean = re.sub(r'<script.*?</script>', ' ', page_html, flags=re.S)
    clean = re.sub(r'<style.*?</style>', ' ', clean, flags=re.S)
    text = re.sub(r'<[^>]+>', ' ', clean)
    bad = [w for w in FORBIDDEN if w in text]
    if bad:
        raise SystemExit('refusing to write: technical spec wording in visible text: %s' % ', '.join(bad))

out = os.path.join(ROOT, 'p', SLUG + '.html')
page = head + body
assert_no_spec_lines(page)
with open(out, 'w', encoding='utf-8') as f:
    f.write(page)
print('wrote', out, os.path.getsize(out), 'bytes')
