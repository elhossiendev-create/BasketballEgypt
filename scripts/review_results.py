# -*- coding: utf-8 -*-
"""Build the results-review table for Main (read-only)."""
import sqlite3, json, re, csv, subprocess, sys, datetime
DB='/tmp/central/multi_v3.db'
def norm(s):
    s=(s or '').strip(); s=re.sub(r'^(نادى|نادي)\s+','',s)
    s=s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
    s=re.sub(r'[\(\)\.\,،]',' ',s)
    return re.sub(r'\s+',' ',s).strip()
db=sqlite3.connect(DB); db.row_factory=sqlite3.Row
rec={}
for r in db.execute("select team_a_id a,team_b_id b,score_a sa,score_b sb from matches where status='finished' and score_a is not null"):
    for me,ms,os_ in ((r['a'],r['sa'],r['sb']),(r['b'],r['sb'],r['sa'])):
        d=rec.setdefault(me,{'p':0,'w':0}); d['p']+=1
        if ms>os_: d['w']+=1
def wr(t):
    d=rec.get(t);  return (d['w']/d['p']) if d and d['p'] else None
def prior(a,b,exclude=None):
    q="""select m.id,m.match_date,ta.name_ar A,tb.name_ar B,m.score_a,m.score_b,t.name_ar tn from matches m
         join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join tournaments t on t.id=m.tournament_id
         where m.status='finished' and m.score_a is not null
           and ((m.team_a_id=? and m.team_b_id=?) or (m.team_a_id=? and m.team_b_id=?))"""
    args=[a,b,b,a]
    if exclude: q+=" and m.id!=?"; args.append(exclude)
    return db.execute(q+" order by m.match_date desc limit 3",args).fetchall()
rows_out=[]
out=subprocess.run([sys.executable,'/tmp/gm/scripts/audit_results.py','--days','30'],capture_output=True,text=True).stdout
hits=[]
for line in out.splitlines():
    m=re.match(r'\s*(\w+)\s+m-(\d+)\s+(\S+)\s+\|\s+(.+?)\s+(\d+)-(\d+)\s+(.+?)\s+\|\s+(.*)$',line)
    if m: hits.append(m.groups())
for kind,mid,d,A,sa,sb,B,why in hits:
    mid=int(mid)
    r=db.execute("select team_a_id,team_b_id,tournament_id from matches where id=?",(mid,)).fetchone()
    tn=db.execute("select name_ar from tournaments where id=?",(r['tournament_id'],)).fetchone()
    comp=tn[0] if tn else ''
    a,b=r['team_a_id'],r['team_b_id']
    pr=prior(a,b,exclude=mid)
    ev=' | '.join('%s: %s %d - %d %s'%(p['match_date'],p['A'],p['score_a'],p['score_b'],p['B']) for p in pr[:2]) or 'مفيش لقاء سابق لنفس الفريقين في الداتابيز'
    wa,wb=wr(a),wr(b)
    sa_i,sb_i=int(sa),int(sb)
    prop='زي ما هي'
    if pr and wa is not None and wb is not None and abs(wa-wb)>=0.25 and abs(sa_i-sb_i)>=15:
        weaker_won = (wa<wb and sa_i>sb_i) or (wb<wa and sb_i>sa_i)
        if weaker_won: prop='مقترح عكس الاتجاه'
    rows_out.append({'الأولوية':kind,'البطولة':comp,'التاريخ':d,'الماتش':'%s × %s'%(A,B),'الأسكور المسجل':'%s %d - %d %s'%(A,sa_i,sb_i,B),
        'سجل الفريقين':('%s: فاز %.0f%% من %d ماتش — %s: فاز %.0f%% من %d'%(A,(wa or 0)*100,rec.get(a,{}).get('p',0),B,(wb or 0)*100,rec.get(b,{}).get('p',0))),
        'الدليل':ev,'الاتجاه المقترح':prop,'الحالة':'محتاج تأكيد','الكود':'m-%d'%mid,'ملاحظة':why})
clubs={r['id']:norm(r['name_ar']) for r in db.execute("select id,name_ar from clubs")}
clubof={r['id']:r['club_id'] for r in db.execute("select id,club_id from teams")}
rows=[x for x in json.load(open('/tmp/g_full_rows.json')) if len(x)>7 and x[2] and x[3] and x[6] is not None and x[7] is not None]
teams={norm(r['name_ar']):r['id'] for r in db.execute("select id,name_ar from teams")}
for x in rows:
    d,tA,tB,vn,sA,sB=str(x[1]),x[2],x[3],x[5],int(float(x[6])),int(float(x[7]))
    a,b=teams.get(norm(tA)),teams.get(norm(tB))
    # keep only rows whose direction the venue cannot confirm
    v=norm(vn); ca=clubs.get(clubof.get(a)) if a else None; cb=clubs.get(clubof.get(b)) if b else None
    def owns(c): return bool(c) and bool(v) and (v==c or v.startswith(c) or c.startswith(v))
    if owns(ca) or owns(cb):
        continue
    pr=prior(a,b) if (a and b) else []
    ev=('الملعب: %s'%vn)+(' | '+(' | '.join('%s: %s %d - %d %s'%(p['match_date'],p['A'],p['score_a'],p['score_b'],p['B']) for p in pr[:2])) if pr else ' | مفيش لقاء سابق')
    wa,wb=(wr(a),wr(b)) if (a and b) else (None,None)
    prop='غير محسوم'
    if pr and wa is not None and wb is not None and abs(wa-wb)>=0.25 and abs(sA-sB)>=15:
        if (wa<wb and sA>sB) or (wb<wa and sB>sA): prop='مقترح عكس الاتجاه'
        else: prop='زي ما هي'
    rows_out.append({'الأولوية':'الشيت','البطولة':'','التاريخ':d,'الماتش':'%s × %s'%(tA,tB),'الأسكور المسجل':'%s %d - %d %s'%(tA,sA,sB,tB),
        'سجل الفريقين':('%s %s — %s %s'%(tA,(str(int(round((wa or 0)*100)))+'%') if wa is not None else '؟',tB,(str(int(round((wb or 0)*100)))+'%') if wb is not None else '؟')),
        'الدليل':ev,'الاتجاه المقترح':prop,'الحالة':'محتاج تأكيد','الكود':'شيت %s %s %s-%s'%(d,norm(tA),sA,sB),'ملاحظة':'اتجاه غير مؤكد من الشيت'})
seen={}; ded=[]
rank={'مقترح عكس الاتجاه':0,'زي ما هي':1,'غير محسوم':2}
for r in rows_out:
    k=r['الكود']
    if k in seen:
        if rank.get(r['الاتجاه المقترح'],3)<rank.get(seen[k]['الاتجاه المقترح'],3): seen[k]=r
        continue
    seen[k]=r; ded.append(r)
rows_out=ded
p='/tmp/gm/giza-review.csv'
with open(p,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['الأولوية','البطولة','التاريخ','الماتش','الأسكور المسجل','سجل الفريقين','الدليل','الاتجاه المقترح','الحالة','الكود','ملاحظة'])
    w.writeheader()
    for r in rows_out: w.writerow(r)
flip=sum(1 for r in rows_out if r['الاتجاه المقترح']=='مقترح عكس الاتجاه')
print('rows',len(rows_out),'audit',len(hits),'sheet',len(rows),'proposed-flip',flip,'->',p)
