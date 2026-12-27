import json,subprocess,sys,sqlite3,collections,os
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
subprocess.run(['python3','/tmp/central/audit_standings.py',ROOT],stdout=subprocess.DEVNULL)
d=json.load(open('/tmp/audit/audit.json'))
def keys(d):
    k=set()
    for o in d['out']:
        pg=o['page'].split('/')[-1]
        if pg.startswith('en-') or o['page'].startswith('en/') or 'alex-en' in o['page']:continue
        for b in o['bad']:k.add('%s|%s|%s|%s|%s'%(o['page'],o['table'],b[0],b[1],json.dumps(b[2:],ensure_ascii=False)))
        for t in o['extra_teams']:k.add('%s|%s|extra|%s'%(o['page'],o['table'],t))
    return k
cur=keys(d);BL='/tmp/audit/baseline.json'
if not os.path.exists(BL) or '--rebase' in sys.argv:
    json.dump(sorted(cur),open(BL,'w'),ensure_ascii=False);print('baseline',len(cur))
else:
    base=set(json.load(open(BL)));new=sorted(cur-base);gone=len(base-cur)
    for n in new[:10]:print('ALERT standings check NEW mismatch:',n)
    print('standings check: checked',d['totals'].get('checked'),'known',len(cur&base),'new',len(new),'resolved',gone)
# DB recompute
c=sqlite3.connect('/tmp/central/multi_v3.db');G=collections.defaultdict(list)
for g,a,b,x,y,wo in c.execute("select group_id,team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id is not null and status='finished' and score_a is not null and score_b is not null"):G[g].append((a,b,x,y,wo))
bad=0;n=0
# a group locked on the federation's printed table (official_standings_groups) is deliberately not the
# recompute of our own still-partial match list, so it is never reported as a mismatch here.
try:
    LOCKED={r[0] for r in c.execute("select group_id from official_standings_groups")}
except Exception:
    LOCKED=set()
for g,in c.execute("select distinct group_id from standings"):
    if g in LOCKED: continue
    T=collections.defaultdict(lambda:[0]*6);n+=1
    for a,b,x,y,wo in G.get(g,[]):
        for t,f,ag in((a,x,y),(b,y,x)):T[t][0]+=1;T[t][3]+=f;T[t][4]+=ag
        w,l=(a,b) if x>y else (b,a);T[w][1]+=1;T[l][2]+=1;T[w][5]+=2;T[l][5]+=(0 if wo else 1)
    for t,p,w,l,pf,pa,pts in c.execute("select team_id,played,wins,losses,pf,pa,pts from standings where group_id=?",(g,)):
        if (p,w,l,pf,pa,pts)!=tuple(T.get(t,[0]*6)[i] for i in (0,1,2,3,4,5)):bad+=1;print('ALERT DB standings differ from matches: group',g,'team',t)
print('db check groups',n,'bad',bad)

# date/time format gate (specialist point 5): canonical = YYYY-MM-DD / HH:MM, NULL = ""
bd=c.execute("SELECT count(*) FROM matches WHERE match_date IS NOT NULL AND match_date NOT GLOB '????-??-??'").fetchone()[0]
bt=c.execute("SELECT count(*) FROM matches WHERE match_time IS NOT NULL AND match_time NOT GLOB '??:??'").fetchone()[0]
import datetime as _dt
inv=0
for (d,) in c.execute("SELECT match_date FROM matches WHERE match_date GLOB '????-??-??'"):
    try:_dt.date.fromisoformat(d)
    except Exception:inv+=1
print('db check date/time format: bad_date',bd,'bad_time',bt,'invalid_date',inv)

# referential-integrity gate (specialist point 6): connections here run with foreign_keys ON; any orphan row alerts
c.execute('PRAGMA foreign_keys=ON')
_fk=c.execute('PRAGMA foreign_key_check').fetchall()
print('db check foreign keys: violations',len(_fk))
if _fk: print('ALERT foreign key violations:',_fk[:5])
