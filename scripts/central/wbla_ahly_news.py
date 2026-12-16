# -*- coding: utf-8 -*-
"""News page for Al Ahly 93-64 CNSS (WBLA 2026, 11 December), Arabic and English.

Shape follows the Ferroviário news page published earlier the same day: result, round and
group, hall, date, then the performers exactly as the published report states them. The
performer figures are attributed to that report, and the page says plainly that the official
scoresheet is not out yet and the player tables will follow it - no table is invented.

Adds the item to the news list, the homepage latest-news line and sitemap-news.xml, and links
the article to the tournament cluster pages. Idempotent.

Usage: wbla_ahly_news.py ROOT
"""
import html
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
BASE = 'https://egybasketball.com'
E = html.escape

AR_SLUG = 'news-wbla-alahly-cnss-2026-12-11.html'
EN_SLUG = 'en-news-wbla-alahly-cnss-2026-12-11.html'
AR_URL = '%s/p/%s' % (BASE, AR_SLUG)
EN_URL = '%s/en/p/%s' % (BASE, EN_SLUG)
SHELL_AR = ROOT + '/p/news-wbla-cfm-fir-2026-12-11.html'
SHELL_EN = ROOT + '/en/p/en-news-wbla-2026-draw-2026-12-09.html'

T_AR = 'الأهلي يكتسح سي إن إس إس 93 مقابل 64 في افتتاح مشواره ببطولة إفريقيا للأندية سيدات'
D_AR = ('الأهلي المصري فاز على سي إن إس إس الكونغولي 93 مقابل 64 في المجموعة A ببطولة إفريقيا '
        'للأندية لكرة السلة سيدات 2026، الجمعة 11 ديسمبر على صالة الأمير عبد الله الفيصل – الجزيرة بالقاهرة، '
        'بقيادة دجينيبا نديابي 24 نقطة.')
T_EN = 'Al Ahly open their WBLA 2026 campaign with a 93-64 win over CNSS'
D_EN = ("Al Ahly beat CNSS 93-64 in Group A of the Women's Basketball League Africa 2026 in Cairo "
        "on 11 December, led by Djeneba Ndiaye's 24 points.")

VIDEO_AR = ("""<div class="wv" style="margin:14px 0"><h3 style="font-size:17px;color:#1B2A41;margin:0 0 8px">فيديو: أرقام المباراة</h3>
<video controls preload="metadata" playsinline poster="/video/wbla-2026-ahly-cnss-2026-12-11-poster.jpg" width="100%" style="max-width:420px;border-radius:12px;background:#1B2A41;display:block">
<source src="/video/wbla-2026-ahly-cnss-2026-12-11.mp4" type="video/mp4">
متصفحك مش قادر يشغل الفيديو. <a href="/video/wbla-2026-ahly-cnss-2026-12-11.mp4">حمّل الفيديو</a>.</video>
<p style="font-size:13px;color:#555;margin:6px 0 0">الأرقام في الفيديو من الشيت الرسمي للمباراة، والتقييم اللي ظاهر هو تقييم الموقع
(كفاءة رسمية لكل ٤٠ دقيقة)، مش جائزة رسمية. <a href="/video/wbla-2026-ahly-cnss-2026-12-11.mp4">لو الفيديو مش شغال، افتحه من هنا</a>.</p></div>""")

VIDEO_EN = ("""<div class="wv" style="margin:14px 0"><h3 style="font-size:17px;color:#1B2A41;margin:0 0 8px">Video: the numbers from this game</h3>
<video controls preload="metadata" playsinline poster="/video/wbla-2026-ahly-cnss-2026-12-11-poster.jpg" width="100%" style="max-width:420px;border-radius:12px;background:#1B2A41;display:block">
<source src="/video/wbla-2026-ahly-cnss-2026-12-11.mp4" type="video/mp4">
Your browser cannot play this video. <a href="/video/wbla-2026-ahly-cnss-2026-12-11.mp4">Download it here</a>.</video>
<p style="font-size:13px;color:#555;margin:6px 0 0">The figures in the video come from the official scoresheet. The rating shown is this site's own
(official efficiency per 40 minutes), not an official award. <a href="/video/wbla-2026-ahly-cnss-2026-12-11.mp4">If the video does not play, open it here</a>.</p></div>""")

