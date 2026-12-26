# -*- coding: utf-8 -*-
"""Guard: a page's share card must say what the page says.

Every social card (Facebook, WhatsApp, X) is built from og:title / og:description / twitter:*.
When a new page is cloned from an older article, those fields keep the old article's words unless
they are replaced, and nobody notices until the link is shared. This guard reads the page's own
<title> and fails when og:title / twitter:title disagree with it (or when a description is empty).

Usage:
  og_meta_guard.py ROOT                # every page under p/ and en/p/ (slow, ~20k files)
  og_meta_guard.py ROOT --changed      # only pages git reports as changed/added (the build gate)
  og_meta_guard.py ROOT --files a.html b.html

Exit code 1 when any page fails.
"""
import html
import io
import os
import re
import subprocess
import sys

ROOT = next((a for a in sys.argv[1:] if not a.startswith('--') and a.startswith('/')), '/tmp/gm').rstrip('/')
SUFFIX = ' | Egy Basketball'


def norm(s):
    s = html.unescape(s or '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:-len(SUFFIX)].strip() if s.endswith(SUFFIX) else s


def get(pat, s):
    m = re.search(pat, s, re.S | re.I)
    return m.group(1) if m else None


SKIP = re.compile(r'http-equiv=["\']refresh["\']', re.I)


def fix(path):
    """Rewrite og:title / twitter:title so they match the page <title> (explicit --fix only)."""
    src = io.open(path, encoding='utf-8', errors='ignore').read()
    t = re.search(r'<title[^>]*>(.*?)</title>', src, re.S | re.I)
    if not t:
        return 0
    title = t.group(1).strip()
    out, n = src, 0
    for rx in (r'(<meta[^>]+property=["\']og:title["\'][^>]+content=["\'])(.*?)(["\'])',
               r'(<meta[^>]+name=["\']twitter:title["\'][^>]+content=["\'])(.*?)(["\'])'):
        m = re.search(rx, out, re.S | re.I)
        if m and m.group(2).strip() != title:
            out = out[:m.start(2)] + title + out[m.end(2):]
            n += 1
    if n:
        io.open(path, 'w', encoding='utf-8').write(out)
    return n


def check(path):
    s = open(path, encoding='utf-8', errors='ignore').read()
    if SKIP.search(s) or len(s) < 1200:   # redirect stubs and tiny shells carry no share card
        return []
    title = get(r'<title[^>]*>(.*?)</title>', s)
    og = get(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\'](.*?)["\']', s)
    tw = get(r'<meta[^>]+name=["\']twitter:title["\'][^>]+content=["\'](.*?)["\']', s)
    ogd = get(r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\'](.*?)["\']', s)
    bad = []
    if title is None:
        return ['no <title>']
    if og is None:
        bad.append('no og:title')
    elif norm(og) != norm(title):
        bad.append('og:title != title  [og: %r | title: %r]' % (norm(og)[:70], norm(title)[:70]))
    if tw is not None and norm(tw) != norm(title):
        bad.append('twitter:title != title  [tw: %r]' % (norm(tw)[:70],))
    if ogd is not None and not norm(ogd):
        bad.append('empty og:description')
    return bad


def targets():
    if '--files' in sys.argv:
        return [os.path.join(ROOT, f) if not f.startswith('/') else f
                for f in sys.argv[sys.argv.index('--files') + 1:] if not f.startswith('--')]
    if '--changed' in sys.argv:
        out = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=all'],
                             capture_output=True, text=True).stdout
        files = []
        for line in out.splitlines():
            p = line[3:].strip()
            if p.endswith('.html') and ('/p/' in '/' + p or p.startswith('p/')):
                files.append(os.path.join(ROOT, p))
        return files
    files = []
    for d in ('p', 'en/p'):
        for name in (os.listdir(os.path.join(ROOT, d)) if os.path.isdir(os.path.join(ROOT, d)) else []):
            if name.endswith('.html'):
                files.append(os.path.join(ROOT, d, name))
    return files


def main():
    files = targets()
    fails = 0
    do_fix = '--fix' in sys.argv
    fixed = 0
    for f in files:
        if not os.path.exists(f):
            continue
        if do_fix:
            n = fix(f)
            if n:
                fixed += 1
                print('OG FIXED %s (%d field(s))' % (os.path.relpath(f, ROOT), n))
        bad = check(f)
        if bad:
            fails += 1
            print('OG FAIL %s' % os.path.relpath(f, ROOT))
            for b in bad:
                print('   - %s' % b)
    print('og_meta_guard: %d page(s) checked, %d failing%s'
          % (len(files), fails, (', %d fixed' % fixed) if do_fix else ''))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
