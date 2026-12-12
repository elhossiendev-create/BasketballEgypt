# -*- coding: utf-8 -*-
"""Link the WBLA 2026 results page from every WBLA team page and every WBLA match page.
Marker block, idempotent. Usage: wbla_results_links.py ROOT"""
import glob, os, re, sys
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
AR=('<p class="wbres" style="margin:10px 0;font-size:15px"><a href="wbla-2026-results.html" '
    'style="color:#E8590C;font-weight:700">كل نتائج البطولة ←</a> · '
    '<a href="wbla-2026-standings.html" style="color:#E8590C;font-weight:700">ترتيب المجموعات ←</a> · '
    '<a href="wbla-2026.html" style="color:#E8590C;font-weight:700">صفحة البطولة ←</a></p>')
EN=('<p class="wbres" style="margin:10px 0;font-size:15px"><a href="en-wbla-2026-results.html" '
    'style="color:#E8590C;font-weight:700">All WBLA results ←</a> · '
    '<a href="en-wbla-2026-standings.html" style="color:#E8590C;font-weight:700">Group standings ←</a> · '
    '<a href="en-wbla-2026.html" style="color:#E8590C;font-weight:700">Tournament page ←</a></p>')
def do(path, block):
    s=open(path,encoding='utf-8').read()
    s=re.sub(r'<!--WBLARES-->.*?<!--/WBLARES-->','',s,flags=re.S)
    m=re.search(r'<h[123][ >]',s)
    if not m:
        print('skip (no heading):',path); return
    s=s[:m.start()]+'<!--WBLARES-->'+block+'<!--/WBLARES-->'+s[m.start():]
    open(path,'w',encoding='utf-8').write(s)
n=0
for f in sorted(glob.glob(ROOT+'/p/wbla-team-*.html'))+sorted(glob.glob(ROOT+'/p/wbla-match-*.html')):
    do(f,AR); n+=1
for f in sorted(glob.glob(ROOT+'/en/p/wbla-team-*.html'))+sorted(glob.glob(ROOT+'/en/p/wbla-match-*.html')):
    do(f,EN); n+=1
print('pages linked:',n)
