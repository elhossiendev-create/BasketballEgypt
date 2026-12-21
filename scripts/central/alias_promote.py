# -*- coding: utf-8 -*-
"""Promote the alias pages the owner approved to standalone pages.

Owner's decision via Main, 21 Dec 2026: these pages have real content of their own, so their
canonical must point at themselves instead of at the hub/twin they were copied from. Every other
alias page keeps its canonical where it is. The French news articles, the match centre, the
twelve WBLA section pages and the French news index are the approved set.

Each promoted page ends up with exactly one canonical (its own URL) and an hreflang for its own
language pointing at itself. Idempotent: a nightly run rewrites nothing once it is right.

Usage: alias_promote.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'

PAGES = [
    # French news articles that were canonicalised onto the tournament hub
    'fr/p/fr-actualite-zamalek-super-coupe-2026-12-14.html',
    'fr/p/fr-actualite-mohamed-salim-soly-zamalek-super-cup-2026-12-14.html',
    # the English match centre is a page in its own right
    'en/p/en-match-center.html',
    # the French news index
    'fr/p/actualites.html',
] + [
    # the WBLA section pages, Arabic and English: part of the WBLA SEO cluster
    '%s/wbla-2026-%s.html' % (pre, sec)
    for pre in ('p', 'en/p')
    for sec in ('leaders', 'results', 'schedule', 'standings', 'teams', 'watch')
]
# the English section pages carry the en- prefix
PAGES = [p.replace('en/p/wbla-2026-', 'en/p/en-wbla-2026-') if p.startswith('en/p/') else p for p in PAGES]


def lang_of(rel):
    return 'en' if rel.startswith('en/') else ('fr' if rel.startswith('fr/') else 'ar')


changed = 0
for rel in PAGES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel)
        continue
    s = io.open(p, encoding='utf8').read()
    own = SITE + '/' + rel
    before = s

    # one canonical, pointing at the page itself (a page carried the hub's plus its own)
    seen = []

    def _canon(m):
        if seen:
            return ''
        seen.append(1)
        return '<link rel="canonical" href="%s">' % own

    s = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>\s*', _canon, s)
    if not seen:
        s = s.replace('</head>', '<link rel="canonical" href="%s">\n</head>' % own, 1)

    # its own language points at itself
    lang = lang_of(rel)
    s = re.sub(r'(<link[^>]*rel=["\']alternate["\'][^>]*hreflang=["\']%s["\'][^>]*href=["\'])[^"\']*' % lang,
               lambda m: m.group(1) + own, s)

    if s != before:
        io.open(p, 'w', encoding='utf8').write(s)
        changed += 1
        print('promoted', rel)

print('pages promoted: %d of %d' % (changed, len(PAGES)))
