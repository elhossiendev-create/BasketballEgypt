# -*- coding: utf-8 -*-
"""Stop a page from inheriting the identity of the page it was cloned from.

Generators that reuse an existing page as a shell copy that page's head too: its canonical,
og:url, keywords, JSON-LD WebPage and BreadcrumbList. Those describe the shell page, not the new
one, so they must go before the generator writes its own head.

    sh = clean_shell(open(SHELL, encoding='utf-8').read())

and, when the page should carry structured data, add its own:

    sh = sh.replace('</head>', own_ld(url, name, desc, crumbs, lang) + '</head>', 1)
"""
import json
import re

KW = re.compile(r'<meta[^>]*name=["\']keywords["\'][^>]*>', re.I)
LD = re.compile(r'<script type="application/ld\+json">.*?</script>', re.S)
IDENTITY = [
    re.compile(r'<link[^>]*rel=["\']canonical["\'][^>]*>', re.I),
    re.compile(r'<meta[^>]*property=["\']og:url["\'][^>]*>', re.I),
    re.compile(r'<meta[^>]*property=["\']og:title["\'][^>]*>', re.I),
    re.compile(r'<meta[^>]*property=["\']og:description["\'][^>]*>', re.I),
    re.compile(r'<meta[^>]*name=["\']twitter:title["\'][^>]*>', re.I),
    re.compile(r'<meta[^>]*name=["\']twitter:description["\'][^>]*>', re.I),
    re.compile(r'<meta[^>]*name=["\']twitter:image["\'][^>]*>', re.I),
]


def clean_shell(html, keep_title=True):
    """Strip every head field that describes the shell page instead of the new one."""
    html = LD.sub('', html)
    html = KW.sub('', html)
    for pat in IDENTITY:
        html = pat.sub('', html)
    if not keep_title:
        html = re.sub(r'<title>.*?</title>', '', html, count=1, flags=re.S)
    return html


def own_ld(url, name, desc, crumbs=None, lang='ar'):
    """A WebPage (and optional BreadcrumbList) block describing this page itself."""
    blocks = []
    if crumbs:
        blocks.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList',
                       'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u}
                                           for i, (n, u) in enumerate(crumbs)]})
    blocks.append({'@context': 'https://schema.org', '@type': 'WebPage', 'name': name,
                   'description': desc, 'url': url, 'inLanguage': lang})
    return ''.join('<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False)
                   for b in blocks)
