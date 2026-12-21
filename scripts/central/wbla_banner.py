# -*- coding: utf-8 -*-
"""Slim dismissible WBLA support bar on every site page (Arabic + English).
Idempotent via the <!--WBLA--> marker. Usage: wbla_banner.py ROOT [--dry]"""
import os, sys, re

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
REMOVE = '--remove' in sys.argv   # take the bar off every page and leave its place empty
SKIP_DIRS = ('/.git', '/_gen/', '/node_modules/', '/video/', '/img/', '/assets/')
SKIP_FILES = ('404.html', 'wbla-2026.html')

CSS = ("<style>.wb{display:flex;align-items:center;gap:10px;background:linear-gradient(90deg,#16233a 0%,#1B2A41 45%,#22334f 100%);color:#FFF4E8;"
       "border-bottom:4px solid #E8590C;box-shadow:inset 0 -1px 0 rgba(232,89,12,.35);padding:9px 12px;font-family:inherit;font-size:15px;font-weight:900;line-height:1.5;"
       "justify-content:center;position:relative}.wb a{color:#FFF4E8!important;font-weight:900;letter-spacing:.2px;text-decoration:none;"
       "display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:center;padding-inline-end:30px}"
       ".wb .go{background:#E8590C;border-radius:999px;padding:4px 14px;font-size:13px;font-weight:900;box-shadow:0 2px 6px rgba(232,89,12,.35);color:#fff!important;white-space:nowrap}"
       ".wb .x{position:absolute;inset-inline-end:8px;top:50%;transform:translateY(-50%);background:transparent;"
       "border:1px solid rgba(255,244,232,.45);color:#FFF4E8;border-radius:999px;width:26px;height:26px;line-height:1;"
       "font-size:16px;cursor:pointer;padding:0}"
       "@media(max-width:600px){.wb{font-size:12.5px;padding:6px 10px;flex-wrap:nowrap}.wb a{padding-inline-end:0;gap:6px;flex-wrap:nowrap}.wb .wb-v{display:none}.wb .go{display:none}.wb .x{position:static;transform:none;margin-inline-start:6px;flex:0 0 auto;width:24px;height:24px;font-size:14px}}</style>")

JS = ("<script>try{if(localStorage.getItem('wbx')==='1'){document.getElementById('wbwb').style.display='none'}}catch(e){}</script>")

def bar(pre, lang):
    if lang == 'en':
        inner = ("<a href='%swbla-2026.html'>Support Al Ahly at WBLA &mdash; 11-20 December<span class='wb-v'>, Al Ahly Hall, Gezira</span>"
                 "<span class='go'>Tournament page</span></a>") % pre
        d = "ltr"
    else:
        inner = ("<a href='%swbla-2026.html'>شجع الأهلي في <bdi>WBLA</bdi> — ١١ إلى ٢٠ ديسمبر<span class='wb-v'>، صالة الأهلي بالجزيرة</span>"
                 "<span class='go'>صفحة البطولة</span></a>") % pre
        d = "rtl"
    btn = ("<button class='x' type='button' aria-label='%s' onclick=\"var b=document.getElementById('wbwb');"
           "b.style.display='none';try{localStorage.setItem('wbx','1')}catch(e){}\">&#215;</button>") % ('Close' if lang == 'en' else 'إغلاق')
    return "<!--WBLA-->" + CSS + "<div class='wb' dir='%s' id='wbwb'>%s%s</div>" % (d, inner, btn) + JS + "<!--/WBLA-->"

changed = skipped = 0
for dp, dns, fns in os.walk(ROOT):
    rel_dir = '/' + os.path.relpath(dp, ROOT).replace('\\', '/').strip('.')
    if rel_dir == '/':
        rel_dir = ''
    if any(k.rstrip('/') in rel_dir for k in SKIP_DIRS):
        continue
    for fn in fns:
        if not fn.endswith('.html') or fn in SKIP_FILES:
            continue
        p = os.path.join(dp, fn)
        rel = '/' + os.path.relpath(p, ROOT).replace('\\', '/')
        if any(k in rel for k in SKIP_DIRS):
            continue
        try:
            s = open(p, encoding='utf-8', errors='surrogateescape').read()
        except Exception:
            continue
        if REMOVE:
            s2 = re.sub(r'<!--WBLA-->.*?<!--/WBLA-->', '', s, flags=re.S)
            if s2 != s:
                changed += 1
                if not DRY:
                    open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s2)
            else:
                skipped += 1
            continue
        if '<!--WBLA-->' in s:
            skipped += 1
            continue
        if len(s) < 1500 or '<body' not in s:
            skipped += 1
            continue
        head = s[:800]
        lang = 'en' if ('lang="en"' in head or "lang='en'" in head) else 'ar'
        if lang == 'ar' and ('lang="ar"' not in head and "lang='ar'" not in head):
            skipped += 1
            continue

        filedir = rel.rsplit('/', 1)[0]          # '' | '/p' | '/en' | '/en/p' | '/alex' ...
        depth = 0 if filedir in ('', '/') else filedir.count('/')
        pre = '' if filedir == '/p' else ('../' * depth + 'p/')
        m = re.search(r'<body[^>]*>', s)
        if not m:
            skipped += 1
            continue
        out = s[:m.end()] + bar(pre, lang) + s[m.end():]
        changed += 1
        if not DRY:
            open(p, 'w', encoding='utf-8', errors='surrogateescape').write(out)
print('banner added: %d | skipped: %d%s' % (changed, skipped, ' (dry)' if DRY else ''))
