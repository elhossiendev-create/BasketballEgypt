# -*- coding: utf-8 -*-
"""Social meta for the English pages: fill what is missing and (with --sync) bring existing
og:title / og:description / twitter:title / twitter:description back in line with each page's
own <title> and description meta.

Values come only from the page itself. A page with no description is left alone (nothing invented).
Idempotent. Usage: en_social_meta.py ROOT [--apply] [--sync]
"""
import glob, html, io, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
SYNC = '--sync' in sys.argv

DESC0 = re.compile(r'<meta data-seo="1" name="description" content="([^"]*)"')
DESC = re.compile(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']', re.I)
DESC2 = re.compile(r'<meta[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']description["\']', re.I)
TITLE = re.compile(r'<title[^>]*>(.*?)</title>', re.S | re.I)
TAGS = (('property', 'og:title'), ('property', 'og:description'),
        ('name', 'twitter:title'), ('name', 'twitter:description'))


def esc(v):
    # inside a double-quoted attribute only & and " need escaping; keep apostrophes as they are
    return html.unescape(v).strip().replace('&', '&amp;').replace('"', '&quot;')


def find_tag(s, attr, name):
    for m in re.finditer(r'<meta[^>]*>', s, re.I):
        tag = m.group(0)
        if re.search(r'%s=["\']%s["\']' % (attr, re.escape(name)), tag, re.I):
            return m.start(), m.end(), tag
    return None


def set_content(tag, value):
    # the site's meta tags are double-quoted; replace the whole value, not just up to an apostrophe
    if 'content="' in tag:
        return re.sub(r'(content=")[^"]*(")', lambda m: m.group(1) + value + m.group(2), tag, count=1)
    return re.sub(r"(content=')[^']*(')", lambda m: m.group(1) + value + m.group(2), tag, count=1)


files = sorted(glob.glob(ROOT + '/en/*.html') + glob.glob(ROOT + '/en/p/*.html'))
if SYNC:
    files = sorted(set(glob.glob(ROOT + '/p/*.html') + files))

added = synced = already = skipped = 0
for f in files:
    s = io.open(f, encoding='utf-8', errors='ignore').read()
    if 'http-equiv="refresh"' in s[:2000] or "http-equiv='refresh'" in s[:2000]:
        skipped += 1
        continue
    t = TITLE.search(s)
    d = DESC0.search(s) or DESC.search(s) or DESC2.search(s)
    if not t or not d:
        skipped += 1
        continue
    # copy the page's own values verbatim so the og/twitter tags match the page exactly
    title, desc = t.group(1).strip(), d.group(1)
    if not title or not desc:
        skipped += 1
        continue
    orig = s
    for attr, name in TAGS:
        value = title if name.endswith('title') else desc
        hit = find_tag(s, attr, name)
        if hit:
            if SYNC:
                st, en, tag = hit
                new = set_content(tag, value)
                if new != tag:
                    s = s[:st] + new + s[en:]
        else:
            s = s.replace('</head>', '<meta %s="%s" content="%s">' % (attr, name, value) + '</head>', 1)
            added += 1
    if not find_tag(s, 'name', 'twitter:card'):
        card = 'summary_large_image' if find_tag(s, 'property', 'og:image') else 'summary'
        s = s.replace('</head>', '<meta name="twitter:card" content="%s">' % card + '</head>', 1)
    if s == orig:
        already += 1
    else:
        synced += 1
        if APPLY:
            io.open(f, 'w', encoding='utf-8').write(s)

print('en_social_meta: %s %d pages (%d tags added), already complete %d, skipped %d'
      % ('updated' if APPLY else 'would update', synced, added, already, skipped))
