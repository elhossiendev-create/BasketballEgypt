# -*- coding: utf-8 -*-
"""Materialise the _redirects map as real pages on GitHub Pages.

_redirects is honoured by Cloudflare Pages but ignored by GitHub Pages, so an old URL that only
lives in that map still answers 404 on the GitHub-hosted domain. For every source path in the map
that has no file, write a tiny HTML stub that redirects to the mapped target (meta refresh +
canonical + a visible link), so the old URL works on both hosts. Existing files are never touched,
so the script is safe to run on every build.

Usage: redirect_stubs.py [ROOT] [--apply]
"""
import os, sys, html

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
SITE = 'https://egybasketball.com'

TPL = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>تحويل — Egy Basketball</title>
<link rel="canonical" href="{site}{dst}">
<meta name="robots" content="noindex,follow">
<meta http-equiv="refresh" content="0; url={dst}">
</head><body style="font-family:system-ui;text-align:center;padding:40px">
<p>الصفحة اتنقلت. لو مافتحتش لوحدها <a href="{dst}">اضغط هنا</a>.</p>
</body></html>
"""

TPL_EN = """<!DOCTYPE html>
<html lang="en" dir="ltr"><head><meta charset="utf-8">
<title>Redirect — Egy Basketball</title>
<link rel="canonical" href="{site}{dst}">
<meta name="robots" content="noindex,follow">
<meta http-equiv="refresh" content="0; url={dst}">
</head><body style="font-family:system-ui;text-align:center;padding:40px">
<p>This page has moved. If it does not open by itself <a href="{dst}">tap here</a>.</p>
</body></html>
"""

made = skipped = 0
for line in open(os.path.join(ROOT, '_redirects'), encoding='utf8'):
    parts = line.split()
    if len(parts) < 2 or not parts[0].startswith('/'):
        continue
    src, dst = parts[0], parts[1]
    if dst.startswith('http') or parts[-1] not in ('301', '302') and len(parts) > 2:
        continue
    path = src.lstrip('/')
    if os.path.exists(os.path.join(ROOT, path)):
        skipped += 1
        continue
    if '.' not in os.path.basename(path):
        continue          # extensionless URLs cannot be served as HTML files
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    if APPLY:
        tpl = TPL_EN if path.startswith('en/') else TPL
        open(full, 'w', encoding='utf8').write(tpl.format(site=SITE, dst=dst))
    made += 1
print('redirect_stubs: %d stub(s) %s, %d source(s) already had a file'
      % (made, 'written' if APPLY else '(dry run)', skipped))
