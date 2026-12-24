# -*- coding: utf-8 -*-
"""Repair cross-edition internal links that point at pages which were never generated.

Two shapes, both 404s:
  * English pages link to en/p/en-t-tm-<id>.html while the English team page is en/p/t-tm-<id>.html;
  * French pages carry a nav built for the French edition but many of those pages exist only in the
    English edition (en/p/en-<name>.html) or the Arabic one (p/<name>.html).
Rules, applied only when the link does not resolve and exactly one target exists:
  1. en/p/en-t-tm-<id>.html  ->  en/p/t-tm-<id>.html
  2. fr/p/<name>.html        ->  en/p/en-<name>.html   (English edition of the same page)
                             ->  p/<name>.html          (Arabic page), when there is no English one
Links with no target anywhere are left untouched and counted, so they can be generated or removed on purpose.
Usage: fix_lang_links.py [ROOT] [--apply]
"""
import os, re, sys, collections

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
HREF = re.compile(r'''href=(["'])([^"']+)\1''', re.I)
TM = re.compile(r'^en-t-tm-(\d+)\.html$')


def ok(rel):
    return os.path.exists(os.path.join(ROOT, rel)) or os.path.exists(os.path.join(ROOT, rel + '.html'))


total = 0
files = 0
left = collections.Counter()
for folder, prefix in (('en/p', ''), ('fr/p', '../')):
    d = os.path.join(ROOT, folder)
    for f in sorted(os.listdir(d)):
        if not f.endswith('.html'):
            continue
        p = os.path.join(d, f)
        s = open(p, encoding='utf8', errors='ignore').read()
        changed = [0]

        def sub(m):
            q, u = m.group(1), m.group(2)
            if u.startswith(('http', '#', 'mailto:', 'tel:', 'javascript:', '//', '/')):
                return m.group(0)
            tail = u.split('#')[0].split('?')[0]
            cur = os.path.normpath(os.path.join(ROOT, folder, tail))
            if os.path.exists(cur) or os.path.exists(cur + '.html'):
                return m.group(0)
            base = os.path.basename(tail)
            cands = []
            mt = TM.match(base)
            if folder == 'en/p' and mt:
                cands = [os.path.join(folder, 't-tm-%s.html' % mt.group(1))]
            elif folder == 'fr/p':
                en = os.path.join('en/p', base if base.startswith('en-') else 'en-' + base)
                ar = os.path.join('p', base)
                if base in ('en.html', 'en'):
                    en = os.path.join('en/p', 'en.html')
                if base.startswith('wbla-club-'):
                    ar = os.path.join('p', base)
                    cands = [ar] if ok(ar) else []
                    if cands:
                        return 'href=%s%s%s%s' % (q, os.path.relpath(cands[0], folder), q, q)
                plain = os.path.join('en/p', base)
                cands = [c for c in (en, plain, ar) if ok(c)]
                if cands:
                    cands = cands[:1]
            cands = [c for c in cands if ok(c)]
            if len(cands) != 1:
                left[base] += 1
                return m.group(0)
            changed[0] += 1
            new = os.path.relpath(cands[0], folder)
            return 'href=%s%s%s%s' % (q, new, q, q)

        out = HREF.sub(sub, s)
        if changed[0]:
            files += 1
            total += changed[0]
            if APPLY:
                open(p, 'w', encoding='utf8').write(out)
print('fix_lang_links: %d link(s) in %d file(s)%s' % (total, files, '' if APPLY else ' (dry run)'))
print('unresolved: %d distinct, %d instance(s)' % (len(left), sum(left.values())))
for t, n in left.most_common(5):
    print('  %4d %s' % (n, t))
