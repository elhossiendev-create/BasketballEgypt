# -*- coding: utf-8 -*-
# Match previews for Cairo/Giza/Alexandria matches (U14+ only, DB facts only). status='draft' until the owner approves. Usage: cairo_previews.py FROM TO
import sqlite3,sys,datetime,collections
a0=sys.argv[1]
a1=sys.argv[2] if len(sys.argv)>2 else None
c=sqlite3.connect('/tmp/central/multi_v3.db');c.row_factory=sqlite3.Row
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO={12:'ديسمبر',11:'نوفمبر',10:'أكتوبر',9:'سبتمبر'}
def dt(d):
    x=datetime.date.fromisoformat(d);return '%s %d %s'%(WD[x.weekday()],x.day,MO[x.month])
def tm(t):
    if not t: return None
    h,m=map(int,t.split(':'));return '%d:%02d %s'%((h%12) or 12,m,'م' if h>=12 else 'ص')
def rec(tid,team,before):
    w=l=pf=pa=0
    for m in c.execute("select * from matches where tournament_id=? and score_a is not null and status='finished' and (team_a_id=? or team_b_id=?) and match_date<?",(tid,team,team,before)):
        s,o=(m['score_a'],m['score_b']) if m['team_a_id']==team else (m['score_b'],m['score_a'])
        if m['is_walkover']: 
            if s>o: w+=1
            else: l+=1
            continue
        pf+=s;pa+=o
        if s>o:w+=1
        else:l+=1
    return w,l,pf,pa
def stand(tid,team):
    r=c.execute("""select st.rank,st.played,st.wins,st.losses,st.pf,st.pa,st.diff,st.pts,g.name_ar gn,s.ordinal so,s.name_ar sn
      from standings st join groups g on g.id=st.group_id join stages s on s.id=g.stage_id
      where s.tournament_id=? and st.team_id=? order by s.ordinal desc, st.computed_at desc limit 1""",(tid,team)).fetchone()
    return r
TH='border:1px solid #bbb;padding:4px;background:#eee'
TD='border:1px solid #bbb;padding:4px'
def h2h(tid,a,b,before):
    out=[]
    for m in c.execute("select * from matches where tournament_id=? and score_a is not null and status='finished' and match_date<? and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?)) order by match_date",(tid,before,a,b,b,a)):
        out.append((m['match_date'],m['team_a_id'],m['score_a'],m['score_b'],m['is_walkover']))
    return out

import os,re,html,en_fix,comp_link
E=html.escape
P='/tmp/gm/p/'
CL={}
for f in os.listdir(P):
    if f.startswith('club-') and f.endswith('.html'):
        m=re.search(r"<h1[^>]*>(.*?)</h1>",open(P+f,encoding='utf8').read(),re.S)
        if m: CL.setdefault(en_fix.nz(re.sub(r'<[^>]+>','',m.group(1))),f)
TP={}
for f in os.listdir(P):
    if f.startswith('t-') and f.endswith('.html'):
        tx=open(P+f,encoding='utf8').read()
        h=re.search(r'<h1[^>]*>(.*?)</h1>',tx,re.S)
        if not h: continue
        hn=en_fix.nz(re.sub(r'<[^>]+>','',h.group(1)))
        for mid in set(re.findall(r'p/m-(\d+)\.html',tx)): TP.setdefault((int(mid),hn),f)
def tpage(mid,name): return TP.get((mid,en_fix.nz(name)))
def club_of(tid):
    r=c.execute("select c.name_ar from teams t join clubs c on c.id=t.club_id where t.id=?",(tid,)).fetchone()
    return r[0] if r else None
VPL=dict(c.execute('select venue_id,place_id from venue_alias where venue_id is not null and place_id is not null').fetchall())
def vp(v):
    f='v-%s.html'%VPL.get(v,0)
    return f if os.path.exists(P+f) else 'venues.html'
def lk(f,txt,frag=''): return '<a href="%s%s">%s</a>'%(f,frag,E(txt)) if f else E(txt)
def team_link(tid,name):
    r=c.execute("select c.name_ar from teams t join clubs c on c.id=t.club_id where t.id=?",(tid,)).fetchone()
    f=CL.get(en_fix.nz(r[0])) if r else None
    return '<a href="%s">%s</a>'%(f,E(name)) if f else E(name)
SEL="""select m.*,t.name_ar tn,ag.max_age mx,s.name_ar sn,ta.name_ar an,tb.name_ar bn,v.name_ar vn,v.map_url vmap,t.region_id rid,rg.name_ar rn
 from matches m join tournaments t on t.id=m.tournament_id join age_groups ag on ag.id=t.age_group_id join stages s on m.stage_id=s.id
 join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
 join regions rg on rg.id=t.region_id """
