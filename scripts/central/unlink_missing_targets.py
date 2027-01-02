#!/usr/bin/env python3
"""Broken-link rule, final pass: any <a href="relative.html"> whose target file does not exist is
unwrapped into its inner text/HTML (the label and score stay, the dead link goes).
Run last in the build, after every generator. Idempotent.

Usage: unlink_missing_targets.py /tmp/gm [--apply]
"""
import io, os, re, sys, glob
from urllib.parse import unquote

root = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
apply = '--apply' in sys.argv

A = re.compile(r'<a\b([^>]*?)href="([^"#?]+\.html)"([^>]*)>(.*?)</a>', re.S | re.I)

fixed = 0
files = 0
SKIP = ('scripts', 'templates', 'node_modules', '.git')
for path in glob.glob(os.path.join(root, '**', '*.html'), recursive=True):
    rel = os.path.relpath(path, root).split(os.sep)
    if rel[0] in SKIP:
        continue
    try:
        s = io.open(path, encoding='utf8').read()
    except Exception:
        continue
    if '.html"' not in s:
        continue
    base = os.path.dirname(path)
    out = s
    n = 0
    for m in list(A.finditer(s)):
        href = m.group(2)
        if href.startswith(('http://', 'https://', '//', 'mailto:', 'tel:', 'javascript:', 'data:')):
            continue
        h = unquote(href)
        target = os.path.normpath(os.path.join(root, h.lstrip('/'))) if h.startswith('/') else os.path.normpath(os.path.join(base, h))
        if os.path.exists(target):
            continue
        out = out.replace(m.group(0), m.group(4), 1)
        n += 1
    # data-mu="m-N.html" بتخلي الكارت يدوس وينقل — لو الصفحة مش موجودة (توليد صفحات الماتشات موقوف)
    # بنشيل الأتريبيوت نفسه والكارت بيفضل بكل بياناته من غير دوسة تودّي 404
    for mm in list(re.finditer(r'\s+data-mu="([^"]+\.html)"', out)):
        h = unquote(mm.group(1))
        # mx.js بيبني العنوان /p/<data-mu>، فالملف المقصود دايمًا تحت p/ مهما كان مكان الكارت
        target = os.path.normpath(os.path.join(root, 'p', h.lstrip('/')))
        if os.path.exists(target):
            continue
        out = out.replace(mm.group(0), '', 1)
        n += 1
    if n:
        fixed += n
        files += 1
        if apply:
            io.open(path, 'w', encoding='utf8').write(out)
print(f'unlink_missing_targets: unwrapped {fixed} dead link(s) in {files} file(s)' + ('' if apply else ' [dry-run]'))