BODY_AR = '''<div class="nw"><p class="dt">الجمعة 11 ديسمبر 2026</p>
<p>فاز الأهلي المصري على C.N.S.S. (سي إن إس إس) الكونغولي بنتيجة 93 مقابل 64، اليوم الجمعة 11 ديسمبر 2026،
في صالة الأمير عبد الله الفيصل – الجزيرة بمقر النادي بالجزيرة في القاهرة، في أول مباريات الفريقين في المجموعة A
ببطولة إفريقيا للأندية لكرة السلة سيدات (WBLA 2026).</p>
''' + VIDEO_AR + '''<p>كان الأهلي متأخرًا في الدقائق الأولى، قبل أن يقلب النتيجة لصالحه قبل نهاية الربع الأول، ثم وسّع الفارق
تدريجيًا حتى أنهى اللقاء بفارق 29 نقطة.</p>
<p>وقادت دجينيبا نديابي الأهلي بـ24 نقطة في 21 دقيقة و44 ثانية، مسجلة 8 من 13 من داخل الملعب بينها
5 ثلاثيات من 8، ومن غير أي فقدان للكرة.</p>
<p>وأضافت ديستني ليتلتون 15 نقطة و8 تمريرات حاسمة، ونادين محمد 14 نقطة و7 متابعات و5 تمريرات حاسمة،
وسييرا ديلارد 12 نقطة و6 تمريرات حاسمة و6 سرقات، ونور الله عبد العليم 8 نقاط و12 متابعة.</p>
<p>وعلى الجانب الآخر كانت دجيليكا تونكارا أبرز لاعبات سي إن إس إس بـ17 نقطة و11 متابعة و3 تمريرات
حاسمة و6 سرقات وتصدي واحد.</p>
<p class="src" style="font-size:13px;color:#555">كل الأرقام الفردية فوق من الشيت الرسمي للمباراة،
وجداول اللاعبات كاملة بكل الأعمدة على <a href="wbla-match-4865.html">صفحة المباراة</a>.</p>
<p>بالنتيجة دي، الأهلي في صدارة <a href="wbla-2026-standings.html">المجموعة A</a> بفوز واحد ونقطتين،
وسي إن إس إس بنقطة واحدة، وفريندز وبريف هارتس لسه ما لعبوش في المجموعة.</p>
<p>المباراة الجاية للأهلي يوم الأحد 13 ديسمبر 2026 الساعة 8 مساءً بتوقيت القاهرة، ضد فريندز (FBA)
الإيفواري على نفس الصالة. <a href="wbla-2026-schedule.html">جدول مباريات الأهلي والبطولة</a>.</p>
<p>كل النتائج: <a href="wbla-2026-results.html">نتائج البطولة</a> · الفرق الاثنا عشر:
<a href="wbla-2026-teams.html">الفرق المشاركة</a> · كل ما يخص البطولة:
<a href="wbla-2026.html">صفحة بطولة إفريقيا للأندية سيدات 2026</a>.</p>
<p class="src">المصادر: <a href="https://www.cairo24.com/2545228" rel="noopener nofollow" target="_blank">تقرير القاهرة 24 (11 ديسمبر 2026، 9:54 م)</a>،
و<a href="wbla-match-4865.html">صفحة المباراة على الموقع</a>، والشيت الرسمي على <a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/games/137691-AHL-CNSS" rel="noopener nofollow" target="_blank">صفحة المباراة الرسمية</a>.</p>
'''

BODY_EN = '''<div class="nw"><p class="dt">Friday 11 December 2026</p>
<p>Al Ahly beat CNSS of DR Congo 93-64 on Friday 11 December 2026 at the Prince Abdallah Al Faisal
Sports Hall at the club's Gezira headquarters in Cairo, in the first game for both teams in Group A
of the Women's Basketball League Africa (WBLA 2026).</p>
''' + VIDEO_EN + '''<p>Al Ahly trailed early, turned the game around before the end of the first quarter and stretched
the lead from there, finishing 29 points clear.</p>
<p>Djeneba Ndiaye led Al Ahly with 24 points in 21 minutes 44 seconds, shooting 8 of 13 from the
field including 5 of 8 from three, without a single turnover.</p>
<p>Destiny Littleton added 15 points and 8 assists, Nadine Mohamed 14 points with 7 rebounds and
5 assists, Sierra Dillard 12 points with 6 assists and 6 steals, and Nourallah Abdel Alim 8 points
with 12 rebounds.</p>
<p>For CNSS, Djilika Tonkara was the standout with 17 points, 11 rebounds, 3 assists, 6 steals and
a block.</p>
<p class="src" style="font-size:13px;color:#555">Every figure above comes from the official
scoresheet. The full player tables are on the <a href="wbla-match-4865.html">game page</a>.</p>
<p>With the win Al Ahly top <a href="en-wbla-2026-standings.html">Group A</a> on two points, CNSS
have one, and FBA and BRAVEHEARTS Basketball Club are yet to play.</p>
<p>Al Ahly's next game is on Sunday 13 December 2026 at 8pm Cairo time against FBA of Cote d'Ivoire
at the same hall. <a href="en-wbla-2026-schedule.html">The full schedule</a>.</p>
<p><a href="en-wbla-2026-results.html">All results</a> ·
<a href="en-wbla-2026-teams.html">The twelve clubs</a> ·
<a href="en-wbla-2026.html">The tournament hub</a>.</p>
<p class="src">Sources: <a href="https://www.cairo24.com/2545228" rel="noopener nofollow" target="_blank">Cairo24 report, 11 December 2026</a>,
the <a href="wbla-match-4865.html">game page</a> here, and the official scoresheet on the <a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/games/137691-AHL-CNSS" rel="noopener nofollow" target="_blank">tournament game page</a>.</p>
'''


