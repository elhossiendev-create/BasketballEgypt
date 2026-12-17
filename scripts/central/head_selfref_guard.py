# -*- coding: utf-8 -*-
"""Every page must describe itself in its head.

Pages built by reusing another page's shell inherit that page's identity: canonical, og:url,
JSON-LD WebPage (name/description/url) and the last BreadcrumbList item pointing at the shell's
page. This guard rewrites those fields to the page's own URL, keeping the page's own title and
description. Canonical links that deliberately point at another live page (duplicate/alias pages)
are left alone. Idempotent.

Usage: head_selfref_guard.py [ROOT] [--check]
"""
import glob, io, json, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--check' not in sys.argv
SITE = 'https://egybasketball.com/'

def self_url(f):
    return SITE + f[len(ROOT) + 1:]

def exists(url):
    if not url.startswith(SITE):
        return False
    return os.path.exists(ROOT + '/' + url[len(SITE):].split('?')[0])

alias = broken = fixed = nocon = kw = 0
for f in sorted(glob.glob(ROOT + '/p/*.html') + glob.glob(ROOT + '/en/p/*.html') + glob.glob(ROOT + '/fr/p/*.html')):
    s = io.open(f, encoding='utf-8', errors='ignore').read()
    orig = s
    me = self_url(f)
    mc = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    canon = mc.group(1) if mc else None
    if canon and canon.rstrip('/') != me.rstrip('/') and exists(canon):
        alias += 1
        if APPLY and 'name="keywords"' in s:
            s2 = re.sub(r'<meta[^>]*name=["\']keywords["\'][^>]*>', '', s, flags=re.I)
            if s2 != s:
                io.open(f, 'w', encoding='utf-8').write(s2); kw += 1
        continue
    if canon and canon.rstrip('/') != me.rstrip('/') and not exists(canon):
        s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + me + m.group(2), s, count=1)
        broken += 1
    title = re.search(r'<title>(.*?)</title>', s, re.S)
    title = title.group(1).replace('| Egy Basketball', '').strip() if title else ''
    desc = re.search(r'<meta name="description" content="([^"]*)"', s)
    desc = desc.group(1) if desc else ''

    def fix_ld(m):
        try:
            j = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        items = j if isinstance(j, list) else [j]
        for it in items:
            if not isinstance(it, dict):
                continue
            if it.get('@type') == 'WebPage' and it.get('url', '').rstrip('/') != me.rstrip('/'):
                it['url'] = me
                if title: it['name'] = title
                if desc: it['description'] = desc
            if it.get('@type') == 'BreadcrumbList':
                els = it.get('itemListElement') or []
                if els and isinstance(els[-1], dict) and els[-1].get('item', '').rstrip('/') != me.rstrip('/'):
                    els[-1]['item'] = me
                    if title: els[-1]['name'] = title
        return '<script type="application/ld+json">%s</script>' % json.dumps(j, ensure_ascii=False)

    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, s, flags=re.S)
    if not canon:
        if '<head>' in s:
            s = s.replace('<head>', '<head><link rel="canonical" href="%s">' % me, 1)
            nocon += 1
    if re.search(r'<meta[^>]*name=["\']keywords["\'][^>]*>', s, flags=re.I):
        s = re.sub(r'<meta[^>]*name=["\']keywords["\'][^>]*>', '', s, flags=re.I)
        kw += 1
    if re.search(r'<meta property="og:url" content="([^"]*)"', s):
        s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + me + m.group(2), s, count=1)
    if s != orig:
        fixed += 1
        if APPLY:
            io.open(f, 'w', encoding='utf-8').write(s)
print('head_selfref_guard: %d heads fixed, %d broken canonicals repointed, %d self-canonicals added, '
      '%d keyword metas removed, %d alias pages skipped%s'
      % (fixed, broken, nocon, kw, alias, '' if APPLY else ' (check only)'))
