# -*- coding: utf-8 -*-
"""Make the phone menu bar show that it scrolls (owner 22 Dec 2026: «شريط المنيو على الموبايل
بيقطع النتايج عند الحرف، مش ظاهر إنه scrollable»).

The nav already scrolls sideways under 900px, but the scrollbar was hidden, so the last item
looked chopped off. This adds a visible thin scrollbar and end padding to the nav style block
every page carries (`<style data-nav='u'>`). Idempotent (/*NAVSCROLL*/ marker). Skips pages
without that block.

Usage: nav_mobile_scroll.py ROOT [--apply]
"""
import io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
OLD1 = ('@media(max-width:899px){.nav{padding-inline-end:18px!important}'
        '.nav::-webkit-scrollbar{display:block;height:3px}'
        '.nav::-webkit-scrollbar-track{background:rgba(255,255,255,.10);border-radius:3px}'
        '.nav::-webkit-scrollbar-thumb{background:rgba(255,255,255,.38);border-radius:3px}'
        '.nav{scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.38) rgba(255,255,255,.14)}}')
MARK = '/*NAVSCROLL*/'
ENDMARK = '/*/NAVSCROLL*/'
RULE = (MARK + '@media(max-width:899px){.nav{padding-inline-end:18px!important;'
        'scroll-snap-type:x proximity}'
        '.nav>.u1,.nav>details{scroll-snap-align:start}'
        '.nav::-webkit-scrollbar{display:block;height:3px}'
        '.nav::-webkit-scrollbar-track{background:rgba(255,255,255,.10);border-radius:3px}'
        '.nav::-webkit-scrollbar-thumb{background:rgba(255,255,255,.38);border-radius:3px}'
        '.nav{scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.38) rgba(255,255,255,.14)}}'
        '@media(max-width:430px){.nav summary,.nav .u1>a{padding:10px 5px!important;font-size:13.5px!important}}'
        + ENDMARK)

BLOCK = re.compile(r"(<style data-nav='u'>)(.*?)(</style>)", re.S)


def proc(path):
    try:
        s = io.open(path, encoding='utf8', errors='ignore').read()
    except OSError:
        return 0
    if MARK in s and ENDMARK not in s:
        # first cut of the rule (no end marker yet)
        o1 = MARK + OLD1
        if o1 in s:
            if APPLY:
                io.open(path, 'w', encoding='utf8').write(s.replace(o1, RULE, 1))
            return 1
        return 0
    if MARK in s:
        old = re.search(re.escape(MARK) + r'.*?' + re.escape(ENDMARK), s, re.S)
        if old and old.group(0) != RULE:
            if APPLY:
                io.open(path, 'w', encoding='utf8').write(s[:old.start()] + RULE + s[old.end():])
            return 1
        return 0
    m = BLOCK.search(s)
    if not m:
        return 0
    s2 = s[:m.end(2)] + RULE + s[m.end(2):]
    if APPLY:
        io.open(path, 'w', encoding='utf8').write(s2)
    return 1


def main():
    n = seen = 0
    for d, _, files in os.walk(ROOT):
        if '/.git' in d or '/assets' in d or '/node_modules' in d:
            continue
        for f in files:
            if not f.endswith('.html'):
                continue
            seen += 1
            n += proc(os.path.join(d, f))
    print('nav_mobile_scroll: %d pages, %d updated' % (seen, n))


if __name__ == '__main__':
    main()
