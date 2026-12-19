#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build English twins for Arabic news articles from data/en-twins/*.json.

Each JSON file describes one article:
  slug        AR page slug (p/<slug>.html)
  pub         publication date, YYYY-MM-DD
  en_title    English headline (also the EN page <h1>)
  en_desc     English meta description
  blocks      list of English HTML blocks (the article body, without byline/h1)
  image       optional {"src": "../img/x.jpg", "w": 720, "h": 920, "alt": "..."}
  source      optional English source line

The EN page is cloned from the EN text-article shell, the AR page gets the hreflang pair, and
both URLs are added to sitemap-news.xml with alternates. Idempotent: re-running replaces the
EN page and never duplicates sitemap entries.
Usage: en_twin_news.py [ROOT] [slug ...]
"""
import html, json, os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import news_signature as _sig

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'
SHELL = ROOT + '/en/p/en-news-ahly-cairo-u14g-champion-2026-12-07.html'
SHELL_EN_URL = SITE + '/en/p/en-news-ahly-cairo-u14g-champion-2026-12-07.html'
SHELL_AR_URL = SITE + '/p/news-ahly-cairo-u14g-champion-2026-12-07.html'
SHELL_TITLE = 'Al Ahly win the Cairo Region U14 girls basketball championship'
SHELL_DESC = ('Al Ahly are crowned Cairo Region U14 girls basketball champions after beating Gezira 82-69 '
              'in the final match of the round-robin at the Cairo Stadium.')
BY_EN = 'Prepared by: Elhossien Mohamed'
MAIL = 'info@egybasketball.com'


def hreflang(ar_url, en_url):
    return ('<link rel="alternate" hreflang="ar" href="%s">'
            '<link rel="alternate" hreflang="en" href="%s">'
            '<link rel="alternate" hreflang="x-default" href="%s">' % (ar_url, en_url, ar_url))


def en_body(d):
    out = ['<h1 class="post-title entry-title" style="display:block!important;float:none;clear:both;'
           'width:100%;font-size:1.5em;line-height:1.4;margin:8px 0 14px;color:#1B2A41">'
           + html.escape(d['en_title']) + '</h1>']
    out.append('<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">%s</p>' % BY_EN)
    out.append('<p class="byc" style="margin:0 0 10px;font-size:13px;color:#6b7280">Contact: '
               '<a href="mailto:%s" style="color:#E8590C;text-decoration:none;font-weight:700">%s</a></p>'
               % (MAIL, MAIL))
    out.append('<div class="nw">')
    im = d.get('image')
    if im:
        src = im['src'].replace('../img/', '../../img/')
        out.append('<img src="%s" width="%d" height="%d" alt="%s">'
                   % (src, im.get('w', 720), im.get('h', 920), html.escape(im['alt'])))
    out.extend(d['blocks'])
    if d.get('source'):
        out.append('<p class="src">%s</p>' % d['source'])
    out.append('<p class="stlink">All news: <a href="news.html">news page</a> · '
               '<a href="../../p/%s.html">%s (Arabic)</a></p>' % (d['slug'], html.escape(d['en_title'])))
    out.append('</div>')
    return ''.join(out)


def build_en(d):
    ar_url = SITE + '/p/%s.html' % d['slug']
    en_url = SITE + '/en/p/en-news-%s.html' % d['slug'].replace('news-', '', 1)
    s = open(SHELL, encoding='utf8').read()
    i = s.find("<div class='post-body")
    j = s.find("<div class='post-bottom'")
    if i < 0 or j < 0:
        raise SystemExit('shell markers missing')
    head = s[:i]
    head = head.replace(SHELL_TITLE, html.escape(d['en_title']))
    head = head.replace(SHELL_DESC, html.escape(d['en_desc'], quote=False))
    head = head.replace(SHELL_EN_URL, en_url).replace(SHELL_AR_URL, ar_url)
    head = re.sub(r'<link rel="alternate"[^>]*>', '', head)
    head = re.sub(r'<script type="application/ld\+json">(?:(?!</script>).)*?</script>', '', head, flags=re.S)
    jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                     "mainEntityOfPage": {"@type": "WebPage", "@id": en_url},
                     "headline": d['en_title'][:110], "description": d['en_desc'],
                     "datePublished": d['pub'] + "T21:00:00+02:00",
                     "dateModified": d['pub'] + "T21:00:00+02:00", "inLanguage": "en",
                     "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                     "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}},
                    ensure_ascii=False)
    head = head.replace('</head>', hreflang(ar_url, en_url) +
                        '<script type="application/ld+json">%s</script></head>' % jl, 1)
    page = head + "<div class='post-body entry-content float-container'>" + en_body(d) + s[j:]
    page = page.replace(SHELL_TITLE, d['en_title'])
    img = (d.get('image') or {}).get('src')
    if img:
        rel = re.sub(r'^(\.\./)+', '', img.strip())
        cand = ROOT + '/img/' + rel.split('/')[-1].rsplit('.', 1)[0] + '-og.jpg'
        if os.path.exists(cand):
            rel = 'img/' + os.path.basename(cand)
        og = SITE + '/' + rel
        # rewrite the whole tag: attribute order (content first or last) varies per shell
        def _og(m):
            tag = m.group(0)
            if re.search(r'content=["\'][^"\']*["\']', tag):
                return re.sub(r'content=["\'][^"\']*["\']', 'content="%s"' % og, tag, count=1)
            return tag
        page = re.sub(r'<meta[^>]*(?:property=["\']og:image["\']|name=["\']twitter:image["\'])[^>]*>', _og, page)

    # shell leftovers must not survive anywhere on the page
    for bad in (SHELL_TITLE, 'news-ahly-cairo-u14g-champion', '82-69'):
        if bad in page:
            raise SystemExit('shell leftover %r in %s' % (bad, d['slug']))
    return en_url, page


def main():
    only = set(sys.argv[2:])
    files = sorted(glob.glob(ROOT + '/data/en-twins/*.json'))
    if only:
        files = [f for f in files if os.path.basename(f)[:-5] in only]
    sm = ROOT + '/sitemap-news.xml'
    x = open(sm, encoding='utf8').read()
    for f in files:
        d = json.load(open(f, encoding='utf8'))
        ar_url = SITE + '/p/%s.html' % d['slug']
        en_url, page = build_en(d)
        ar_path = ROOT + '/p/%s.html' % d['slug']
        if not os.path.exists(ar_path):
            raise SystemExit('missing AR page ' + ar_path)
        open(ROOT + '/en/p/' + os.path.basename(en_url), 'w', encoding='utf8').write(_sig.apply(page, 'en'))
        # AR page: hreflang pair (idempotent)
        a = open(ar_path, encoding='utf8').read()
        a = re.sub(r'<link rel="alternate"[^>]*>', '', a)
        if '</head>' in a:
            a = a.replace('</head>', hreflang(ar_url, en_url) + '</head>', 1)
            open(ar_path, 'w', encoding='utf8').write(a)
        # sitemap: both URLs with alternates, no duplicates
        alt = ('<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
               '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
               '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (ar_url, en_url, ar_url))
        if en_url not in x:
            x = x.replace('</urlset>', ('<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>'
                                        '<url><loc>%s</loc><lastmod>%s</lastmod>%s</url>'
                                        % (ar_url, d['pub'], alt, en_url, d['pub'], alt)) + '</urlset>', 1)
        print('ok', d['slug'], '->', en_url)
    open(sm, 'w', encoding='utf8').write(x)
    print('sitemap written')


if __name__ == '__main__':
    main()
