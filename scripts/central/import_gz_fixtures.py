# Imports the legacy static Giza U10-U13 fixtures pages (p/matches-gz-uNN-*.html) into the central DB (fixtures only, no scores). Idempotent. Usage: import_gz_fixtures.py [DBPATH]
import re,html,glob,sqlite3,sys,os,collections
DB=sys.argv[1] if len(sys.argv)>1 else '/tmp/central/multi_v3.db'
SRC='/tmp/gm/p/'
c=sqlite3.connect(DB)
T=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip()
AG={}
for code,mx,g,nm in [('u10-boys',10,'M','ناشئين تحت 10 سنة'),('u10-girls',10,'F','ناشئات تحت 10 سنة'),('u11-boys',11,'M','ناشئين تحت 11 سنة'),('u11-girls',11,'F','ناشئات تحت 11 سنة'),('u12-boys',12,'M','ناشئين تحت 12 سنة'),('u12-girls',12,'F','ناشئات تحت 12 سنة'),('u13-boys',13,'M','ناشئين تحت 13 سنة'),('u13-girls',13,'F','ناشئات تحت 13 سنة')]:
    r=c.execute("select id from age_groups where code=?",(code,)).fetchone()
    if not r:
        c.execute("insert into age_groups(code,max_age,gender,name_ar,results_allowed,team_level_only) values(?,?,?,?,0,1)",(code,mx,g,nm)); r=(c.execute("select last_insert_rowid()").fetchone()[0],)
        print('age group added',code)
    AG[code]=(r[0],nm)
SPECIAL={'وادي دجلة (1)':134,'وادي دجلة (2)':136}
clubs={n:i for i,n in c.execute("select id,name_ar from clubs where region_id=4 order by id desc")}
def club_for(base):
    if base in SPECIAL: return SPECIAL[base]
    if base in clubs: return clubs[base]
    c.execute("insert into clubs(name_ar,region_id) values(?,4)",(base,)); cid=c.execute("select last_insert_rowid()").fetchone()[0]; clubs[base]=cid
    print('club added',base,cid); return cid
def team_for(full):
    m=re.fullmatch(r'(.*?)\s*\(([^)]*)\)',full)
    if full in SPECIAL: base,sq=full,None
    elif m and not m.group(2).isdigit(): base,sq=m.group(1),m.group(2)
    else: base,sq=full,None
    cid=club_for(base)
    r=c.execute("select id from teams where club_id=? and squad_label is ? order by id limit 1",(cid,sq)).fetchone()
    if r: return r[0]
    c.execute("insert into teams(club_id,squad_label,name_ar) values(?,?,?)",(cid,sq,full)); t=c.execute("select last_insert_rowid()").fetchone()[0]
    print('team added',full,t); return t
VEN={'صيد أكتوبر':88}
tot=0
for f in sorted(glob.glob(SRC+'matches-gz-u*.html')):
    cat=re.search(r'matches-gz-(u\d+-(?:boys|girls))',f).group(1); agid,agn=AG[cat]
    tn='منطقة الجيزة '+agn
    if c.execute("select 1 from tournaments where name_ar=?",(tn,)).fetchone(): print('exists',tn); continue
    s=open(f,encoding='utf8').read(); b=s[s.find('<table'):]
    rows=[];date=None;ven=None
    for r in re.findall(r'<tr>.*?</tr>',b,re.S):
        if '<th' in r: continue
        cs=re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,re.S)
        if len(cs)==1:
            tx=T(cs[0]); d=re.search(r'(\d{2})/(\d{2})/(\d{4})',tx)
            if d: date='%s-%s-%s'%(d.group(3),d.group(2),d.group(1))
            elif tx.startswith('المجموعة'): pass
            else: ven=88 if tx=='صيد أكتوبر' else 87
            continue
        if len(cs)!=4 or not date: print('SKIP row',f,T(r)[:80]); continue
        parts=re.split(r'\s×\s',cs[2])
        if len(parts)!=2 or not re.fullmatch(r'\d{1,2}:\d{2}',T(cs[1])): print('SKIP row',f,T(r)[:80]); continue
        hr=[re.search(r'href="(t-gz-[^"]+\.html)"',p) for p in parts]
        rows.append((date,T(cs[1]).zfill(5),T(cs[0]),ven,T(parts[0]),hr[0].group(1) if hr[0] else None,T(parts[1]),hr[1].group(1) if hr[1] else None))
    c.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,starts_on,status) values(1,4,?,1,?,?,'active')",(agid,tn,min(r[0] for r in rows)))
    tid=c.execute("select last_insert_rowid()").fetchone()[0]
    c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,'مباريات',1,0,'league')",(tid,)); sid=c.execute("select last_insert_rowid()").fetchone()[0]
    for d,tm,court,v,a,ha,b2,hb in rows:
        ta=team_for(a); tb=team_for(b2)
        for t,nm,h in ((ta,a,ha),(tb,b2,hb)):
            if h and os.path.exists(SRC+h) and not c.execute("select 1 from team_page_link where team_id=? and lang='ar'",(t,)).fetchone():
                c.execute("insert into team_page_link(team_id,lang,ctx,name,page_slug) values(?,'ar','fixtures',?,?)",(t,nm,h))
        c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,court,venue_id,team_a_id,team_b_id,status,is_walkover,result_missing,version) values(?,?,?,?,?,?,?,?,'scheduled',0,0,1)",(tid,sid,d,tm,court,v,ta,tb))
    print('imported',tn,tid,len(rows)); tot+=len(rows)
c.commit(); print('total matches',tot)
