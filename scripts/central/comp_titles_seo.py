# -*- coding: utf-8 -*-
"""Rewrite competition-page titles/descriptions into search phrasing
(ترتيب/نتايج/جدول + name + season) and demote extra H1s. Usage: comp_titles_seo.py ROOT [--apply]"""
import re, os, sys, glob

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
KW = ('ترتيب', 'نتايج', 'نتائج', 'جدول')

def clean(t): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip()

files = sorted(f for f in glob.glob(os.path.join(ROOT, 'p', '*.html'))
               if re.match(r'(c-|s-|z-|matches-|standings-)', os.path.basename(f)))
changed = 0
for f in files:
    s = open(f, encoding='utf8', errors='ignore').read()
    if 'http-equiv="refresh"' in s[:2000]: continue
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    if not h1: continue
    name = clean(h1.group(1))
    season = '2026/2027'
    name = re.sub(r'\s*2026/2027\s*', ' ', name).strip()
    name = re.sub(r'\s*[-–—]\s*مباريات فقط\s*$', '', name).strip()
    name = re.sub(r'^مباريات\s+', '', name).strip()
    has_std = bool(re.search(r'<th[^>]*>\s*(لعب|فاز|نقاط|له|عليه|خسر)', s))
    verb = 'ترتيب ونتايج' if has_std else 'جدول مباريات'
    new_title = '%s %s %s | Egy Basketball' % (verb, name, season)
    new_desc = '%s %s %s: كل المباريات والتواريخ والملاعب%s، محدّث بتاريخ 14 ديسمبر 2026.' % (
        verb, name, season, ' والترتيب المحسوب من النتايج' if has_std else '')
    t = re.findall(r'<title>([^<]*)', s)
    old_title = t[0] if t else ''
    did = []
    if not any(k in old_title for k in KW):
        s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % new_title.replace('&', '&amp;'), s, count=1)
        for pat in [r'(property="og:title" content=")[^"]*(")', r'(name="twitter:title" content=")[^"]*(")']:
            s = re.sub(pat, lambda m: m.group(1) + new_title.replace('"', '&quot;') + m.group(2), s, count=1)
        did.append('title')
    d = re.findall(r'name="description" content="([^"]*)"', s)
    if not d or not any(k in d[0] for k in KW):
        s = re.sub(r'(name="description" content=")[^"]*(")', lambda m: m.group(1) + new_desc.replace('"', '&quot;') + m.group(2), s, count=1)
        for pat in [r'(property="og:description" content=")[^"]*(")', r'(name="twitter:description" content=")[^"]*(")']:
            s = re.sub(pat, lambda m: m.group(1) + new_desc.replace('"', '&quot;') + m.group(2), s, count=1)
        did.append('desc')
    # demote extra H1s to H2
    hs = list(re.finditer(r'<h1([^>]*)>', s))
    if len(hs) > 1:
        out = s
        for m in reversed(hs[1:]):
            out = out[:m.start()] + '<h2' + m.group(1) + '>' + out[m.end():]
        out = out.replace('</h1>', '</h2>')
        # first h1's closing tag got converted too — restore it
        first = out.find('<h1')
        close = out.find('</h2>', first)
        out = out[:close] + '</h1>' + out[close + 5:]
        s = out
        did.append('h1')
    if did:
        changed += 1
        if APPLY: open(f, 'w', encoding='utf8').write(s)
        if changed <= 12: print('%-30s %s | %s' % (os.path.basename(f), ','.join(did), new_title[:70]))
print('changed', changed, 'of', len(files))
