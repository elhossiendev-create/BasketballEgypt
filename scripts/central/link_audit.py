#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Internal-link audit: every href in every HTML file in the repo is resolved to a path on the
site and checked against the files that actually exist. Reports broken internal links grouped by
target, with the pages that link to them. Nothing is changed here.

Pages that carry <base href="https://egybasketball.com/p/"> resolve relative links under /p/,
exactly like a browser does, so those are handled too.

Usage: link_audit.py [ROOT] [--json OUT] [--quiet]
Exit code 1 when broken links are found, 0 when the site is clean.
"""
import os, re, sys, json, collections, posixpath, urllib.parse

ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm'
OUT = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
QUIET = '--quiet' in sys.argv
SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '_gen', 'scripts', 'p/.hold'}
HREF = re.compile(r'''(?:href|HREF)\s*=\s*["']([^"']+)["']''')
BASE = re.compile(r'''<base\s+href\s*=\s*["']([^"']+)["']''', re.I)
SITE_HOSTS = ('egybasketball.com',)

files = set()
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP_DIRS]
    for f in fn:
        files.add(os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, '/'))

htmls = sorted(p for p in files if p.endswith('.html'))


def exists(cand):
    if cand in files:
        return True
    if cand == '':
        return 'index.html' in files
    if cand.endswith('/'):
        return (cand + 'index.html') in files
    return (cand + '.html') in files or (cand + '/index.html') in files


broken = collections.defaultdict(lambda: collections.defaultdict(set))
for p in htmls:
    try:
        h = open(os.path.join(ROOT, p), encoding='utf-8', errors='ignore').read()
    except Exception:
        continue
    m = BASE.search(h)
    if m:
        bu = urllib.parse.urlsplit(m.group(1))
        base = bu.path if bu.netloc.endswith(SITE_HOSTS) else '/' + os.path.dirname(p) + '/'
    else:
        base = '/' + os.path.dirname(p) + '/' if os.path.dirname(p) else '/'
    if not base.endswith('/'):
        base += '/'
    for href in HREF.findall(h):
        hr = href.strip()
        if not hr or hr.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'data:')):
            continue
        u = urllib.parse.urlsplit(hr)
        if u.scheme in ('http', 'https'):
            if not (u.netloc == '' or u.netloc.endswith(SITE_HOSTS)):
                continue
            path = u.path
        else:
            if hr.startswith('//'):
                continue
            path = u.path
        if not path:
            continue
        if not path.startswith('/'):
            path = urllib.parse.urljoin(base, path)
        path = posixpath.normpath(urllib.parse.unquote(path))
        if path.startswith('/_gen'):
            continue
        cand = path.lstrip('/')
        if cand == '.':
            cand = ''
        if not exists(cand):
            broken[cand or '/'][p].add(hr[:160])

rows = []
for tgt, srcs in broken.items():
    rows.append({'target': tgt, 'hits': sum(len(v) for v in srcs.values()),
                 'pages': sorted(srcs), 'hrefs': sorted({x for v in srcs.values() for x in v})})
rows.sort(key=lambda r: (-r['hits'], r['target']))

if not QUIET:
    print('pages scanned: %d · broken targets: %d · broken links: %d'
          % (len(htmls), len(rows), sum(r['hits'] for r in rows)))
    for r in rows[:60]:
        print('%5d  %-52s  %3d pages  e.g. %s' % (r['hits'], r['target'][:52], len(r['pages']), r['pages'][0]))
if OUT:
    json.dump(rows, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('report:', OUT)
sys.exit(1 if rows else 0)
