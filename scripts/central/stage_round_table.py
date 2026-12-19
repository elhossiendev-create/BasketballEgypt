# -*- coding: utf-8 -*-
"""Compute and inject a standings table for a stage that has no group rows (a final round robin),
straight from that stage's finished matches. Idempotent via <!--SRT--> markers.
Egyptian points: win 2, loss 1; order: points, then head-to-head between tied teams, then overall diff.
Usage: stage_round_table.py ROOT STAGE_ID [STAGE_ID ...]
"""
import sys,os,re,sqlite3,html
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
STAGES=[int(x) for x in sys.argv[2:]]
DB='/tmp/central/multi_v3.db'
E=html.escape
c=sqlite3.connect(DB)
slug={}
for tid,sl in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
    if sl and tid not in slug and os.path.exists(ROOT+'/p/'+sl): slug[tid]=sl
def table(stage):
    ms=c.execute("""select team_a_id,team_b_id,score_a,score_b from matches
      where stage_id=? and status='finished' and score_a is not null and score_b is not null""",(stage,)).fetchall()
    if not ms: return ''
    S={}
    names=dict(c.execute("select id,name_ar from teams"))
    h2h={}
    for a,b,sa,sb in ms:
        for t in (a,b):
            S.setdefault(t,dict(p=0,w=0,l=0,pf=0,pa=0,pts=0))
        S[a]['p']+=1; S[b]['p']+=1
        S[a]['pf']+=sa; S[a]['pa']+=sb; S[b]['pf']+=sb; S[b]['pa']+=sa
        if sa>sb: S[a]['w']+=1; S[a]['pts']+=2; S[b]['l']+=1; S[b]['pts']+=1; win,los=a,b
        else: S[b]['w']+=1; S[b]['pts']+=2; S[a]['l']+=1; S[a]['pts']+=1; win,los=b,a
        h2h[(win,los)]=h2h.get((win,los),0)+1
    order=sorted(S,key=lambda t:(-S[t]['pts'], -(S[t]['pf']-S[t]['pa']), -S[t]['pf']))
    # head-to-head pass for teams level on points
    out=[];i=0
    while i<len(order):
        j=i
        while j+1<len(order) and S[order[j+1]]['pts']==S[order[i]]['pts']: j+=1
        grp=order[i:j+1]
        if len(grp)>1:
            grp=sorted(grp,key=lambda t:(-sum(1 for u in grp if u!=t and h2h.get((t,u),0)>h2h.get((u,t),0)),
                                         -(S[t]['pf']-S[t]['pa'])))
        out+=grp; i=j+1
    rows=''
    for n,t in enumerate(out,1):
        d=S[t]; nm=names.get(t,str(t)); pg=slug.get(t)
        link='<a href="%s">%s</a>'%(pg,E(nm)) if pg else E(nm)
        rows+=('<tr><td style="padding:6px;border-bottom:1px solid #ddd">%d</td><td style="padding:6px;border-bottom:1px solid #ddd">%s</td>'
               '<td style="padding:6px;border-bottom:1px solid #ddd">%d</td><td style="padding:6px;border-bottom:1px solid #ddd">%d</td>'
               '<td style="padding:6px;border-bottom:1px solid #ddd">%d</td><td style="padding:6px;border-bottom:1px solid #ddd">%d</td>'
               '<td style="padding:6px;border-bottom:1px solid #ddd">%d</td><td style="padding:6px;border-bottom:1px solid #ddd">%d</td>'
               '<td style="padding:6px;border-bottom:1px solid #ddd;font-weight:800">%d</td></tr>')%(
               n,link,d['p'],d['w'],d['l'],d['pf'],d['pa'],d['pf']-d['pa'],d['pts'])
    return ('<!--SRT--><h2>جدول الترتيب</h2><table style="border-collapse:collapse;width:100%;font-size:14px" dir="rtl">'
            '<tr style="background:#FFF4E8"><th style="padding:6px;text-align:right">#</th><th style="padding:6px;text-align:right">الفريق</th>'
            '<th style="padding:6px">لعب</th><th style="padding:6px">فوز</th><th style="padding:6px">خسارة</th>'
            '<th style="padding:6px">له</th><th style="padding:6px">عليه</th><th style="padding:6px">الفارق</th><th style="padding:6px">النقاط</th></tr>'
            +rows+'</table><!--/SRT-->')
for st in STAGES:
    fp=os.path.join(ROOT,'p','st-%d.html'%st)
    if not os.path.exists(fp): print('skip',st); continue
    blk=table(st)
    if not blk: print('no matches',st); continue
    s=open(fp,encoding='utf8').read()
    if '<!--SRT-->' in s: s=re.sub(r'<!--SRT-->.*?<!--/SRT-->',lambda m:blk,s,flags=re.S)
    else:
        i=s.find('<h2>المباريات')
        s=s[:i]+blk+s[i:] if i>0 else s+blk
    open(fp,'w',encoding='utf8').write(s); print('table written',st)
