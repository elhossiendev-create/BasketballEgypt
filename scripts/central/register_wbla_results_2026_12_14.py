# -*- coding: utf-8 -*-
"""Register the 14 December WBLA results article across the site:
news indexes, WBLA hubs, homepages and the news sitemap."""
import re
from urllib.parse import quote

AR_SLUG = 'news-wbla-results-2026-12-14'
EN_SLUG = 'en-news-wbla-results-2026-12-14'
AR_URL = 'https://egybasketball.com/p/%s.html' % AR_SLUG
EN_URL = 'https://egybasketball.com/en/p/%s.html' % EN_SLUG

AR_TITLE = 'WBLA 2026: الأهلي 85-68 إف بي إيه وبريميرو دي أجوستو 58-65 إم إف إم كوينز'
AR_DESC = ('نتائج بطولة إفريقيا للأندية لكرة السلة سيدات 2026 في القاهرة: الأهلي كسب إف بي إيه 85 مقابل 68 '
           'في المجموعة الأولى، وإم إف إم كوينز كسب بريميرو دي أجوستو 65 مقابل 58 في المجموعة الثالثة.')
EN_TITLE = 'WBLA 2026: Al Ahly 85-68 FBA and MFM Queens 65-58 Primeiro de Agosto'
EN_DESC = ('WBLA 2026 results in Cairo: Al Ahly beat FBA 85-68 in Group A on 13 December and MFM Queens beat '
           'Primeiro de Agosto 65-58 in Group C on 14 December.')


def share_links(title, url, lang):
    t = quote(title + ' | Egy Basketball\n' + url, safe='')
    u = quote(url, safe='')
    if lang == 'ar':
        wa, fb, x, tg = '📲 واتساب', 'فيسبوك', 'إكس', 'تيليجرام'
    else:
        wa, fb, x, tg = '📲 WhatsApp', 'Facebook', 'X', 'Telegram'
    return ('<div class="nsh">'
            '<a class="wa" target="_blank" rel="noopener" href="https://wa.me/?text=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=%s&amp;url=%s">%s</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://t.me/share/url?url=%s&amp;text=%s">%s</a>'
            '</div>') % (t, wa, u, fb, t, u, x, u, t, tg)


# 1. Arabic news index
p = 'p/news.html'
s = open(p, encoding='utf8').read()
marker = '<div class="nw"><ul class="nl">'
assert s.count(marker) == 1, s.count(marker)
item = ('<li><a href="%s.html">%s</a><br><small>14 ديسمبر 2026</small><br>%s%s</li>'
        % (AR_SLUG, AR_TITLE, AR_DESC, share_links(AR_TITLE, AR_URL, 'ar')))
s = s.replace(marker, marker + item, 1)
open(p, 'w', encoding='utf8').write(s)
print('news index AR ok')

# 2. English news index
p = 'en/p/news.html'
s = open(p, encoding='utf8').read()
marker = '<ul class="nl">'
assert s.count(marker) == 1
item = ('<li><a href="%s.html">%s</a><br><small>14 December 2026</small><br>%s</li>'
        % (EN_SLUG, EN_TITLE, EN_DESC))
s = s.replace(marker, marker + item, 1)
open(p, 'w', encoding='utf8').write(s)
print('news index EN ok')

# 3. sitemap-news.xml
p = 'sitemap-news.xml'
s = open(p, encoding='utf8').read()
alt = ('<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
       '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
       '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>') % (AR_URL, EN_URL, AR_URL)
new = ('<url><loc>%s</loc><lastmod>2026-12-14</lastmod>%s</url>'
       '<url><loc>%s</loc><lastmod>2026-12-14</lastmod>%s</url>') % (AR_URL, alt, EN_URL, alt)
i = s.find('<urlset')
j = s.find('>', i) + 1
s = s[:j] + new + s[j:]
open(p, 'w', encoding='utf8').write(s)
print('sitemap ok')

# 4. Arabic WBLA hub news list
p = 'p/wbla-2026.html'
s = open(p, encoding='utf8').read()
marker = '<h2>آخر أخبار البطولة</h2><ul>'
assert s.count(marker) == 1
item = ('<li><a href="%s.html" style="color:#E8590C;font-weight:700">%s</a><br><small>2026-12-14</small></li>'
        % (AR_SLUG, AR_TITLE))
s = s.replace(marker, marker + item, 1)
open(p, 'w', encoding='utf8').write(s)
print('hub AR ok')

# 5. English WBLA hub news list
p = 'en/p/en-wbla-2026.html'
s = open(p, encoding='utf8').read()
marker = '<div class="wb-news">'
assert s.count(marker) == 1
item = ('<a href="%s.html"><span class="wb-nt">%s</span><span class="wb-nd">14 December 2026</span></a>'
        % (EN_SLUG, EN_TITLE))
s = s.replace(marker, marker + item, 1)
open(p, 'w', encoding='utf8').write(s)
print('hub EN ok')

# 6. Arabic homepage latest news
p = 'index.html'
s = open(p, encoding='utf8').read()
marker = '<h2 class="sec">آخر الأخبار</h2><div class="news"><!--CHN-->'
assert s.count(marker) == 1, s.count(marker)
card = ('<div class="nw"><small>بطولة إفريقيا للأندية سيدات 2026 | الاثنين 14 ديسمبر 2026</small>'
        '<h3><a href="p/%s.html">%s</a></h3><p>%s</p>%s</div>'
        % (AR_SLUG, AR_TITLE, AR_DESC, share_links(AR_TITLE, AR_URL, 'ar')))
s = s.replace(marker, marker + card, 1)
open(p, 'w', encoding='utf8').write(s)
print('home AR ok')

# 7. English homepage latest news
p = 'en/index.html'
s = open(p, encoding='utf8').read()
marker = '<h2 class="sec">Latest news</h2><div class="news">'
assert s.count(marker) == 1
card = ('<div class="nw"><small>WBLA 2026 | Monday 14 December 2026</small>'
        '<h3><a href="p/%s.html">%s</a></h3><p>%s</p></div>' % (EN_SLUG, EN_TITLE, EN_DESC))
s = s.replace(marker, marker + card, 1)
open(p, 'w', encoding='utf8').write(s)
print('home EN ok')
