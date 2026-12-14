# -*- coding: utf-8 -*-
"""One page per match: p/m-<id>.html is the canonical Arabic match page, and the older
p/wbla-match-<id>.html becomes a permanent redirect to it (owner via Main, 2026-12-14).
Internal links and the sitemap are pointed at the canonical page.

GitHub Pages cannot send a real 301, so the old page keeps a canonical link to the new one,
a 0-second meta refresh and a visible link; robots stays "follow" so the redirect is picked up.

Usage: wbla_match_redirects.py ROOT [--dry]
"""
import glob, io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
BASE = 'https://egybasketball.com'


def stub(new_rel, title):
    url = BASE + '/' + new_rel
    return ("<!DOCTYPE html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>"
            "<title>%s</title><link rel=\"canonical\" href=\"%s\"><meta name=\"robots\" content=\"follow\">"
            "<meta http-equiv=\"refresh\" content=\"0; url=%s\">"
            "<script>location.replace(\"%s\");</script>"
            "<style>body{font-family:system-ui,sans-serif;background:#FFF4E8;color:#1B2A41;text-align:center;padding:60px 20px}"
            "a{color:#E8590C;font-weight:700}</style></head><body>"
            "<p>صفحة المباراة بقت على العنوان الجديد.</p><p><a href=\"%s\">افتح صفحة المباراة</a></p>"
            "</body></html>") % (title, url, url, url, url)


changed = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'p', 'wbla-match-*.html'))):
    mid = re.search(r'wbla-match-(\d+)\.html$', f).group(1)
    new = os.path.join(ROOT, 'p', 'm-%s.html' % mid)
    if not os.path.exists(new):
        continue
    s = io.open(f, encoding='utf8').read()
    if 'canonical" href="%s/p/m-%s.html"' % (BASE, mid) in s and 'http-equiv="refresh"' in s:
        continue
    if not DRY:
        io.open(f, 'w', encoding='utf8').write(stub('p/m-%s.html' % mid, 'صفحة المباراة m-%s' % mid))
    changed += 1
print('redirect stubs:', changed)

# internal links -> canonical page (Arabic pages only; the English tree has its own match page)
fixed = 0
for f in glob.glob(os.path.join(ROOT, 'p', '*.html')) + [os.path.join(ROOT, 'index.html')]:
    if not os.path.exists(f) or os.path.basename(f).startswith('wbla-match-'):
        continue
    s = io.open(f, encoding='utf8').read()
    s2 = re.sub(r'(href=")wbla-match-(\d+)\.html(")', r'\1m-\2.html\3', s)
    s2 = re.sub(r'(href=")(?:\.\./)?p/wbla-match-(\d+)\.html(")', r'\1p/m-\2.html\3', s2)
    if s2 != s:
        fixed += 1
        if not DRY:
            io.open(f, 'w', encoding='utf8').write(s2)
print('pages relinked:', fixed)

# sitemap
sp = os.path.join(ROOT, 'sitemap-pages.xml')
if os.path.exists(sp):
    s = io.open(sp, encoding='utf8').read()
    s2 = s.replace('/p/wbla-match-', '/p/m-')
    if s2 != s and not DRY:
        io.open(sp, 'w', encoding='utf8').write(s2)
    print('sitemap entries rewritten:', s.count('/p/wbla-match-'))
