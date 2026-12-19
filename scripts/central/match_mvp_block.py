# -*- coding: utf-8 -*-
"""Add a «نجم المباراة / أفضل الهدافين / أعلى تقييم» block to a match page and its box page,
computed only from the stored box_scores rows (never from the sheet's printed totals).
Usage: match_mvp_block.py ROOT MATCH_ID [MATCH_ID ...]
"""
import sys,os,re,sqlite3,html
ROOT=sys.argv[1]; IDS=[int(x) for x in sys.argv[2:]]
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
def rows(mid):
    out={}
    for r in c.execute("select team_id,name_ar,pts,trb,ast,st,blk,eff,minutes from box_scores where match_id=? and row_type='player' and name_ar is not null",(mid,)):
        out.setdefault(r['team_id'],[]).append(dict(r))
    return out
def team_name(tid): 
    r=c.execute("select name_ar from teams where id=?",(tid,)).fetchone(); return r[0] if r else str(tid)
def block(mid):
    data=rows(mid)
    if not data: return ''
    parts=[]; mvp=None
    for tid,pl in data.items():
        top=sorted(pl,key=lambda x:(-(x['pts'] or 0),-(x['eff'] or 0)))[:3]
        be=sorted(pl,key=lambda x:-(x['eff'] or 0))[:3]
        parts.append((tid,top,be))
        for x in pl:
            if mvp is None or (x['eff'] or 0)>(mvp[1]['eff'] or 0): mvp=(tid,x)
    tid,x=mvp
    h=('<h2>نجم المباراة</h2><p><b>%s</b> (%s): %s نقطة، %s متابعة، %s تمريرة — تقييم %s.</p>'%(
        E(x['name_ar']),E(team_name(tid)),x['pts'],x['trb'],x['ast'],x['eff']))
    for tid,top,be in parts:
        h+='<p><b>%s</b> — أفضل الهدافين: '%E(team_name(tid))
        h+=' · '.join('%s %s'%(E(p['name_ar']),p['pts']) for p in top)
        h+=' | أعلى تقييم: '+' · '.join('%s %s'%(E(p['name_ar']),p['eff']) for p in be)+'</p>'
    return '<!--MVP-->'+h+'<!--/MVP-->'
for mid in IDS:
    blk=block(mid)
    if not blk: print('no box',mid); continue
    for p in ('p/m-%d.html'%mid,'p/box-%d.html'%mid):
        fp=os.path.join(ROOT,p)
        if not os.path.exists(fp): continue
        s=open(fp,encoding='utf8').read()
        if '<!--MVP-->' in s: s=re.sub(r'<!--MVP-->.*?<!--/MVP-->',lambda m:blk,s,flags=re.S)
        else:
            i=s.find('<h2>')
            s=s[:i]+blk+s[i:] if i>0 else s+blk
        open(fp,'w',encoding='utf8').write(s); print('mvp block',p)
