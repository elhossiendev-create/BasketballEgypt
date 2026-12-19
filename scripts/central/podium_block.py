# -*- coding: utf-8 -*-
"""Render the podium (final placements) of a tournament on its stage pages from the podium table.
Idempotent via <!--PODIUM--> markers. Usage: podium_block.py ROOT TOURNAMENT_ID [TOURNAMENT_ID ...]
"""
import sys,os,re,sqlite3,html
ROOT=sys.argv[1]; TIDS=[int(x) for x in sys.argv[2:]]
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db')
NAMES={1:'البطل',2:'الوصيف',3:'المركز الثالث',4:'المركز الرابع'}
for t in TIDS:
    rows=c.execute("select rank,team_name,note from podium where tournament_id=? order by rank",(t,)).fetchall()
    if not rows: print('no podium',t); continue
    blk='<!--PODIUM--><h2>المراكز النهائية</h2><ul style="font-size:17px;line-height:1.9">'
    for rank,name,note in rows:
        blk+='<li><b>%s:</b> %s%s</li>'%(E(NAMES.get(rank,'المركز %s'%rank)),E(name or ''),(' — '+E(note)) if note else '')
    blk+='</ul><!--/PODIUM-->'
    stages=[r[0] for r in c.execute("select distinct stage_id from matches where tournament_id=? and stage_id is not null",(t,))]
    for st in stages:
        fp=os.path.join(ROOT,'p','st-%d.html'%st)
        if not os.path.exists(fp): continue
        s=open(fp,encoding='utf8').read()
        if '<!--PODIUM-->' in s: s=re.sub(r'<!--PODIUM-->.*?<!--/PODIUM-->',lambda m:blk,s,flags=re.S)
        else:
            i=s.find('<h2>المباريات')
            s=s[:i]+blk+s[i:] if i>0 else s+blk
        open(fp,'w',encoding='utf8').write(s); print('podium',fp)
