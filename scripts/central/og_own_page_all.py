# -*- coding: utf-8 -*-
"""Every page's social block must describe that page.

A page built by cloning another page's shell keeps the source page's og:title, og:description,
og:url, twitter:title/description and share image. The preview then shows a different
competition, or another team's photo, which is what happened with the Alexandria U20 girls page.
This walks every built page and, where the block is wrong, rewrites it from the page itself:

  og:title / twitter:title              <- the page's own <title>
  og:description / twitter:description  <- the page's own meta description
  og:url                                <- the page's canonical (its own path when it has none)
  og:image / twitter:image              <- kept when the page already has its own image,
                                           otherwise the language default (never a team photo)

Redirect stubs are skipped: they are not share targets. Pages that need no change are left
byte-identical, so a nightly run only touches what is actually wrong. Idempotent.

Usage: og_own_page_all.py [ROOT] [--dry]
"""
import html
import io
from urllib.parse import urljoin
import os
import re
import sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
SITE = 'https://egybasketball.com'

SUFFIXES = (' | Egy Basketball', ' - Egy Basketball')
# images that say nothing about a particular page, or that belong to one team and must not
# stand in for another page
GENERIC = {
    '/img/coach-team.jpg', '/img/og-default.jpg', '/img/og-default-ar.jpg',
    '/img/og-default-en.jpg', '/img/og-cover.jpg', '/img/logo-b-64.png',
}
DEFAULT = {'ar': '/img/og-default-ar.jpg', 'en': '/img/og-default-en.jpg', 'fr': '/img/og-default-en.jpg'}
LOCALE = {'ar': 'ar_EG', 'en': 'en_US', 'fr': 'fr_FR'}


def lang_of(rel):
    if rel.startswith('en/'):
        return 'en'
    if rel.startswith('fr/'):
        return 'fr'
    return 'ar'


def norm(s):
    s = html.unescape(s or '').strip()
    for suf in SUFFIXES:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    return re.sub(r'\s+', ' ', s)


def meta_all(head, key):
    out = []
    for tag in re.findall(r'<meta[^>]*>', head):
        if re.search(r'(?:property|name)=["\']%s["\']' % re.escape(key), tag):
            m = re.search(r'content=["\']([^"\']*)["\']', tag)
            if m:
                out.append(m.group(1))
    return out


def esc(s):
    return (s or '').replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def is_stub(s):
    head = s[:3000].lower()
    if 'http-equiv="refresh"' in head or "http-equiv='refresh'" in head:
        return True
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    return bool(m) and norm(m.group(1)).lower() in ('redirect', 'تحويل')


pages = []
for d in ('p', 'en/p', 'fr/p'):
    full = os.path.join(ROOT, d)
    if os.path.isdir(full):
        pages += [d + '/' + f for f in sorted(os.listdir(full)) if f.endswith('.html')]

fixed = 0
skipped_stub = 0
kept_image = 0
for rel in pages:
    p = os.path.join(ROOT, rel)
    s = io.open(p, encoding='utf8').read()
    if is_stub(s):
        skipped_stub += 1
        continue
    hend = s.find('</head>')
    if hend < 0:
        # a few pages carry a Blogger-style head that never closes: use <body> as the boundary
        bstart = s.find('<body')
        if bstart < 0:
            continue
        head, tail = s[:bstart], s[bstart:]
    else:
        head, tail = s[:hend], s[hend:]

    tm = re.search(r'<title>(.*?)</title>', head, re.S)
    title = norm(tm.group(1)) if tm else ''
    if not title:
        continue
    descs = meta_all(head, 'description')
    desc = norm(descs[0]) if descs else ''

    canon = None
    cm = re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)["\']', head)
    if cm:
        canon = cm.group(1)
    own = SITE + '/' + rel
    url = urljoin(own, canon) if canon else own
    lang = lang_of(rel)

    cur_title = norm(meta_all(head, 'og:title')[0]) if meta_all(head, 'og:title') else ''
    cur_desc = norm(meta_all(head, 'og:description')[0]) if meta_all(head, 'og:description') else ''
    cur_url = (meta_all(head, 'og:url')[0] if meta_all(head, 'og:url') else '').rstrip('/')
    cur_img = meta_all(head, 'og:image')[0] if meta_all(head, 'og:image') else ''
    cur_tw = norm(meta_all(head, 'twitter:title')[0]) if meta_all(head, 'twitter:title') else ''

    img = cur_img
    path_part = re.sub(r'^https?://[^/]+', '', img or '')
    team_photo = path_part == '/img/coach-team.jpg'
    if not img or team_photo:
        img = SITE + DEFAULT[lang]
    else:
        kept_image += 1

    # a hand-written share title is fine as long as it belongs to this page; only a title
    # inherited from another page (nothing in common with this one's own) is a fault
    def related(a, b):
        a, b = norm(a), norm(b)
        if not a or not b:
            return False
        if a == b or a in b or b in a:
            return True
        n = 0
        for x, y in zip(a, b):
            if x != y:
                break
            n += 1
        return n >= 25

    # a page with no og:url at all is not a wrong preview: scrapers fall back to the page URL,
    # so only an og:url that points somewhere else counts as a fault
    url_bad = bool(cur_url) and cur_url != url.rstrip('/')
    needs = (not related(cur_title, title)) or url_bad or team_photo
    if not needs:
        continue

    head = re.sub(r'<meta[^>]*(?:property|name)=["\'](?:og|twitter):[a-z:_]+["\'][^>]*>\s*', '', head)
    head = re.sub(r'<meta[^>]*content=["\'][^"\']*["\'][^>]*(?:property|name)=["\'](?:og|twitter):[a-z:_]+["\'][^>]*>\s*', '', head)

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
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="%s">\n'
        '<meta name="twitter:description" content="%s">\n'
        '<meta name="twitter:image" content="%s">\n'
    ) % (esc(title), esc(desc), esc(url), LOCALE[lang], img, esc(title), esc(desc), img)

    if not DRY:
        io.open(p, 'w', encoding='utf8').write(head.rstrip() + '\n' + block + tail)
    fixed += 1
    if fixed <= 8 or DRY:
        print('  %s\n     title %s\n     url   %s\n     image %s' % (rel, title[:60], url.replace(SITE, ''), img.split('/')[-1]))

print('pages scanned: %d | stubs skipped: %d | rewritten: %d | own image kept: %d%s'
      % (len(pages), skipped_stub, fixed, kept_image, ' (dry run)' if DRY else ''))
