# -*- coding: utf-8 -*-
"""On each Alexandria category page (s-alexandria-u14/16/18/20) point 'الترتيب' of boys/girls to the stage hub of the stage CURRENTLY being played
(next scheduled match's stage; else the stage of the latest finished match). Only when that hub page exists. Idempotent. Usage: cat_standings_link.py ROOT"""
import sqlite3,re,sys,os,datetime
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
c=sqlite3.connect('/tmp/central/multi_v3.db')
today=datetime.date.today().isoformat()
def cur_stage(tid):
    r=c.execute("select stage_id from matches where tournament_id=? and status in ('scheduled','postponed') and match_date>=? and stage_id is not null order by match_date,coalesce(match_time,'') limit 1",(tid,today)).fetchone()
    if not r: r=c.execute("select stage_id from matches where tournament_id=? and status='finished' and stage_id is not null order by match_date desc,id desc limit 1",(tid,)).fetchone()
    return r[0] if r else None
n=0
for N,lab in ((14,('ناشئين','ناشئات')),(16,('ناشئين','ناشئات')),(18,('ناشئين','ناشئات')),(20,('شباب','شابات'))):
    f=ROOT+'/p/s-alexandria-u%d.html'%N
    if not os.path.exists(f): continue
    s=open(f,encoding='utf8').read(); o=s
    for gi,hd in enumerate(lab):
        tid=c.execute("select t.id from tournaments t join age_groups ag on ag.id=t.age_group_id join seasons se on se.id=t.season_id where t.region_id=3 and se.label like '2026%' and ag.code like ? and ag.code like ?",('u%d%%'%N,'%boys' if gi==0 else '%girls')).fetchone()
        if not tid: continue
        sid=cur_stage(tid[0])
        if not sid or not os.path.exists('%s/p/st-%d.html'%(ROOT,sid)): continue
        pat=re.compile(r'(<h2><a class="tl" href="[^"]*">%s</a></h2><p>.*?\|(?:&nbsp;|\s)*<a class="tl" href=")[^"]*(">الترتيب</a>)'%hd,re.S)
        s=pat.sub(lambda m:m.group(1)+'st-%d.html'%sid+m.group(2),s,count=1)
    if s!=o: open(f,'w',encoding='utf8').write(s); n+=1
print('category standings links updated',n)
