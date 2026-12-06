# -*- coding: utf-8 -*-
"""Audit share cards across the site. See _gen/README.md.

    python3 _gen/audit_cards.py /path/to/site

Exit code 1 when a rule is broken.
"""
import collections
import glob
import os
import re
import sys

DEFAULTS = {'og-default-ar.jpg': 'ar', 'coach-team.jpg': 'en'}
AR_MARKERS = ('font-family', 'dir="rtl"', "dir='rtl'")


def meta(html, key):
    pats = [
        r"property=['\"]%s['\"] content=['\"]([^'\"]+)" % key,
        r"content=['\"]([^'\"]+)['\"] property=['\"]%s['\"]" % key,
        r"name=['\"]%s['\"] content=['\"]([^'\"]+)" % key,
        r"content=['\"]([^'\"]+)['\"] name=['\"]%s['\"]" % key,
    ]
    for p in pats:
        m = re.search(p, html)
        if m:
            return m.group(1)
    return None


def page_lang(html):
    m = re.search(r"<html[^>]*lang=['\"]([a-z]{2})", html)
    return m.group(1) if m else 'ar'


def main(root):
    files = sorted(glob.glob(os.path.join(root, 'p', 'news-*.html')) +
                   glob.glob(os.path.join(root, 'en', 'p', 'en-news-*.html')))
    by_image = collections.defaultdict(set)
    problems = []
    for f in files:
        html = open(f, encoding='utf8').read()
        canon = meta(html, 'canonical') or ''
        if not canon:
            m = re.search(r'rel="canonical" href="([^"]+)"', html)
            canon = m.group(1) if m else ''
        if 'noindex' in html:
            continue  # noindex pages are not shared
        img = meta(html, 'og:image')
        ogurl = meta(html, 'og:url')
        lang = page_lang(html)
        rel = os.path.relpath(f, root)
        if not img:
            problems.append('%s: missing og:image' % rel)
            continue
        if not ogurl:
            problems.append('%s: missing og:url' % rel)
        name = img.rsplit('/', 1)[-1]
        by_image[name].add(canon or rel)
        if name in DEFAULTS:
            if DEFAULTS[name] != lang:
                problems.append('%s: %s default on a %s page' % (rel, name, lang))
        else:
            if lang == 'en' and not name.endswith('-en.jpg'):
                problems.append('%s: English page uses a non-English card %s' % (rel, name))
            if lang == 'ar' and name.endswith('-en.jpg'):
                problems.append('%s: Arabic page uses an English card %s' % (rel, name))
            local = os.path.join(root, 'img', name)
            if not os.path.exists(local):
                problems.append('%s: card file img/%s does not exist' % (rel, name))
    for name, urls in sorted(by_image.items()):
        if name in DEFAULTS:
            continue
        if len(urls) > 1:
            problems.append('shared card %s -> %s' % (name, ', '.join(sorted(urls))))
    print('scanned %d article pages, %d distinct cards' % (len(files), len(by_image)))
    for p in problems:
        print('  PROBLEM', p)
    if not problems:
        print('  no card problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