if a0=='rebuild':
    rows=c.execute(SEL+"""where m.status in ('scheduled','finished') and m.id in (select cast(replace(slug,'preview-','') as integer) from news where slug like 'preview-%') order by m.match_date,m.match_time""").fetchall()
else:
    rows=c.execute(SEL+"""where t.region_id in (2,3,4) and ag.max_age>=14 and m.status='scheduled' and m.match_date between ? and ? order by m.match_date,m.match_time""",(a0,a1)).fetchall()
def places(m):
    n=m['notes'] or ''
    if 'الأول' in n and 'الرابع' in n: return ('1 إلى 4','من الأول إلى الرابع')
    if 'الخامس' in n: return ('5 إلى 8','من الخامس إلى الثامن')
    return None
def res(m):
    if m['status']!='finished' or m['score_a'] is None: return None
    a,b,sa,sb=m['an'],m['bn'],m['score_a'],m['score_b']
    return (a,b,sa,sb) if sa>=sb else (b,a,sb,sa)
def title_of(m):
    a,b=m['an'],m['bn'];p=places(m) if m['sn'].startswith('مرحلة تحديد المراكز') else None
    ch=('دوري السوبر %s تحت 14 سنة - تحديد المراكز %s'%('ناشئات' if 'ناشئات' in m['tn'] else 'ناشئين',p[0])) if p else m['tn']
    r=res(m)
    if r: return '%s يفوز على %s %d-%d في %s (%s)'%(r[0],r[1],r[2],r[3],ch,dt(m['match_date']))
    return '%s أمام %s في %s (%s)'%(a,b,ch,dt(m['match_date']))
