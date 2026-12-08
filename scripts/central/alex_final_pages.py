# -*- coding: utf-8 -*-
"""Final pages for Alexandria competitions that have no scheduled match left:
full final-stage table (every team), every result of the tournament, best attack/defence.
Built from the central DB, styled on the existing finals page shell. Usage: alex_final_pages.py ROOT [tournament_id ...]"""
import sqlite3,os,sys,html,re,datetime
from collections import defaultdict
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
WANT=[int(x) for x in sys.argv[2:]]
E=lambda s:html.escape(str(s),quote=True)
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
TEMPLATE=open(R+'/p/s-alexandria-u18g.html',encoding='utf8').read()
HEAD=TEMPLATE[:TEMPLATE.find('<div class="hero">')]
FOOT=TEMPLATE[TEMPLATE.find('<div class="foot">'):]
slug={r[0]:r[1] for r in c.execute("select team_id,page_slug from team_page_link where lang='ar'")}
tname={r[0]:r[1] for r in c.execute("select id,name_ar from teams")}
def tl(t):
    n=tname.get(t,'')
    return '<a href="%s" style="color:#1B2A41;font-weight:700;text-decoration:none">%s</a>'%(slug[t],E(n)) if slug.get(t) and os.path.exists(R+'/p/'+slug[t]) else E(n)
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def dlab(d):
    if not d: return 'موعد غير محدد'
    x=datetime.date.fromisoformat(d); return '%s %d/%d'%(WD[x.weekday()],x.day,x.month)
def standings(where,args):
    ms=c.execute("""select team_a_id a,team_b_id b,score_a x,score_b y,is_walkover w from matches
        where %s and status='finished' and score_a is not null"""%where,args).fetchall()
    T=defaultdict(lambda:[0,0,0,0,0])
    for m in ms:
        a,b,x,y,w=m['a'],m['b'],m['x'],m['y'],m['w']
        if x==y: continue
        for t in (a,b): T[t]
        T[a][2]+=x; T[a][3]+=y; T[b][2]+=y; T[b][3]+=x; T[a][0]+=1; T[b][0]+=1
        win,lose=(a,b) if x>y else (b,a)
        T[win][1]+=1; T[win][4]+=2; T[lose][4]+=0 if w else 1
    return sorted(T.items(),key=lambda kv:(-kv[1][4],-(kv[1][2]-kv[1][3]),-kv[1][2]))
def table(rows):
    if not rows: return ''
    h='<table class="st"><thead><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفرق</th><th>النقاط</th></tr></thead><tbody>'
    for i,(t,v) in enumerate(rows,1):
        h+='<tr><td>%d</td><td class="tm">%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%+d</td><td><b>%d</b></td></tr>'%(i,tl(t),v[0],v[1],v[0]-v[1],v[2],v[3],v[2]-v[3],v[4])
    return h+'</tbody></table>'
def results(ms):
    out='<table class="rs"><tbody>'
    last=None
    for m in sorted(ms,key=lambda m:(m['match_date'] or '9999',m['match_time'] or '',m['id'])):
        if m['match_date']!=last:
            last=m['match_date']; out+='<tr><td colspan="3" class="dh">%s</td></tr>'%E(dlab(last))
        sc='%d – %d'%(m['score_a'],m['score_b'])+(' <small>(انسحاب)</small>' if m['is_walkover'] else '')
        out+='<tr><td class="ra">%s</td><td class="rs2">%s</td><td class="rb">%s</td></tr>'%(tl(m['team_a_id']),sc,tl(m['team_b_id']))
    return out+'</tbody></table>'
