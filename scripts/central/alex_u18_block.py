# -*- coding: utf-8 -*-
"""Insert the Alexandria U18 boys final-round fixtures (DB-driven cards) on s-alexandria-u18.html. Idempotent."""
import sqlite3,sys,re,os,html
sys.path.insert(0,'/tmp/central')
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
import match_card as MC; MC.load_coaches(); MC.load_stages()
import team_link as TL
db=sqlite3.connect('/tmp/central/multi_v3.db')
rows=db.execute("""select m.id,m.match_date,m.match_time,m.team_a_id,ta.name_ar,m.team_b_id,tb.name_ar,v.name_ar,s.name_ar,m.score_a,m.score_b from matches m join stages s on s.id=m.stage_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.tournament_id=10 and s.name_ar like 'الدور النهائي%' order by m.match_date,m.match_time""").fetchall()
slug={r[0]:r[1] for r in db.execute("select id,slug from teams")}
def build(ar):
    out='<!--A18F--><div class="nw"><h2 style="color:#1B2A41;margin:8px 0">%s</h2><p style="color:#666;font-size:13px">%s</p>'%('تحت 18 ناشئين: الدور النهائي - الدورة المجمعة الأولى','المصدر: جداول اتحاد كرة السلة – منطقة الإسكندرية. مواعيد فقط.')
    for mid,d,t,ia,na,ib,nb,vn,sn,sa,sb in rows:
        out+=MC.card(sn,d,t,na,TL.get(ROOT,10,ia,slug.get(ia)),nb,TL.get(ROOT,10,ib,slug.get(ib)),vn,None,False,pref='',score=None if sa is None else (sa,sb,False),mid=mid,tids=(ia,ib))
    return out+'</div><!--/A18F-->'
f=ROOT+'/p/s-alexandria-u18.html'
s=open(f,encoding='utf8').read()
blk=build(True)
if '<!--A18F-->' in s: s2=re.sub(r'<!--A18F-->.*?<!--/A18F-->',lambda m:blk,s,count=1,flags=re.S)
else:
    m=re.search(r"(<div class='post-body entry-content[^>]*>)",s); s2=s[:m.end()]+blk+s[m.end():]
if s2!=s: open(f,'w',encoding='utf8').write(s2)
print('alex u18 block',len(rows))
