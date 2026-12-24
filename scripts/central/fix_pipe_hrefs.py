# -*- coding: utf-8 -*-
"""Repair internal links whose href was built from a page label instead of a filename.

Some cards were generated with the competition label as the href, so a link reads
  href="https://egybasketball.com/p/s | alexandria | u16.html"
where the real page is p/s-alexandria-u16.html. Every such href points at a 404.

Rule: if the href contains ' | ', rebuild the filename by turning ' | ' (and stray spaces)
into '-', and rewrite the href only when that file exists under the site root. Nothing else
is touched, and running it twice changes nothing.

Usage: fix_pipe_hrefs.py [ROOT] [--apply]
"""
import os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
HREF = re.compile(r'''href=(["'])([^"']*\|[^"']*)\1''', re.I)
DOM = 'https://egybasketball.com/'


def candidates(path, base=''):
    d, tail = os.path.split(path)
    new = tail.replace(' | ', '-').replace(' ', '-')
    rel = os.path.join(d, new)
    for c in (rel, rel + '.html'):
        # relative hrefs resolve against the folder of the page that carries them
        full = c if os.path.isabs(c) else os.path.join(ROOT, base, c)
        if os.path.exists(full):
            return (c if not os.path.isabs(c) else c.lstrip('/')) if base == '' else os.path.normpath(os.path.join(base, c))
    return None


def fix_file(p):
    s = open(p, encoding='utf8').read()
    changed = [0]

    base = os.path.relpath(os.path.dirname(p), ROOT)
    base = '' if base == '.' else base

    def sub(m):
        q, u = m.group(1), m.group(2)
        suffix = ''
        for sep in ('#', '?'):
            if sep in u:
                u, suffix = u.split(sep, 1)
                suffix = sep + suffix
                break
        path = u[len(DOM):] if u.startswith(DOM) else u.lstrip('/')
        if '|' not in path:
            return m.group(0)
        c = candidates(path, base)
        if not c:
            return m.group(0)
        changed[0] += 1
        new = (DOM + c) if u.startswith(DOM) else (('/' + c) if u.startswith('/') else c)
        return 'href=%s%s%s%s' % (q, new, suffix, q)

    out = HREF.sub(sub, s)
    if changed[0] and APPLY:
        open(p, 'w', encoding='utf8').write(out)
    return changed[0]


total = files = 0
for dp, dn, fn in os.walk(ROOT):
    if '/.git' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        n = fix_file(os.path.join(dp, f))
        if n:
            files += 1
            total += n
print('fix_pipe_hrefs: %d links in %d files%s' % (total, files, '' if APPLY else ' (dry run)'))