EXTRA_CSS="""<style>
.wrap{max-width:980px;margin:0 auto;padding:18px}
.crumbs{font-size:13px;margin:0 0 10px;color:#555}.crumbs a{color:#E8590C;text-decoration:none;font-weight:700}
h2.sec{font-size:20px;color:#1B2A41;border-bottom:2px solid #E8590C;padding-bottom:4px;margin:22px 0 10px}
table.st,table.rs{width:100%;border-collapse:collapse;font-size:14px;background:#fff}
table.st th{background:#1B2A41;color:#fff;padding:6px;font-weight:700}
table.st td{border-bottom:1px solid #f2d9bf;padding:6px;text-align:center}
table.st td.tm{text-align:right}
table.rs td{border-bottom:1px solid #f2d9bf;padding:6px;text-align:center}
table.rs td.ra{text-align:right;width:38%}table.rs td.rb{text-align:left;width:38%}
table.rs td.rs2{font-weight:800;color:#E8590C;white-space:nowrap}
table.rs td.dh{background:#FFF4E8;color:#1B2A41;font-weight:800;text-align:right}
.champ{background:linear-gradient(135deg,#E8590C,#C2410C);color:#fff;border-radius:14px;padding:14px 16px;margin:14px 0;font-size:17px;font-weight:800}
.champ small{display:block;font-weight:600;font-size:13px;color:#FFE3D1;margin-top:4px}
.kpi{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
.kpi div{flex:1 1 200px;background:#FFF4E8;border:1px solid #f2d9bf;border-radius:12px;padding:10px 12px;font-size:14px}
.kpi b{display:block;color:#E8590C;font-size:17px}
.note{background:#FFF4E8;border-radius:10px;padding:10px 12px;font-size:13px;color:#444;margin:16px 0}
</style>"""
n=0
for t in (WANT or [2,10,16]):
    row=c.execute("select t.id,t.name_ar,a.code,a.name_ar age,a.gender from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?",(t,)).fetchone()
    if not row: continue
    left=c.execute("select count(*) from matches where tournament_id=? and status in ('scheduled','postponed')",(t,)).fetchone()[0]
    if left: print('skip (still scheduled: %d)'%left,row['name_ar']); continue
    ms=c.execute("select * from matches where tournament_id=? and status='finished' and score_a is not null order by match_date,id",(t,)).fetchall()
    if not ms: continue
    laststage=c.execute("""select st.id,coalesce(st.display_ar,st.name_ar) nm from stages st join matches m on m.stage_id=st.id
        where st.tournament_id=? group by st.id order by max(coalesce(m.match_date,'')) desc, st.ordinal desc limit 1""",(t,)).fetchone()
    fin=standings("tournament_id=?",(t,))
    # final stage table: its groups if any, else the stage itself
    st_tab=''
    grp=c.execute("select id,name_ar from groups where stage_id=? order by ordinal,id",(laststage['id'],)).fetchall()
    for g in grp:
        r2=standings("group_id=?",(g['id'],))
        if r2: st_tab+='<h3 style="font-size:16px;color:#E8590C;margin:12px 0 6px">%s</h3>'%E(g['name_ar'])+table(r2)
    if not st_tab: st_tab=table(standings("stage_id=?",(laststage['id'],)))
    top=fin[0] if fin else None
    best_att=max(fin,key=lambda kv:kv[1][2]) if fin else None
    best_def=min(fin,key=lambda kv:kv[1][3]) if fin else None
    page='s-alexandria-final-%s.html'%row['code'].replace('-','-')
    title='بطولة الإسكندرية %s 2026-2027: الترتيب النهائي وكل النتائج | Egy Basketball'%row['age']
    desc='الصفحة النهائية لبطولة الإسكندرية %s موسم 2026-2027: الترتيب الكامل لكل الفرق وكل نتائج البطولة، من نتائج منطقة الإسكندرية لكرة السلة.'%row['age']
    url='https://egybasketball.com/p/'+page
    head=HEAD
    head=re.sub(r'<title>.*?</title>','<title>%s</title>'%E(title),head,flags=re.S)
    head=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m.group(1)+E(desc),head,count=1)
    head=re.sub(r'(<link rel="canonical" href=")[^"]*',lambda m:m.group(1)+url,head,count=1)
    head=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m.group(1)+E(title),head,count=1)
    head=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda m:m.group(1)+E(desc),head,count=1)
    head=re.sub(r'(<meta property="og:url" content=")[^"]*',lambda m:m.group(1)+url,head,count=1)
    head=head.replace('</head>',EXTRA_CSS+'</head>')
    body='<div class="hero"><div class="ribbon">%s · منطقة الإسكندرية · 2026-2027</div><h1>بطولة الإسكندرية %s — الموسم خلص</h1><p>الترتيب النهائي لكل الفرق وكل نتائج البطولة</p></div>'%(E(row['age']),E(row['age']))
    body+='<div class="wrap"><nav class="crumbs"><a href="/">الرئيسية</a> · <a href="z-alexandria.html">منطقة الإسكندرية</a> · %s</nav>'%E(row['name_ar'])
    if top:
        body+='<div class="champ">%s في المركز الأول — %d نقطة من %d مباراة<small>الترتيب محسوب من نتائج البطولة المسجلة (فوز 2 نقطة، خسارة 1، الانسحاب 0).</small></div>'%(E(tname.get(top[0],'')),top[1][4],top[1][0])
    body+='<div class="kpi">'
    if best_att: body+='<div><b>%s</b>أقوى هجوم — %d نقطة</div>'%(E(tname.get(best_att[0],'')),best_att[1][2])
    if best_def: body+='<div><b>%s</b>أقوى دفاع — %d نقطة عليها</div>'%(E(tname.get(best_def[0],'')),best_def[1][3])
    body+='<div><b>%d مباراة</b>اتلعبت في البطولة</div></div>'%len(ms)
    body+='<h2 class="sec">الترتيب النهائي — %s</h2>'%E(laststage['nm'])+st_tab
    body+='<h2 class="sec">الترتيب الكامل للبطولة</h2>'+table(fin)
    body+='<h2 class="sec">كل نتائج البطولة</h2>'
    for st in c.execute("select id,coalesce(display_ar,name_ar) nm from stages where tournament_id=? order by ordinal,id",(t,)).fetchall():
        sm=[m for m in ms if m['stage_id']==st['id']]
        if sm: body+='<h3 style="font-size:16px;color:#E8590C;margin:14px 0 6px">%s (%d)</h3>'%(E(st['nm']),len(sm))+results(sm)
    body+='<div class="note">المصدر: نتائج منطقة الإسكندرية لكرة السلة لموسم 2026/2027 المسجلة في قاعدة بيانات الموقع. صفحات مرتبطة: <a href="z-alexandria.html">منطقة الإسكندرية</a> · <a href="s-alexandria-%s.html">صفحة الفئة</a></div></div>'%('u14' if '14' in row['code'] else ('u16' if '16' in row['code'] else ('u18' if '18' in row['code'] else 'u20')))
    open(R+'/p/'+page,'w',encoding='utf8').write(head+body+FOOT)
    print('wrote',page,len(ms),'matches','champion',tname.get(top[0]) if top else '-')
    n+=1
print('final pages',n)