T={m['id']:title_of(m) for m in rows}
n=0
for m in rows:
    a,b=m['an'],m['bn'];tid=m['tournament_id'];d=m['match_date'];t=T[m['id']];p=places(m) if m['sn'].startswith('مرحلة تحديد المراكز') else None
    zone={2:'z-cairo.html',3:'z-alexandria.html',4:'z-giza.html'}.get(m['rid'],'matches.html');champ=comp_link.get('/tmp/gm',tid) or zone
    ra=rec(tid,m['team_a_id'],d);rb=rec(tid,m['team_b_id'],d)
    mid=m['id']
    ca,cb=club_of(m['team_a_id']),club_of(m['team_b_id'])
    cla=CL.get(en_fix.nz(ca)) if ca else None; clb=CL.get(en_fix.nz(cb)) if cb else None
    tpa=tpage(mid,a) or cla or zone;tpb=tpage(mid,b) or clb or zone
    r=res(m)
    if r:
        tpw,tpl=(tpa,tpb) if r[0]==a else (tpb,tpa)
        B='<p>فاز %s على %s بنتيجة <b>%d – %d</b> يوم %s'%(lk(tpw,r[0]),lk(tpl,r[1]),r[2],r[3],dt(d))
    else:
        B='<p>يلتقي %s مع %s يوم %s'%(lk(tpa,a),lk(tpb,b),dt(d))+(' الساعة %s'%tm(m['match_time']) if m['match_time'] else '')
    B+=(' على %s.</p>'%E(m['vn'])) if m['vn'] else '.</p>'
    stg=m['sn'] if not p else 'مرحلة تحديد المراكز %s'%p[0]
    B+='<p>المباراة ضمن <a href="%s">منطقة %s</a> - <a href="%s">%s</a>'%(zone,E(m['rn']),champ,E(m['tn']))
    if m['sn']!='المباريات القادمة': B+=' - %s'%E(stg)
    B+='.</p>'
    if p: B+='<p>هذه مباراة تحديد المراكز %s ضمن نهائيات منطقة القاهرة لدوري السوبر، وليست مباراة على اللقب مباشرة.</p>'%p[1]
    elif 'نهائي' in (m['sn'] or ''): B+='<p>هذه مباراة على اللقب.</p>'
    sa_,sb_=stand(tid,m['team_a_id']),stand(tid,m['team_b_id'])
    B+='<h2>سجل الفريقين في البطولة</h2>'
    if sa_ or sb_:
        hdr=['الفريق','المركز','لعب','فوز','خسارة','له','عليه','الفارق','النقاط']
        B+='<div style="overflow-x:auto;margin:10px 0"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr>'+''.join('<th style="%s">%s</th>'%(TH,E(h)) for h in hdr)+'</tr></thead><tbody>'
        for nm,st in ((a,sa_),(b,sb_)):
            cells=[nm,st['rank'],st['played'],st['wins'],st['losses'],st['pf'],st['pa'],st['diff'],st['pts']] if st else [nm,'—','—','—','—','—','—','—','—']
            B+='<tr>'+''.join('<td style="%s">%s</td>'%(TD,E(str(x))) for x in cells)+'</tr>'
        B+='</tbody></table></div>'
        B+='<p style="font-size:13px;color:#6b7280">الأرقام من جدول البطولة على الموقع (آخر تحديث للترتيب). <a href="%s#standings">الجدول الكامل للبطولة</a></p>'%champ
    else:
        B+='<p>سجل الفريقين في هذه البطولة مش متاح على الموقع لحد الآن. <a href="%s#standings">شوف جدول البطولة</a>.</p>'%champ
    meets=c.execute("select * from matches where tournament_id=? and status='finished' and score_a is not null and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?)) order by coalesce(match_date,'0000-01-01') desc",(tid,m['team_a_id'],m['team_b_id'],m['team_b_id'],m['team_a_id'])).fetchall()
    if meets:
        B+='<p><b>مواجهات الفريقين هذا الموسم:</b></p><ul>'
        for hh in meets[:4]:
            x,y=(a,b) if hh['team_a_id']==m['team_a_id'] else (b,a)
            txt='%s %d-%d %s'%(x,hh['score_a'],hh['score_b'],y)
            if hh['is_walkover']: txt+=' (فوز بالانسحاب)'
            mf='m-%d.html'%hh['id'];mf=mf if os.path.exists(P+mf) else None
            when=(' — %s'%dt(hh['match_date'])) if hh['match_date'] else ''
            B+='<li>%s%s</li>'%(lk(mf,txt),when)
        B+='</ul>'
    else: B+='<p>لم يسبق أن التقى الفريقان في هذه البطولة هذا الموسم.</p>'
    if m['vn']: B+='<p class="venue">📍 المكان: <a href="%s">%s</a></p>'%(vp(m['venue_id']),E(m['vn']))
    B+='<p><a href="%s">تابع النتائج والترتيب معنا في موقع ايجي باسكت بول</a></p>'%champ
    q='<section class="quick-links" aria-label="روابط سريعة"><h2>كمّل في الموقع</h2><ul>'
    q+='<li><a href="%s#results">نتائج %s</a></li><li><a href="%s#standings">ترتيب %s</a></li>'%(champ,E(m['tn']),champ,E(m['tn']))
    if True: q+='<li><a href="%s">مباريات %s</a></li>'%(tpa,E(a))
    if True: q+='<li><a href="%s">مباريات %s</a></li>'%(tpb,E(b))
    cl=' | '.join(lk(f,'نادي '+n) for f,n in((cla or zone,ca or a),(clb or zone,cb or b)))
    if cl: q+='<li>%s</li>'%cl
    q+='<li><a href="matches.html">كل المباريات القادمة</a></li></ul></section>'
    B+=q
    rel=[x for x in rows if x['id']!=m['id'] and x['tournament_id']==tid and x['match_date']==d][:3]
    rel+= [x for x in rows if x['id']!=m['id'] and x['tournament_id']==tid and x['match_date']!=d][:max(0,3-len(rel))]
    R='<!--REL--><h2>أخبار ذات صلة</h2><ul>'+''.join('<li><a href="news-preview-%d.html">%s</a></li>'%(x['id'],E(T[x['id']])) for x in rel)
    R+='<li><a href="news.html">كل الأخبار</a></li></ul>'
    if r:
        desc=('%s على %s بنتيجة %d – %d يوم %s'%(r[0],r[1],r[2],r[3],dt(d)))+((' على '+m['vn']) if m['vn'] else '')+'.'
    else:
        desc=('%s أمام %s: %s'%(a,b,dt(d)))+(' الساعة %s'%tm(m['match_time']) if m['match_time'] else '')+((' على '+m['vn']) if m['vn'] else '')+'.'
    c.execute("insert or replace into news(slug,title_ar,summary_ar,body_html,image,published_on,source_note,status) values(?,?,?,?,null,?,?,'published')",
      ('preview-%d'%m['id'],t,desc,B+R,d,('مواعيد منطقة %s حسب بوسترات وجداول اتحاد كرة السلة، والسجل من نتائج الموسم على الموقع.'%m['rn'])))
    n+=1
c.commit();print('articles',n)
