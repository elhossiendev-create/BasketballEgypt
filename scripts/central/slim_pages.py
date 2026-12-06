# -*- coding: utf-8 -*-
"""Move site-common inline <style> blocks to cached external files (assets/shell-<hash>.css).
Only blocks that are byte-identical in >=80% of all html pages, >=1KB, and not data-ng blocks.
Idempotent: replaced blocks are not found again; asset filenames are content-hashed. Usage: slim_pages.py ROOT"""
import re,glob,hashlib,collections,os,sys
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sty=re.compile(r'<style[^>]*>.*?</style>',re.S)
files=[f for f in glob.glob(ROOT+'/**/*.html',recursive=True) if '/.git/' not in f]
cnt=collections.Counter(); size={}; blk={}
for f in files:
    s=open(f,encoding='utf8').read()
    seen=set()
    for b in sty.findall(s):
        h=hashlib.md5(b.encode('utf8')).hexdigest()
        if h in seen: continue
        seen.add(h); cnt[h]+=1; size[h]=len(b.encode('utf8')); blk.setdefault(h,b)
n=len(files)
common=[h for h in cnt if cnt[h]>=0.8*n and size[h]>=1024 and 'data-ng' not in blk[h][:120]]
os.makedirs(ROOT+'/assets',exist_ok=True)
repl={}
for h in common:
    b=blk[h]
    inner=b[b.find('>')+1:b.rfind('</style>')]
    fn='shell-%s.css'%h[:8]
    fp=ROOT+'/assets/'+fn
    if not os.path.exists(fp) or open(fp,encoding='utf8').read()!=inner:
        open(fp,'w',encoding='utf8').write(inner)
    repl[b]='<link rel="stylesheet" href="/assets/%s">'%fn
# regenerated pages: also externalize any block whose inner content equals an already-published shell css
inner_map={}
for fp in glob.glob(ROOT+'/assets/shell-*.css'):
    inner_map[open(fp,encoding='utf8').read()]=os.path.basename(fp)
def _sub(m):
    b=m.group(0)
    inner=b[b.find('>')+1:b.rfind('</style>')]
    fn=inner_map.get(inner)
    return '<link rel="stylesheet" href="/assets/%s">'%fn if fn else b
changed=0; saved=0
for f in files:
    s=open(f,encoding='utf8').read(); s2=s
    for b,link in repl.items():
        if b in s2: s2=s2.replace(b,link)
    if inner_map: s2=sty.sub(_sub,s2)
    if s2!=s:
        saved+=len(s.encode('utf8'))-len(s2.encode('utf8'))
        open(f,'w',encoding='utf8').write(s2); changed+=1
print('slim: %d blocks externalized, %d pages changed, %.1f MB saved'%(len(common),changed,saved/1048576))
