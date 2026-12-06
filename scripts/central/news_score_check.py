# Alert if a news/results text states a Murtabit final score that is not in the DB (winner-loser form).
import sqlite3,re,sys
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
db=sqlite3.connect('/tmp/central/multi_v3.db')
ok={}
for a,b in db.execute("select score_a,score_b from matches where tournament_id=53 and status='finished'"):
    ok[(max(a,b),min(a,b))]=1
s=open(R+'/p/basketball-egypt.html',encoding='utf8').read()
t=re.sub(r'<[^>]+>',' ',s)
m=re.search(r'كسب الأهلي مرتين.{0,300}',t,re.S)
bad=0
if m:
    for x,y in re.findall(r'(\d+)-(\d+)',m.group(0))[:2]:
        if (int(x),int(y)) not in ok: print('ALERT news score not in DB',x,y);bad+=1
print('news_score_check bad',bad)
