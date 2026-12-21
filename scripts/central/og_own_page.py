# -*- coding: utf-8 -*-
"""Make a page's social block describe that page (never a page it was copied from).

A page built by cloning another one's shell keeps the source page's og:title, og:description,
og:url and twitter tags. Scrapers read the last tag, so the preview showed a different
competition with a different team's photo. For each page listed below this removes every
og:*/twitter:* tag from <head>, then writes one clean block: title and description taken from
the page's own <title> and meta description, url from its canonical, and the share image given
here. Idempotent: running it again produces the same block.

Usage: og_own_page.py [ROOT]
"""
import html
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'
CARD = SITE + '/img/alex-u20-girls-2026-og.jpg'

PAGES = {
    'p/c-alex-u20-girls.html': dict(
        img=CARD,
        alt='بطولة الإسكندرية شابات تحت 20 سنة 2026/2027 - كارت البطولة',
        title='بطولة الإسكندرية شابات تحت 20 سنة 2026/2027: سموحة البطل بفوزه على سبورتنج ٨١–٦٥ في الفاصلة',
        desc='بطولة الإسكندرية شابات تحت 20 سنة 2026/2027: سموحة بطل البطولة بعد الفوز على سبورتنج ٨١–٦٥ في مباراة فاصلة يوم ٢٠ ديسمبر ٢٠٢٦، وسبورتنج ثانيًا وأوليمبيك ثالثًا.',
    ),
    'en/p/c-alex-u20-girls.html': dict(
        img=CARD,
        alt='Alexandria U20 girls 2026/2027 - tournament card',
        title='Alexandria U20 girls 2026/2027: Smouha champions after beating Sporting 81-65 in the play-off',
        desc='Alexandria U20 girls 2026/2027: Smouha won the title, beating Sporting 81-65 in the play-off on 20 December 2026; Sporting finished second and Olympic third.',
    ),
}

SUFFIXES = (' | Egy Basketball', ' - Egy Basketball')


def norm_title(s):
    s = html.unescape(s or '').strip()
    for suf in SUFFIXES:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    return re.sub(r'\s+', ' ', s)


def get_meta(head, key):
    for tag in re.findall(r'<meta[^>]*>', head):
        if re.search(r'(?:property|name)=["\']%s["\']' % re.escape(key), tag):
            m = re.search(r'content=["\']([^"\']*)["\']', tag)
            if m:
                return m.group(1)
    return None


def esc(s):
    return (s or '').replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


for rel, spec in PAGES.items():
    img, alt = spec['img'], spec['alt']
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel)
        continue
    s = io.open(p, encoding='utf8').read()
    hend = s.find('</head>')
    head, tail = s[:hend], s[hend:]

    title = spec.get('title') or ''
    if not title:
        m = re.search(r'<title>(.*?)</title>', head, re.S)
        title = norm_title(m.group(1)) if m else ''
    desc = spec.get('desc') or norm_title(get_meta(head, 'description'))
    canon = re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)["\']', head)
    url = canon.group(1) if canon else SITE + '/' + rel
    locale = 'en_US' if (rel.startswith('en/') or '/en/' in rel) else 'ar_EG'

    # drop every social tag already there (duplicates included), keep the plain description
    head = re.sub(r'<meta[^>]*(?:property|name)=["\'](?:og|twitter):[a-z:_]+["\'][^>]*>\s*', '', head)
    head = re.sub(r'<meta[^>]*content=["\'][^"\']*["\'][^>]*(?:property|name)=["\'](?:og|twitter):[a-z:_]+["\'][^>]*>\s*', '', head)
    # one canonical only: the page carried the same link twice
    seen = []
    def _canon(m):
        u = re.search(r'href=["\']([^"\']+)["\']', m.group(0))
        if u and u.group(1) in seen:
            return ''
        if u:
            seen.append(u.group(1))
        return m.group(0)
    head = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>\s*', _canon, head)


    # one hreflang per language (a re-run of the page builder had duplicated the pair)
    seen_hl = []
    def _hl(m):
        l = re.search(r'hreflang=["\']([^"\']+)["\']', m.group(0))
        if l and l.group(1) in seen_hl:
            return ''
        if l:
            seen_hl.append(l.group(1))
        return m.group(0)
    head = re.sub(r'<link[^>]*rel=["\']alternate["\'][^>]*>\s*', _hl, head)

    block = (
        '<meta property="og:title" content="%s">\n'
        '<meta property="og:description" content="%s">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:url" content="%s">\n'
        '<meta property="og:locale" content="%s">\n'
        '<meta property="og:site_name" content="Egy Basketball">\n'
        '<meta property="og:image" content="%s">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:image:alt" content="%s">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="%s">\n'
        '<meta name="twitter:description" content="%s">\n'
        '<meta name="twitter:image" content="%s">\n'
    ) % (esc(title), esc(desc), esc(url), locale, img, esc(alt), esc(title), esc(desc), img)

    head = head.rstrip() + '\n' + block
    s = head + tail
    io.open(p, 'w', encoding='utf8').write(s)
    print('%s\n   og:title       %s\n   og:description %s\n   og:url         %s\n   og:image       %s'
          % (rel, title, desc[:70], url, img.split('/')[-1]))
