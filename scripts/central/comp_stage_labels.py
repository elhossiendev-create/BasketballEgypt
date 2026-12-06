# -*- coding: utf-8 -*-
"""Refresh the competition label inside existing shared match cards on c-*.html and t-*.html pages
from the central DB (match id from data-mu -> tournament + stage via match_card.label_for).
Idempotent, structure-preserving: only the label text inside <small> is rewritten. usage: comp_stage_labels.py ROOT"""
import re,os,sys,sqlite3,html
sys.path.insert(0,'/tmp/central')
import match_card as MC
MC.load_stages()
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
c=sqlite3.connect('/tmp/central/multi_v3.db')
ML={}  # match id -> label
for mid,tid,sid in c.execute("select id,tournament_id,stage_id from matches"):
    lab=MC.label_for(tid,sid)
    if lab: ML[mid]=lab
A=re.compile(r'(<div class="mc" data-mu="m-(\d+)\.html"><small><a href="m-\d+\.html">)([^|<]{2,120}?)( \| )')
B=re.compile(r'(<div class="mc" data-mu="m-(\d+)\.html"><small><a href="[^"]*c-[^"]*\.html">)([^<]{2,120}?)(</a>)')
n_pg=n_ch=0
for d in (ROOT+'/p',):
    for p in sorted(os.listdir(d)):
        if not (re.match(r'(c|t)-.+\.html$',p)): continue
        f=os.path.join(d,p); s=open(f,encoding='utf8').read(); o=s; ch=0
        def rep(m):
            global ch
            lab=ML.get(int(m.group(2)))
            if not lab or m.group(3)==lab: return m.group(0)
            ch+=1; return m.group(1)+lab+m.group(4)
        s=A.sub(rep,s); s=B.sub(rep,s)
        if s!=o:
            open(f,'w',encoding='utf8').write(s); n_pg+=1; n_ch+=ch
print('stage labels refreshed: pages',n_pg,'cards',n_ch)
