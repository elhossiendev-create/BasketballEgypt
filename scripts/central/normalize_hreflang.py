# -*- coding: utf-8 -*-
"""Normalise <link rel="alternate" hreflang=...> on every page so that each page advertises
only its own Arabic and English twins, plus x-default pointing at the Arabic version.

A page must never inherit another page's hreflang block (that is how the Cairo U20 girls
alternates leaked into the WBLA English pages).

Usage:
  python3 normalize_hreflang.py <site-root>            # rewrite
  python3 normalize_hreflang.py <site-root> --check    # report only, exit 1 on any problem
"""
import os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
CHECK = '--check' in sys.argv
BASE = 'https://egybasketball.com/'
ALT = re.compile(r'\s*<link[^>]*rel=["\']alternate["\'][^>]*hreflang=["\'][^"\']+["\'][^>]*/?>\s*', re.I)


def twins(rel):
    """Return (ar_rel, en_rel) relative paths of the page and its twin, or None where absent."""
    d, f = os.path.split(rel)
    def has(p):
        return os.path.exists(os.path.join(ROOT, p))
    if d == 'en/p':
        ar = 'p/' + f
        if not has(ar) and f.startswith('en-'):
            ar = 'p/' + f[3:]
        return (ar if has(ar) else None), 'en/p/' + f
    if d == 'p/players':
        en = 'en/p/players/' + f
        return 'p/players/' + f, (en if has(en) else None)
    if d == 'en/p/players':
        ar = 'p/players/' + f
        return (ar if has(ar) else None), 'en/p/players/' + f
    if d == 'p':
        en = 'en/p/' + f
        if not has(en):
            en = 'en/p/en-' + f
        return 'p/' + f, (en if has(en) else None)
    if d == 'en':
        return ('index.html' if has('index.html') else None), 'en/' + f
    if d == '':
        en = 'en/' + f
        return f, (en if has(en) else None)
    if d.startswith('alex'):
        if d == 'alex/p':
            en = 'alex-en/p/' + f
            return 'alex/p/' + f, (en if has(en) else None)
        if d == 'alex-en/p':
            ar = 'alex/p/' + f
            return (ar if has(ar) else None), 'alex-en/p/' + f
    return None, None


def expected(rel):
    if rel in ('index.html', 'en/index.html'):
        return {'ar': BASE, 'en': BASE + 'en/', 'x-default': BASE}
    ar, en = twins(rel)
    out = {}
    if ar:
        out['ar'] = BASE + ar
        out['x-default'] = BASE + ar
    if en:
        out['en'] = BASE + en
    return out


def build_block(exp):
    order = [k for k in ('ar', 'en', 'x-default') if k in exp]
    return ''.join('<link rel="alternate" hreflang="%s" href="%s"/>' % (k, exp[k]) for k in order)


def found_block(s):
    got = {}
    for m in ALT.finditer(s):
        tag = m.group(0)
        h = re.search(r'hreflang=["\']([^"\']+)', tag)
        u = re.search(r'href=["\']([^"\']+)', tag)
        if h and u:
            got.setdefault(h.group(1).strip(), set()).add(u.group(1).strip())
    return got


bad = 0
fixed = 0
for dp, dn, fn in os.walk(ROOT):
    if '/.git' in dp or '/_gen' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, ROOT)
        if rel.startswith('fr/') or rel.startswith('fr' + os.sep):
            continue  # French pages carry their own ar/en/fr trio (fr_wbla_pages.py)
        s = open(p, encoding='utf-8', errors='ignore').read()
        exp = expected(rel)
        want = build_block(exp)
        got = found_block(s)
        if not got:
            continue
        if got == {k: {v} for k, v in exp.items()}:
            continue
        bad += 1
        if CHECK:
            if bad <= 15:
                print('MISMATCH', rel, '| expected', exp, '| found', {k: sorted(v) for k, v in got.items()})
            continue
        s2 = ALT.sub('', s)
        if want:
            if '</head>' in s2:
                s2 = s2.replace('</head>', want + '</head>', 1)
            elif '<body' in s2:
                # some pages carry <head> without a closing tag; the alternates still belong in the head
                k = s2.find('<body')
                s2 = s2[:k] + want + s2[k:]
            else:
                continue
        open(p, 'w', encoding='utf-8').write(s2)
        fixed += 1

if CHECK:
    print('hreflang check: %d mismatched pages' % bad)
    sys.exit(1 if bad else 0)
print('hreflang: normalised %d pages' % fixed)