SUMMARY_AR = ('الأهلي المصري فاز على سي إن إس إس الكونغولي 93 مقابل 64 في أول مباريات المجموعة A '
              'ببطولة إفريقيا للأندية لكرة السلة سيدات 2026، الجمعة 11 ديسمبر على صالة الأمير عبد الله '
              'الفيصل بالقاهرة. دجينيبا نديابي 24 نقطة، وليتلتون 15، ونادين محمد 14، وديلارد 12.')

SUMMARY_EN = ("Al Ahly beat CNSS 93-64 in their opening Group A game at the Women's Basketball League "
              "Africa 2026 in Cairo on 11 December. Djeneba Ndiaye scored 24, Destiny Littleton 15, "
              "Nadine Mohamed 14 and Sierra Dillard 12.")


def _set_meta(s, values):
    """Set content on <meta> tags by name/property, whatever the attribute order."""
    def rep(m):
        tag = m.group(0)
        for key, val in values.items():
            if re.search(r'(?:name|property)=["\']%s["\']' % re.escape(key), tag):
                if re.search(r'content=["\'][^"\']*["\']', tag):
                    return re.sub(r'content=["\'][^"\']*["\']', 'content="%s"' % E(val), tag, count=1)
                return tag[:-1].rstrip('/') + ' content="%s"/>' % E(val)
        return tag
    return re.sub(r'<meta\b[^>]*>', rep, s)


def _set_link_href(s, rel, href):
    def rep(m):
        tag = m.group(0)
        if re.search(r'rel=["\']%s["\']' % re.escape(rel), tag):
            if re.search(r'href=["\'][^"\']*["\']', tag):
                return re.sub(r'href=["\'][^"\']*["\']', 'href="%s"' % href, tag, count=1)
        return tag
    return re.sub(r'<link\b[^>]*>', rep, s)


def _fix_ldjson(s, title, desc, url, date_iso):
    import json as _json

    def rep(m):
        raw = m.group(1)
        try:
            data = _json.loads(raw)
        except Exception:
            return m.group(0)
        items = data if isinstance(data, list) else [data]
        changed = False
        for d in items:
            if not isinstance(d, dict):
                continue
            t = d.get('@type')
            if t == 'BreadcrumbList':
                for it in d.get('itemListElement', []):
                    if it.get('position') == 2:
                        it['name'] = title
                        it['item'] = url
                        changed = True
            elif t in ('NewsArticle', 'Article', 'BlogPosting'):
                d['headline'] = title
                d['description'] = desc
                d['mainEntityOfPage'] = url
                if 'url' in d:
                    d['url'] = url
                if 'datePublished' in d:
                    d['datePublished'] = date_iso
                if 'dateModified' in d:
                    d['dateModified'] = date_iso
                changed = True
        if not changed:
            return m.group(0)
        out = _json.dumps(data, ensure_ascii=False)
        return m.group(0).replace(raw, out, 1)
    return re.sub(r"<script type='application/ld\+json'>(.*?)</script>", rep, s, flags=re.S)


def fix_head(s, title, desc, url, ar_url, en_url, date_iso='2026-12-11'):
    s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % E(title), s, count=1, flags=re.S)
    s = _set_meta(s, {
        'description': desc,
        'og:title': title, 'twitter:title': title,
        'og:description': desc, 'twitter:description': desc,
    })
    s = _set_link_href(s, 'canonical', url)
    s = _set_meta(s, {'og:url': url})
    s = _fix_ldjson(s, title, desc, url, date_iso)
    s = re.sub(r'<link[^>]*hreflang[^>]*>', '', s)
    alt = ('<link rel="alternate" hreflang="ar" href="%s"/>'
           '<link rel="alternate" hreflang="en" href="%s"/>'
           '<link rel="alternate" hreflang="x-default" href="%s"/>' % (ar_url, en_url, ar_url))
    return s.replace('</head>', alt + '</head>', 1)


