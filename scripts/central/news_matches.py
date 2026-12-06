# -*- coding: utf-8 -*-
"""One short news item per finished match (U14+ only, no U13-) of the last N days + one 'group leader' item per Dakahlia group. INSERT OR IGNORE (idempotent). Usage: news_matches.py [days]"""
import sqlite3,sys,datetime,os
from collections import defaultdict
DAYS=int(sys.argv[1]) if len(sys.argv)>1 else 8
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
today=datetime.date.today(); since=(today-datetime.timedelta(days=DAYS)).isoformat()
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
def dt(d):
    x=datetime.date.fromisoformat(d); return '%s %d %s'%(WD[x.weekday()],x.day,MO[x.month])
SKIP_T={53}  # Murtabit men final already has full coverage
ms=c.execute("""select m.*,t.name_ar tn,t.region_id rid,ag.max_age mx,ta.name_ar an,tb.name_ar bn,v.name_ar vn,v.map_url vmap
 from matches m join tournaments t on t.id=m.tournament_id join age_groups ag on ag.id=t.age_group_id
 join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
 where m.score_a is not null and m.status='finished' and m.is_walkover=0 and m.match_date>=? and m.match_date<=?
 and ag.max_age>=14 and t.region_id in (2,3,4)""",(since,today.isoformat())).fetchall()
import json
try: FORCE=json.load(open('/tmp/central/news_force_ids.json'))
except Exception: FORCE=[]
if FORCE:
    ms=list(ms)+c.execute("""select m.*,t.name_ar tn,t.region_id rid,ag.max_age mx,ta.name_ar an,tb.name_ar bn,v.name_ar vn,v.map_url vmap from matches m join tournaments t on t.id=m.tournament_id join age_groups ag on ag.id=t.age_group_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.id in (%s) and m.status='finished' and m.is_walkover=0 and m.score_a is not null and ag.max_age>=14 and t.region_id in (2,3,4)"""%','.join(str(int(i)) for i in FORCE)).fetchall()


def leader_info(m,w):
    """(group label, winner points, (runner-up name, points)) if the winner strictly tops its group after this match, else None. Points: win 2, loss 1, walkover loss 0."""
    tid=m['tournament_id']
    cand=[]
    for g in c.execute("select g.id,g.name_ar,g.stage_id,s.name_ar sn from groups g join stages s on s.id=g.stage_id where s.tournament_id=?",(tid,)).fetchall():
        ts={r[0] for r in c.execute("select team_id from group_teams where group_id=?",(g['id'],))}
        if m['team_a_id'] in ts and m['team_b_id'] in ts: cand.append((g,ts))
    if not cand: return None
    pick=[x for x in cand if m['group_id']==x[0]['id']] or sorted(cand,key=lambda x:-x[0]['stage_id'])[:1]
    g,ts=pick[0]
    if len(ts)<3: return None
    pts=defaultdict(int); pl=defaultdict(int)
    PH={x[0] for x in c.execute("select id from stages where tournament_id=? and name_ar like 'المباريات القادمة%'",(tid,))}
    g0=(c.execute('select min(match_date) from matches where stage_id=?',(g['stage_id'],)).fetchone()[0] or '9999')
    for r in c.execute("select team_a_id a,team_b_id b,score_a sa,score_b sb,is_walkover wo,match_date d,stage_id st from matches where tournament_id=? and status='finished' and score_a is not null",(tid,)).fetchall():
        if r['a'] not in ts or r['b'] not in ts or r['sa']==r['sb']: continue
        if r['st']!=g['stage_id'] and not (r['st'] in PH and r['d'] and r['d']>=g0): continue
        if r['d'] and m['match_date'] and r['d']>m['match_date']: continue
        wa=r['sa']>r['sb']; W,L=(r['a'],r['b']) if wa else (r['b'],r['a'])
        pts[W]+=2; pts[L]+=0 if r['wo'] else 1; pl[W]+=1; pl[L]+=1
    key=m['team_a_id'] if w==m['an'] else m['team_b_id']
    if pl[key]<2: return None
    others=sorted(((t,pts[t]) for t in ts if t!=key),key=lambda x:-x[1])
    if not others or pts[key]<=others[0][1]: return None
    nm=c.execute("select name_ar from teams where id=?",(others[0][0],)).fetchone()[0]
    gl=g['name_ar'] if g['name_ar'] and not g['name_ar'].startswith('المجموعة') else g['name_ar']
    return ('%s (%s) في %s'%(g['name_ar'],g['sn'],m['tn']),pts[key],(nm,others[0][1]))
