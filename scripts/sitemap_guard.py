# -*- coding: utf-8 -*-
"""Remove automatic news pages from the sitemaps (owner decision 2026-12-09).

Auto pages are news-match-<id>, news-preview-<id>, news-rd-<id>-<id>-<date> and
news-leader-t<id>-<date>, Arabic and English twins.
They stay live but are noindex, so they must not be submitted in a sitemap.
Manual news entries are untouched. Idempotent: running it twice changes nothing.

Usage: python3 sitemap_guard.py [ROOT]
"""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('ROOT', '/tmp/gm')
FILES = ['sitemap-news.xml', 'sitemap-pages.xml']
AUTO = re.compile(r'/(en/)?p/(en-)?news-(match|preview|rd)-[0-9]|/(en/)?p/(en-)?news-leader-t[0-9]')
URL_BLOCK = re.compile(r'<url>.*?</url>\n?', re.S)
LOC = re.compile(r'<loc>([^<]+)</loc>')


def clean(text):
    removed = []

    def repl(m):
        block = m.group(0)
        loc = LOC.search(block)
        if loc and AUTO.search(loc.group(1)):
            removed.append(loc.group(1))
            return ''
        return block

    return URL_BLOCK.sub(repl, text), removed


def main():
    total = 0
    for name in FILES:
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf8') as f:
            src = f.read()
        out, removed = clean(src)
        if removed:
            with open(path, 'w', encoding='utf8') as f:
                f.write(out)
        total += len(removed)
        print('%s: removed %d auto news urls, %d urls left' % (
            name, len(removed), out.count('<loc>')))
    print('total removed %d' % total)


if __name__ == '__main__':
    main()