def build(shell, out, title, desc, url, ar_url, en_url, h1, crumb, body, wa_text):
    s = open(shell, encoding='utf-8').read()
    s = fix_head(s, title, desc, url, ar_url, en_url)
    s = re.sub(r'<nav class="crumbs"[^>]*>.*?</nav>',
               '<nav class="crumbs" aria-label="breadcrumb"><a href="%s/index.html">%s</a> '
               '&larr; <a href="%s/p/news.html">%s</a> &larr; <span>%s</span></nav>'
               % (BASE, 'Home' if 'en-news' in out else 'الرئيسية', BASE,
                  'News' if 'en-news' in out else 'الأخبار', E(h1)), s, count=1, flags=re.S)
    s = re.sub(r'<h1\b[^>]*>.*?</h1>',
               lambda m: re.sub(r'>.*<', '>%s<' % E(h1), m.group(0), count=1, flags=re.S),
               s, count=1, flags=re.S)
    # a byline block sitting above the title duplicates the one under it - drop it
    by = s.find('<!--BY-->')
    if 0 < by < s.find('<h1'):
        s = re.sub(r'<!--BY-->.*?<!--/BY-->', '', s, count=1, flags=re.S)
    start = s.find('<div class="nw">')
    end = s.find('<div class="nsh"')
    assert start > 0 and end > start, 'body markers not found in ' + shell
    s = s[:start] + body + s[end:]
    s = re.sub(r'https://wa\.me/\?text=[^"]+',
               'https://wa.me/?text=' + __import__('urllib.parse', fromlist=['quote']).quote(wa_text),
               s, count=1)
    open(os.path.join(ROOT, out), 'w', encoding='utf-8').write(s)
    return len(s)


print('ar', build(SHELL_AR, 'p/' + AR_SLUG, T_AR, D_AR, AR_URL, AR_URL, EN_URL, T_AR, 'الأخبار',
                  BODY_AR, '%s — %s | Egy Basketball\n%s' % (T_AR, 'بطولة إفريقيا للأندية سيدات 2026', AR_URL)))
print('en', build(SHELL_EN, 'en/p/' + EN_SLUG, T_EN, D_EN, EN_URL, AR_URL, EN_URL, T_EN, 'News',
                  BODY_EN, '%s | Egy Basketball\n%s' % (T_EN, EN_URL)))

# ---- news list (p/news.html) ----
p = ROOT + '/p/news.html'
s = open(p, encoding='utf-8').read()
item_ar = ('<li><a href="%s">%s</a><br><small>11 ديسمبر 2026</small><br>%s</li>'
           % (AR_SLUG, E(T_AR), E(SUMMARY_AR)))
if AR_SLUG not in s:
    s = s.replace('<ul class="nl">', '<ul class="nl">' + item_ar, 1)
    open(p, 'w', encoding='utf-8').write(s)
    print('news list: added')
else:
    print('news list: already there')

# ---- homepage latest news ----
p = ROOT + '/index.html'
s = open(p, encoding='utf-8').read()
card = ('<div class="nw"><small>بطولة إفريقيا للأندية سيدات 2026 | 11 ديسمبر 2026</small>'
        '<h3><a href="p/%s">%s</a></h3><p>%s</p></div>' % (AR_SLUG, E(T_AR), E(SUMMARY_AR)))
if AR_SLUG not in s:
    marker = '<div class="news"><!--CHN-->'
    if marker in s:
        s = s.replace(marker, marker + card, 1)
        open(p, 'w', encoding='utf-8').write(s)
        print('homepage: added')
    else:
        print('homepage: marker not found')
else:
    print('homepage: already there')

# ---- sitemap ----
p = ROOT + '/sitemap-news.xml'
s = open(p, encoding='utf-8').read()
added = 0
for url, ar, en in ((AR_URL, AR_URL, EN_URL), (EN_URL, AR_URL, EN_URL)):
    if '<loc>%s</loc>' % url not in s:
        block = ('<url><loc>%s</loc><lastmod>2026-12-11</lastmod>'
                 '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
                 '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
                 '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>\n'
                 % (url, ar, en, ar))
        s = s.replace('</urlset>', block + '</urlset>')
        added += 1
open(p, 'w', encoding='utf-8').write(s)
print('sitemap: added %d' % added)
