# -*- coding: utf-8 -*-
"""Add every live page that is missing from the sitemaps (owner rule 2026-12-10:
every page on the site, Arabic and English, must sit in one of the sitemaps).

Placement follows the existing split:
  sitemap-matches.xml  m-<id>.html
  sitemap-teams.xml    t-<slug>.html
  sitemap-news.xml     news-*.html / en-news-*.html
  sitemap-pages.xml    everything else (club, comp, stage, group, venue, wbla, day, ...)

Skipped on purpose:
  - the auto news pages sitemap_guard.py removed by owner decision (noindex),
  - any page carrying a robots noindex.

Idempotent: running it twice adds nothing.

Usage: python3 scripts/sitemap_fill.py [ROOT] [--apply]
"""
import glob
import os
import re
import subprocess
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.environ.get('ROOT', '/tmp/gm')
APPLY = '--apply' in sys.argv
BASE = 'https://egybasketball.com/'
TODAY = '2026-12-10'
AUTO = re.compile(r'/(en/)?p/(en-)?news-(match|preview|rd)-[0-9]|/(en/)?p/(en-)?news-leader-t[0-9]')
SITEMAPS = ['sitemap-matches.xml', 'sitemap-teams.xml', 'sitemap-news.xml', 'sitemap-pages.xml']
LOC = re.compile(r'<loc>([^<]+)</loc>')


def target(url):
    name = url.rsplit('/', 1)[-1]
    if re.match(r'^m-\d+\.html$', name):
        return 'sitemap-matches.xml'
    if re.match(r'^t-', name):
        return 'sitemap-teams.xml'
    if re.match(r'^(en-)?news-', name):
        return 'sitemap-news.xml'
    return 'sitemap-pages.xml'


def git_dates():
    """file path -> date of its newest commit, one git call"""
    out = {}
    try:
        raw = subprocess.check_output(
            ['git', '-C', ROOT, 'log', '--name-only', '--pretty=format:%ad', '--date=short'],
            text=True, stderr=subprocess.DEVNULL)
    except Exception:
        return out
    cur = None
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if re.match(r'^\d{4}-\d{2}-\d{2}$', line):
            cur = line
        elif cur:
            out.setdefault(line, cur)
    return out


def main():
    have = {}
    for name in SITEMAPS:
        path = os.path.join(ROOT, name)
        have[name] = set(LOC.findall(open(path, encoding='utf8').read())) if os.path.exists(path) else set()
    all_have = set().union(*have.values())
    dates = git_dates()
    add = {name: [] for name in SITEMAPS}
    skipped = {'auto-news': 0, 'noindex': 0}
    for rel in sorted(glob.glob(os.path.join(ROOT, 'p', '*.html')) +
                      glob.glob(os.path.join(ROOT, 'en', 'p', '*.html'))):
        rel = os.path.relpath(rel, ROOT)
        url = BASE + rel
        if url in all_have:
            continue
        if AUTO.search(url):
            skipped['auto-news'] += 1
            continue
        text = open(os.path.join(ROOT, rel), encoding='utf8', errors='ignore').read()
        if re.search(r'noindex', text, re.I):
            skipped['noindex'] += 1
            continue
        add[target(url)].append((url, dates.get(rel, TODAY)))
    for name in SITEMAPS:
        rows = add[name]
        print('%-20s +%d' % (name, len(rows)))
        if not rows or not APPLY:
            continue
        path = os.path.join(ROOT, name)
        src = open(path, encoding='utf8').read()
        block = ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % r for r in rows)
        open(path, 'w', encoding='utf8').write(src.replace('</urlset>', block + '</urlset>'))
    print('total added %d, skipped %s' % (sum(len(v) for v in add.values()), skipped))


if __name__ == '__main__':
    main()
