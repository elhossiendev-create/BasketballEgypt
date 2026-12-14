# -*- coding: utf-8 -*-
"""SEO for the Zamalek Super Cup champion article (AR p/news-zamalek-super-cup-champion-2026-12-14.html
and EN en/p/en-news-zamalek-super-cup-champion-2026-12-14.html): keyword title/description,
og/twitter, NewsArticle JSON-LD and the ar/en hreflang pair. Idempotent. Usage: ROOT"""
import html, json, re, sys

R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'
AR = R + '/p/news-zamalek-super-cup-champion-2026-12-14.html'
EN = R + '/en/p/en-news-zamalek-super-cup-champion-2026-12-14.html'
AR_URL = SITE + '/p/news-zamalek-super-cup-champion-2026-12-14.html'
EN_URL = SITE + '/en/p/en-news-zamalek-super-cup-champion-2026-12-14.html'
OG = SITE + '/img/zamalek-super-cup-champion-2026-12-14-og.jpg'
IMG = SITE + '/img/zamalek-super-cup-champion-2026-12-14.jpg'

AR_T = 'فوز الزمالك وخسارة الأهلي 100-76: الزمالك بطل كأس السوبر المصري لكرة السلة 2026/2027 | Egy Basketball'
AR_D = ('فوز الزمالك وخسارة الأهلي 100-76: الزمالك بطل كأس السوبر المصري لكرة السلة لموسم 2026/2027. '
        'الفوز بالسوبر للزمالك، ونتيجة مباراة الأهلي والزمالك 100-76 يوم 14 ديسمبر 2026، مع تفصيل الأرباع وأفضل المسجلين والمواجهات السابقة.')
AR_K = ('الفوز بالسوبر, فوز الزمالك وخسارة الأهلي, الزمالك بطل السوبر, كأس السوبر المصري لكرة السلة, الأهلي والزمالك, 100-76, نتيجة مباراة الأهلي والزمالك 100-76, '
        'الزمالك 100 الأهلي 76, الزمالك بطل كأس السوبر, أحمد سامي, بيير جاكسون, كرة السلة المصرية, '
        'Egyptian Basketball Super Cup, Zamalek 100 Al Ahly 76')
EN_T = 'Zamalek beat Al Ahly 100-76: Zamalek win the Egyptian Basketball Super Cup 2026/2027 | Egy Basketball'
EN_D = ('Zamalek win and Al Ahly lose 100-76: Zamalek are the Egyptian Basketball Super Cup 2026/2027 champions. '
        'Winning the Super Cup for Zamalek, and the Al Ahly vs Zamalek result 100-76 on 14 December 2026, with quarter scores, top scorers and previous meetings.')
EN_K = ('winning the Super Cup, Zamalek win Al Ahly lose, Zamalek Super Cup champions, Egyptian Basketball Super Cup, Al Ahly vs Zamalek, 100-76, '
        'Al Ahly Zamalek result, Zamalek 100 Al Ahly 76, Egyptian basketball, Ahmed Sami, Pierre Jackson')


def ld(title, desc, lang, url):
    return json.dumps({
        "@context": "https://schema.org", "@type": "NewsArticle",
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "headline": title[:110], "description": desc,
        "image": [OG, IMG],
        "datePublished": "2026-12-14T21:00:00+02:00",
        "dateModified": "2026-12-14T21:00:00+02:00",
        "inLanguage": lang,
        "articleSection": "كأس السوبر" if lang == "ar" else "Super Cup",
        "author": {"@type": "Person", "name": "Elhossien Mohamed"},
        "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/",
                      "logo": {"@type": "ImageObject", "url": SITE + "/img/logo-b-64.png"}},
    }, ensure_ascii=False)


def set_meta(s, name, value, prop=False):
    attr = 'property' if prop else 'name'
    pat = re.compile(r'<meta[^>]*%s=["\']%s["\'][^>]*>' % (attr, re.escape(name)))
    tag = '<meta %s="%s" content="%s">' % (attr, name, html.escape(value, quote=True))
    if pat.search(s):
        return pat.sub(lambda m: tag, s)
    return s.replace('</head>', tag + '</head>', 1)


def patch(path, title, desc, kw, lang, url):
    s = open(path, encoding='utf8').read()
    s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % html.escape(title, quote=False), s, count=1, flags=re.S)
    for n, v in (('description', desc), ('keywords', kw)):
        s = set_meta(s, n, v)
    for n, v in (('og:title', title), ('og:description', desc), ('twitter:title', title),
                 ('twitter:description', desc), ('og:image', OG), ('twitter:image', OG)):
        s = set_meta(s, n, v, prop=(n.startswith('og:') or n.startswith('twitter:image')))
    # NewsArticle JSON-LD: replace every existing NewsArticle block, then keep exactly one
    block = '<script type="application/ld+json">%s</script>' % ld(title, desc, lang, url)
    pat = re.compile(r'<script type="application/ld\+json">(?:(?!</script>).)*?"NewsArticle"(?:(?!</script>).)*?</script>', re.S)
    found = len(pat.findall(s))
    if found:
        s = pat.sub(lambda m: block, s)
        # drop the duplicates this created, keeping the first
        first = s.find(block)
        head, tail = s[:first + len(block)], s[first + len(block):]
        tail = tail.replace(block, '')
        s = head + tail
    else:
        s = s.replace('</head>', block + '</head>', 1)
    # visible subtitle under the H1 (replaced in place when it already exists)
    sub = ('<p data-sub="zsc" style="margin:6px 0 12px;font-size:15px;font-weight:800;color:#1B2A41;line-height:1.7">%s</p>'
           % ('الفوز بالسوبر للزمالك <bdi>100-76</bdi>' if lang == 'ar'
              else 'Winning the Super Cup for Zamalek <bdi>100-76</bdi>'))
    if '<p data-sub="zsc"' in s:
        s = re.sub(r'<p data-sub="zsc".*?</p>', lambda m: sub, s, count=1, flags=re.S)
    else:
        s = re.sub(r"(<h1[^>]*post-title[^>]*>.*?</h1>)", lambda m: m.group(1) + sub, s, count=1, flags=re.S)
    # hreflang pair
    pair = ('<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'
            '<link rel="alternate" hreflang="x-default" href="%s"/>' % (AR_URL, EN_URL, AR_URL))
    s = re.sub(r'<link rel="alternate" hreflang="ar"[^>]*>|<link rel="alternate" hreflang="en"[^>]*>'
               r'|<link rel="alternate" hreflang="x-default"[^>]*>', '', s)
    s = s.replace('</head>', pair + '</head>', 1)
    open(path, 'w', encoding='utf8').write(s)


patch(AR, AR_T, AR_D, AR_K, 'ar', AR_URL)
patch(EN, EN_T, EN_D, EN_K, 'en', EN_URL)
print('seo written: AR + EN')
