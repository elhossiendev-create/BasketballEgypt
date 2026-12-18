#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Guard against stale social tags: every og:title / twitter:title must describe its own page.

A page copied from another one can keep that page's <meta property="og:title"> (and the
duplicate data-seo / seo-pass block some templates carry). Scrapers read the last tag, so a
stale one shows the wrong headline in Telegram/WhatsApp/Facebook previews.

Rule: each og:title / twitter:title is either the page's own <title> (suffix « | Egy Basketball»
stripped) or a shortened form of it (a prefix or a substring). Anything else is reported.

Usage: check_og_titles.py [ROOT] [--quiet]
Exit code 1 when something is wrong.
"""
import html
import os
import re
import sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
QUIET = '--quiet' in sys.argv
SUFFIXES = (' | Egy Basketball', ' - Egy Basketball')


def norm(s):
    s = html.unescape(s or '').strip()
    for suf in SUFFIXES:
        if s.endswith(suf):
            s = s[:-len(suf)].strip()
    return re.sub(r'\s+', ' ', s)


def metas(t, attr, key):
    out = []
    for tag in re.findall(r'<meta[^>]*>', t):
        if re.search(r'%s=["\']%s["\']' % (attr, re.escape(key)), tag):
            m = re.search(r'content=["\']([^"\']*)["\']', tag)
            if m:
                out.append(norm(m.group(1)))
    return out


def main():
    problems = []
    for d in ('p', 'en/p'):
        folder = os.path.join(ROOT, d)
        if not os.path.isdir(folder):
            continue
        for f in sorted(os.listdir(folder)):
            if not f.endswith('.html'):
                continue
            path = os.path.join(d, f)
            t = open(os.path.join(folder, f), encoding='utf-8', errors='replace').read()
            if len(t) < 2000:                      # redirect stub / fragment
                continue
            mt = re.search(r'<title>([^<]*)</title>', t)
            title = norm(mt.group(1)) if mt else ''
            if not title or title == 'صفحة محوّلة':
                continue
            og = metas(t, 'property', 'og:title')
            tw = metas(t, 'name', 'twitter:title')
            for kind, vals in (('og:title', og), ('twitter:title', tw)):
                for v in vals:
                    if not v or v == title or v in title:
                        continue
                    problems.append((path, kind, title, v))
            if len(set(og)) > 1:
                problems.append((path, 'og:title(duplicate)', title, ' / '.join(sorted(set(og)))))
    if problems:
        print('OG TITLE CHECK: %d problem(s)' % len(problems))
        for path, kind, title, val in problems:
            print('- %s [%s]' % (path, kind))
            print('    own title : %s' % title[:100])
            print('    tag value : %s' % val[:100])
        return 1
    if not QUIET:
        print('OG TITLE CHECK: ok — every og:title/twitter:title matches its own page title')
    return 0


if __name__ == '__main__':
    sys.exit(main())
