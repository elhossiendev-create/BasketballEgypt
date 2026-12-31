# -*- coding: utf-8 -*-
"""One standings table per group on a stage page: drop a duplicate table that sits directly after
another one (a wrapper table plus an older copy left by an earlier generator run).
Idempotent. Usage: dedupe_stage_tables_2026_12_31.py [ROOT] [--apply]
"""
import io, os, re, sys
ARGS=[a for a in sys.argv[1:] if not a.startswith('--')]
ROOT=(ARGS[0] if ARGS else '/tmp/gm').rstrip('/')
APPLY='--apply' in sys.argv
PAT=re.compile(r'((?:<div class="gt-wrap">\s*)?<table.*?</table>(?:\s*</div>)?)(\s*)((?:<div class="gt-wrap">\s*)?<table.*?</table>(?:\s*</div>)?)',re.S)
n=0
for fn in sorted(os.listdir(os.path.join(ROOT,'p'))):
    if not re.fullmatch(r'st-\d+\.html',fn): continue
    p=os.path.join(ROOT,'p',fn); s=io.open(p,encoding='utf8').read()
    prev=None
    while prev!=s:
        prev=s
        s=PAT.sub(lambda m: m.group(1)+m.group(2), s)
    if prev!=io.open(p,encoding='utf8').read():
        n+=1
        if APPLY: io.open(p,'w',encoding='utf8').write(s)
print('stage pages cleaned:',n,'| applied' if APPLY else '| dry run')
