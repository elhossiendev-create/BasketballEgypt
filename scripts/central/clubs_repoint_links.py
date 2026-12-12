# -*- coding: utf-8 -*-
"""Point every internal link at a club's canonical page: href="club-c<id>.html" becomes the club's
slug page wherever one exists (the numeric page stays as a noindex stub). Idempotent.
Usage: clubs_repoint_links.py ROOT"""
import glob, json, os, re, sys
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
M=json.load(open('/tmp/central/club_slug_map.json'))
changed=0; hits=0
for f in glob.glob(ROOT+'/**/*.html', recursive=True):
    base=os.path.basename(f)
    s=open(f,encoding='utf-8',errors='ignore').read()
    o=s
    for cid,slug in M.items():
        if base=='club-c%s.html'%cid:   # the stub itself keeps pointing at its canonical
            continue
        pat=r'(href=["\']?)club-c%s\.html' % cid
        s,n=re.subn(pat, lambda m: m.group(1)+slug, s)
        hits+=n
    if s!=o:
        open(f,'w',encoding='utf-8').write(s); changed+=1
print('links repointed',hits,'in',changed,'files')