n=0
try: SKIP_IDS=set(int(x) for x in json.load(open('/tmp/central/news_match_skip_ids.json')))
except Exception: SKIP_IDS=set()
for m in ms:
    if m['tournament_id'] in SKIP_T or m['score_a']==m['score_b']: continue
    if m['id'] in SKIP_IDS: continue
    a,b,sa,sb=m['an'],m['bn'],m['score_a'],m['score_b']
    w,l,sw,sl=(a,b,sa,sb) if sa>sb else (b,a,sb,sa)
    marg=sw-sl
    lead=leader_info(m,w)
    if lead:
        gname,pts,second=lead
        title='%s يتصدر %s بعد فوزه على %s بنتيجة %d-%d'%(w,gname,l,sw,sl)
    else:
        title='فوز %s على %s بنتيجة %d-%d'%(w,l,sw,sl)
    if m['stage_id']==95:
        _d1=c.execute('select min(match_date) from matches where stage_id=95').fetchone()[0]
        if m['match_date']==_d1 and not lead:
            title='فوز %s على %s بنتيجة %d-%d في اليوم الأول من الدورة المجمعة لتحديد بطل الإسكندرية شابات تحت 20 سنة'%(w,l,sw,sl)
    body='<p>فاز %s على %s بنتيجة %d-%d ضمن منافسات %s، في المباراة التي أقيمت %s'%(w,l,sw,sl,m['tn'],dt(m['match_date']))
    body+=(' على ملعب %s.</p>'%m['vn']) if m['vn'] else '.</p>'
    if m['vn']: body+='<p>📍 المكان: %s%s</p>'%(m['vn'],(' - <a href="%s" target="_blank" rel="noopener">الموقع على الخريطة</a>'%m['vmap']) if m['vmap'] else '')
    if os.path.exists('/tmp/gm/p/m-%d.html'%m['id']): body+='<p><a href="m-%d.html">صفحة المباراة: التفاصيل والمشاركة</a></p>'%m['id']
    if lead: body+='<p>بهذا الفوز يرتقي %s إلى صدارة %s برصيد %d نقاط، متقدماً بفارق %s عن %s.</p>'%(w,gname,pts,('نقطة واحدة' if pts-second[1]==1 else '%d نقاط'%(pts-second[1])),second[0])
    body+='<p>%s</p>'%('حسم %s اللقاء بفارق %d نقطة.'%(w,marg) if marg>3 else 'حُسمت المباراة بفارق %d نقاط فقط لصالح %s.'%(marg,w))
    body+=('<p>جاء الفوز في اليوم الأول من الدورة المجمعة الأولى التي تحدد بطل الإسكندرية تحت 20 سنة (شابات).</p>' if (m['stage_id']==95 and m['match_date']==c.execute('select min(match_date) from matches where stage_id=95').fetchone()[0]) else '')+'<p>تابع نتائج وترتيب البطولة على صفحات الموقع.</p>'
    c.execute("insert or replace into news(slug,title_ar,summary_ar,body_html,image,published_on,source_note,status) values(?,?,?,?,null,?,?,'published')",
      ('match-%d'%m['id'],title,'%s %d-%d %s: نتيجة مباراة %s.'%(w,sw,sl,l,m['tn']),body,m['match_date'],'نتائج Egy Basketball من سجلات المنافسات.'))
    n+=c.execute('select changes()').fetchone()[0]
# Dakahlia group leaders (standings verified against the committee sheet)
for t in c.execute("select id,name_ar from tournaments where region_id=14 and season_id=1 and status='active'").fetchall():
    tid=t['id']
    mx=c.execute("select max_age from age_groups ag join tournaments t on t.age_group_id=ag.id where t.id=?",(tid,)).fetchone()[0]
    if mx<14: continue
    rows=c.execute("""select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
      where m.tournament_id=? and m.score_a is not null and m.status!='cancelled'""",(tid,)).fetchall()
    st=defaultdict(lambda:[0,0,0])
    for m in rows:
        wa=m['score_a']>m['score_b']; wo=m['is_walkover']
        if wo: wa=(m['score_a']==20 and m['score_b']==0)
        W,L=(m['an'],m['bn']) if wa else (m['bn'],m['an'])
        st[W][0]+=2; st[W][1]+=1; st[L][0]+= 0 if wo else 1; st[L][2]+=1
    if len(st)<2: continue
    lst=sorted(st.items(),key=lambda x:-x[1][0]); (ln,lv),(rn,rv)=lst[0],lst[1]
    last=None
    for m in sorted(rows,key=lambda x:x['match_date'],reverse=True):
        if m['is_walkover']: continue
        if (m['an']==ln and m['score_a']>m['score_b']) or (m['bn']==ln and m['score_b']>m['score_a']): last=m;break
    if not last or last['match_date']<since: continue
    opp=last['bn'] if last['an']==ln else last['an']; sc='%d-%d'%((last['score_a'],last['score_b']) if last['an']==ln else (last['score_b'],last['score_a']))
    tie=rv[0]==lv[0]
    if tie: title='%s يتقاسم صدارة %s بعد الفوز على %s'%(ln,t['name_ar'],opp); extra='ويتساوى معه %s في عدد النقاط (%d).'%(rn,lv[0])
    else: title='%s يتصدر %s بعد الفوز على %s'%(ln,t['name_ar'],opp); extra='ويتقدم بفارق %d نقطة عن %s صاحب المركز الثاني.'%(lv[0]-rv[0],rn)
    body='<p>يحتل %s الصدارة في %s برصيد %d نقطة من %d فوز و%d خسارة، %s</p><p>وكان آخر انتصاراته على %s بنتيجة %s يوم %s.</p><p>الترتيب حسب سجل لجنة مسابقات المنطقة الرسمي.</p>'%(ln,t['name_ar'],lv[0],lv[1],lv[2],extra,opp,sc,dt(last['match_date']))
    c.execute("insert or replace into news(slug,title_ar,summary_ar,body_html,image,published_on,source_note,status) values(?,?,?,?,null,?,?,'published')",
      ('leader-t%d-%s'%(tid,today.isoformat()),title,title+'.',body,today.isoformat(),'منطقة الدقهلية ودمياط: النتائج والترتيب حسب سجل لجنة المسابقات الرسمي.'))
c.execute("update news set status='draft' where slug like 'zone-week-%'")
c.commit()
print('match news new',n,'total published',c.execute("select count(*) from news where status='published'").fetchone()[0])
