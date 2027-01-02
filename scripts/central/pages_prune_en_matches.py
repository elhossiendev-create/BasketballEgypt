# -*- coding: utf-8 -*-
"""Drop English match pages that had no views at all from the Cloudflare Pages mirror.

Owner decision 2 Jan 2027: the mirror is capped at 20,000 files, so English match pages with
zero GA4 views are not published there. GitHub Pages (primary) keeps every page untouched.

The keep list is data/en-match-views-keep.txt (page paths with at least one view). Refresh it from
GA4 when it needs to be brought up to date.

Usage: pages_prune_en_matches.py /tmp/pages-site [/tmp/gm/data/en-match-views-keep.txt]
"""
import glob, os, sys

site = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pages-site'
keepfile = sys.argv[2] if len(sys.argv) > 2 else '/tmp/gm/data/en-match-views-keep.txt'

keep = set()
if os.path.exists(keepfile):
    with open(keepfile, encoding='utf8') as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith('#'):
                keep.add(line.lstrip('/'))

removed = kept = 0
for path in glob.glob(os.path.join(site, 'en', 'p', 'm-*.html')):
    rel = os.path.relpath(path, site).replace(os.sep, '/')
    if rel in keep:
        kept += 1
        continue
    try:
        os.remove(path)
        removed += 1
    except OSError as e:
        print('  ! %s: %s' % (rel, e))

print('prune_en_matches: removed %d, kept %d (keep list has %d)' % (removed, kept, len(keep)))
