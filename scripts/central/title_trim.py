#!/usr/bin/env python3
"""Rewrite long <title> (and matching og/twitter/JSON-LD title fields) from an explicit map.

Usage: python3 title_trim.py map.json [--dry]
map.json = {"p/foo.html": "عنوان جديد | Egy Basketball", ...}
Only the exact files in the map are touched. Never truncates: every new title is written by hand.
"""
import json, re, sys, os

def apply(path, new, dry=False):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    if not m:
        return ('NO_TITLE', None, None)
    old = m.group(1).strip()
    s2 = s[:m.start(1)] + new + s[m.end(1):]
    # og:title / twitter:title: rewrite the content attr inside whichever <meta> tag carries the key
    def rep(key, s):
        out = []
        for tag in re.findall(r'<meta[^>]*>', s):
            if key in tag and 'content=' in tag:
                newtag = re.sub(r'(content=)([\'"])(.*?)\2', lambda mm: mm.group(1) + mm.group(2) + new + mm.group(2), tag, count=1, flags=re.S)
                s = s.replace(tag, newtag, 1)
        return s
    s2 = rep('og:title', s2)
    s2 = rep('twitter:title', s2)
    # JSON-LD headline/name only where it exactly equals the old title
    if old and old in s2:
        s2 = s2.replace('"headline": "' + old + '"', '"headline": "' + new + '"')
        s2 = s2.replace('"name": "' + old + '"', '"name": "' + new + '"')
    if not dry:
        open(path, 'w', encoding='utf-8').write(s2)
    return ('OK', old, new)

def main():
    mapfile = sys.argv[1]
    dry = '--dry' in sys.argv
    mp = json.load(open(mapfile, encoding='utf-8'))
    log = []
    for path, new in mp.items():
        if not os.path.exists(path):
            print('MISSING', path); continue
        st, old, _ = apply(path, new, dry)
        if st != 'OK':
            print(st, path); continue
        print(f'{len(old):>3} -> {len(new):>3}  {path}')
        log.append({'path': path, 'old': old, 'new': new})
    if not dry:
        with open('docs/seo-title-trim.md', 'a', encoding='utf-8') as f:
            f.write('\n')
            for r in log:
                f.write(f"- `{r['path']}` ({len(r['old'])}→{len(r['new'])})\n  - old: {r['old']}\n  - new: {r['new']}\n")
    print('changed', len(log), 'dry' if dry else '')

main()
