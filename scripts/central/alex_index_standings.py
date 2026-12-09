# -*- coding: utf-8 -*-
"""Put the current standings of each Alexandria age index page (p/s-alexandria-u14|u16|u18.html) inline,
so a visitor sees a real table instead of a link to the old archive. Table = every group of the latest stage
that has finished matches (points win 2 / loss 1, walkover loss 0). Idempotent (marker block). Usage: alex_index_standings.py ROOT"""
import sqlite3,re,os,sys,html,datetime
from collections import defaultdict
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
E=lambda s:html.escape(str(s),quote=True)
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
PAGES={'s-alexandria-u14.html':[('ناشئين',2,'boys'),('ناشئات',4,'girls')],
       's-alexandria-u16.html':[('ناشئين',6,'boys'),('ناشئات',8,'girls')],
       's-alexandria-u18.html':[('ناشئين',10,'boys'),('ناشئات',12,'girls')]}
slug={}
for r in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
    if r[1] and r[0] not in slug and os.path.exists(R+'/p/'+r[1]): slug[r[0]]=r[1]
# legacy alex team pages: the same club row is used in the boys and the girls league,
# so the page is picked by the section gender and a page of the other gender is never used
OVERRIDE={(158,'boys'):'t-alex-smouha-u18-boys.html',(158,'girls'):'t-alex-smouha-u18-girls.html'}
def tl(tid,name,sex='boys'):
    sl=OVERRIDE.get((tid,sex)) or slug.get(tid)
    if sl and ((sex=='boys' and 'girls' in sl) or (sex=='girls' and 'boys' in sl)): sl=None
    return '<a class="tl" href="%s">%s</a>'%(sl,E(name)) if sl else E(name)
def stage_of(t):
    """latest stage (highest ordinal) that has finished matches with a score"""
    r=c.execute("""select st.id from stages st join matches m on m.stage_id=st.id
        where st.tournament_id=? and m.status='finished' and m.score_a is not null
        group by st.id order by max(coalesce(m.match_date,'')) desc, st.ordinal desc limit 1""",(t,)).fetchone()
    return r[0] if r else None
def table(gid=None,stage=None,sex='boys'):
    if stage is not None:
        ms=c.execute("""select team_a_id a,team_b_id b,score_a x,score_b y,is_walkover w from matches
            where stage_id=? and status='finished' and score_a is not null""",(stage,)).fetchall()
        gt=c.execute("select distinct team_a_id from matches where stage_id=? union select distinct team_b_id from matches where stage_id=?",(stage,stage)).fetchall()
    else:
        ms=c.execute("""select team_a_id a,team_b_id b,score_a x,score_b y,is_walkover w from matches
            where group_id=? and status='finished' and score_a is not null""",(gid,)).fetchall()
        gt=c.execute("select team_id from group_teams where group_id=?",(gid,)).fetchall()
    if not ms: return ''
    T=defaultdict(lambda:[0,0,0,0,0,0])
    for m in ms:
        a,b,x,y,w=m['a'],m['b'],m['x'],m['y'],m['w']
        if x==y: continue
        for t in (a,b): T[t]
        T[a][3]+=x; T[a][4]+=y; T[b][3]+=y; T[b][4]+=x
        T[a][0]+=1; T[b][0]+=1
        win,lose=(a,b) if x>y else (b,a)
        T[win][1]+=1; T[win][5]+=2; T[lose][2]+=1; T[lose][5]+=0 if w else 1
    for r in gt: T[r[0]]
    names={r[0]:r[1] for r in c.execute("select id,name_ar from teams")}
    order=sorted(T.items(),key=lambda kv:(-kv[1][5],-(kv[1][3]-kv[1][4]),-kv[1][3]))
    TD='border:1px solid #bbb;padding:4px'
    h='<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'+''.join('<th style="%s;background:#eee">%s</th>'%(TD,t) for t in ('#','الفريق','لعب','فوز','خسارة','نقاط'))+'</tr></thead><tbody>'
    for i,(tid,v) in enumerate(order,1):
        h+='<tr><td style="%s">%d</td><td style="%s">%s</td>'%(TD,i,TD,tl(tid,names.get(tid,''),sex))
        h+=''.join('<td style="%s">%s</td>'%(TD,v[k] if k!=5 else '<b>%d</b>'%v[5]) for k in (0,1,2,5))+'</tr>'
    return h+'</tbody></table></div>'
def block(t,sex='boys'):
    sid=stage_of(t)
    if not sid: return ''
    nm=c.execute("select coalesce(display_ar,name_ar) from stages where id=?",(sid,)).fetchone()[0]
    out=''
    for g in c.execute("select id,name_ar from groups where stage_id=? order by ordinal,id",(sid,)).fetchall():
        tb=table(g['id'],sex=sex)
        if tb: out+='<h3 style="margin:12px 0 4px;font-size:16px;color:#E8590C">%s — %s</h3>'%(E(nm),E(g['name_ar']))+tb
    if not out:
        tb=table(stage=sid,sex=sex)
        if tb: out='<h3 style="margin:12px 0 4px;font-size:16px;color:#E8590C">%s</h3>'%E(nm)+tb
    return out
n=0
for fn,secs in PAGES.items():
    p=R+'/p/'+fn
    if not os.path.exists(p): continue
    s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--ALXST-->.*?<!--/ALXST-->','',s,flags=re.S)
    for label,t,sex in secs:
        blk=block(t,sex)
        if not blk: continue
        # insert right after the "<h2><a class="tl" href="../alex/p/X.html">LABEL</a></h2><p>…</p>" of this section
        pat=re.compile(r'(<h2><a class="tl" href="\.\./alex/p/[^"]+">'+re.escape(label)+r'</a></h2><p>.*?</p>)',re.S)
        m=pat.search(s)
        if not m: continue
        s=s[:m.end()]+'<!--ALXST--><div style="margin:6px 0 14px">'+blk+'</div><!--/ALXST-->'+s[m.end():]
    open(p,'w',encoding='utf8').write(s); n+=1
print('index standings injected',n)
