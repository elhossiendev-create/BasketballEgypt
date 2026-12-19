# -*- coding: utf-8 -*-
"""Match pages (m-N.html): 'مدرب الفريق' line under each team. Name only if a current coach assignment exists in the DB, else 'غير مسجل'. Idempotent."""
import sqlite3,re,sys,glob,os,html
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db')
CO={}
for cid,tid,role in db.execute("select coach_id,team_id,role from coach_assignments where is_current=1 and team_id is not null and (role like 'مدرب%' or role='المدير الفني') order by id"):
    r=db.execute("select name,honorific,profile_slug from coaches where id=?",(cid,)).fetchone()
    if r and tid not in CO:
        CO[tid]=(r[0],r[2])  # plain name only, never 'الكابتن'/'كابتن' (user rule)
n=0
for f in glob.glob(ROOT+'/p/m-*.html'):
    m=re.search(r'm-(\d+)\.html$',f)
    if not m: continue
    r=db.execute('select team_a_id,team_b_id,ta.name_ar,tb.name_ar from matches x join teams ta on ta.id=x.team_a_id join teams tb on tb.id=x.team_b_id where x.id=?',(int(m.group(1)),)).fetchone()
    if not r: continue
    s=open(f,encoding='utf8').read()
    s2=re.sub(r'<div class="mco"[^>]*>.*?</div><!--/mco-->','',s,flags=re.S)
    i=s2.find('<div id="mcard">')
    if i<0: continue
    s2=re.sub(r'(<div id="mcard">.*?)<small class="co">.*?</small>',r'\1',s2,count=1,flags=re.S)
    def line(tid,nm):
        c=CO.get(tid)
        if not c:
            return ''  # no coach on record: the line is simply absent, never a placeholder
        v=('<a href="%s">%s</a>'%(c[1],E(c[0])) if c[1] else E(c[0]))
        return '<div style="padding:4px 0"><b>المدرب</b> (%s): %s</div>'%(E(nm),v)
    _body=line(r[0],r[2])+line(r[1],r[3])
    if not _body:
        continue
    blk='<div class="mco" style="margin:8px 0;padding:8px 12px;border:1px solid #E8590C;border-radius:10px;background:#FFF4E8;font-size:14px">'+_body+'</div><!--/mco-->'
    j=s2.find('</div></div>',i)
    j=(j+len('</div></div>')) if j>0 else (s2.find('</div>',i)+6)
    s2=s2[:j]+blk+s2[j:]
    if s2!=s: open(f,'w',encoding='utf8').write(s2); n+=1
print('match_coach',n)
