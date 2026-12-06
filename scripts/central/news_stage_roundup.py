# -*- coding: utf-8 -*-
"""One round-up article per stage per match day (Arabic), from DB facts only: results of that day, group standings, upcoming matches of the stage.
Days with >=2 finished results in the last N days (U14+), plus forced ids' days. Slug rd-<stage>-<date>. Idempotent. Usage: news_stage_roundup.py [days]"""
import sqlite3,sys,datetime,json
DAYS=int(sys.argv[1]) if len(sys.argv)>1 else 8
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
today=datetime.date.today(); since=(today-datetime.timedelta(days=DAYS)).isoformat()
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
def dt(d):
    x=datetime.date.fromisoformat(d); return '%s %d %s'%(WD[x.weekday()],x.day,MO[x.month])
try: FORCE=json.load(open('/tmp/central/news_force_ids.json'))
except Exception: FORCE=[]
days=c.execute("""select m.stage_id,m.match_date,count(*) n from matches m join tournaments t on t.id=m.tournament_id join age_groups ag on ag.id=t.age_group_id
 where m.status='finished' and m.score_a is not null and m.match_date>=? and m.match_date<=? and ag.max_age>=14 and m.stage_id is not null and m.is_walkover=0 group by m.stage_id,m.match_date having n>=2""",(since,today.isoformat())).fetchall()
if FORCE:
    days=list(days)+c.execute("select stage_id,match_date,count(*) n from matches where id in (%s) group by stage_id,match_date"%','.join(str(int(i)) for i in FORCE)).fetchall()
seen=set();made=0
c.execute("delete from news where slug like 'rd-%'")
for dd in days:
    sid,d=dd['stage_id'],dd['match_date']
    if (sid,d) in seen: continue
    seen.add((sid,d))
    if sid==95 and d==c.execute('select min(match_date) from matches where stage_id=95').fetchone()[0]: continue  # has its own day-one article
    st=c.execute("select s.id,coalesce(s.display_ar,s.name_ar) nm,t.id tid,t.name_ar tn from stages s join tournaments t on t.id=s.tournament_id where s.id=?",(sid,)).fetchone()
    ms=c.execute("select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.stage_id=? and m.match_date=? and m.status='finished' and m.score_a is not null order by m.match_time,m.id",(sid,d)).fetchall()
    if st['nm'].startswith('المباريات القادمة'): continue
    parts={}
    for m in ms: parts.setdefault(m['group_id'] or 0,[]).append(m)
    for gk,ms in parts.items():
      if len(ms)<2: continue
      gname=(c.execute('select name_ar from groups where id=?',(gk,)).fetchone()[0] if gk else None)
      b='<p>نتائج مباريات %s ضمن %s (%s)%s:</p><ul>'%(dt(d),st['nm'],st['tn'],(' - '+gname) if gname else '')
      for m in ms:
          w,l,sw,sl=(m['an'],m['bn'],m['score_a'],m['score_b']) if m['score_a']>m['score_b'] else (m['bn'],m['an'],m['score_b'],m['score_a'])
          b+='<li>فاز %s على %s بنتيجة %d-%d%s (<a href="m-%d.html">صفحة المباراة</a>).</li>'%(w,l,sw,sl,' (انسحاب)' if m['is_walkover'] else '',m['id'])
      b+='</ul>'
      gids=[gk] if gk else []
      for g in gids:
          rows=c.execute("select t.name_ar,s.played,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank",(g,)).fetchall()
          gn=c.execute("select name_ar from groups where id=?",(g,)).fetchone()[0]
          if rows: b+='<p>ترتيب %s:</p><ul>'%gn+''.join('<li>%s: %d نقطة من %d مباراة.</li>'%(r[0],r[2],r[1]) for r in rows)+'</ul>'
      nx=c.execute("select m.match_date,ta.name_ar,tb.name_ar from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.stage_id=? and (? =0 or m.group_id=?) and m.status='scheduled' and m.match_date>? order by m.match_date,m.id limit 8",(sid,gk,gk,d)).fetchall()
      if nx: b+='<p>المباريات القادمة في المرحلة: '+'، '.join('%s × %s (%s)'%(x[1],x[2],dt(x[0])) for x in nx)+'.</p>'
      b+='<p><a href="st-%d.html">صفحة المرحلة: المباريات والترتيب والأخبار</a></p>'%sid
      title='ملخص %s%s في %s: نتائج %s'%(st['nm'],(' - '+gname) if gname else '',st['tn'],dt(d))
      summ='نتائج %d مباريات في %s (%s) يوم %s مع الترتيب والمباريات القادمة.'%(len(ms),st['nm'],st['tn'],dt(d))
      c.execute("insert or replace into news(slug,title_ar,summary_ar,body_html,image,published_on,source_note,status) values(?,?,?,?,null,?,?,'published')",('rd-%d-%d-%s'%(sid,gk,d),title,summ,b,d,'نتائج وترتيب Egy Basketball من سجلات المنافسات.'))
      made+=1
c.commit(); print('stage round-ups',made)
