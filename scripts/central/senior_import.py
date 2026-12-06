# -*- coding: utf-8 -*-
"""Import the senior leagues (Premier B women, First Division men) from the live pages (git tag = state before this update) into the central DB.
usage: senior_import.py DBPATH   (idempotent: refuses if the tournaments already exist)"""
import sys,re,sqlite3,subprocess,html,json
DB=sys.argv[1]; TAG='backup-before-women-b-week8-2026-11-29'
def show(f): return subprocess.run(['git','-C','/tmp/gm','show',TAG+':'+f],capture_output=True).stdout.decode('utf8')
def blk(x,i): return re.search(r'<details class="grp" id="%s">.*?</details>'%i,x,re.S).group(0)
def txt(s): return html.unescape(re.sub(r'<[^>]+>','',s)).strip()
def cells(row): return re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)
def lnk(c):
    m=re.search(r'<a class="tl" href="([^"]+)">([^<]*)</a>',c); return (html.unescape(m.group(2)).strip(),m.group(1)) if m else (txt(c),None)
db=sqlite3.connect(DB); db.execute('pragma foreign_keys=on')
assert not db.execute("select 1 from tournaments where name_ar in ('الدرجة الأولى رجال','الدوري الممتاز (ب) سيدات')").fetchone(),'already imported'
db.executescript("""
CREATE TABLE IF NOT EXISTS match_side_link(match_id INTEGER NOT NULL REFERENCES matches(id), lang TEXT NOT NULL, side TEXT NOT NULL, name TEXT NOT NULL, page_slug TEXT, PRIMARY KEY(match_id,lang,side));
CREATE TABLE IF NOT EXISTS team_page_link(team_id INTEGER NOT NULL REFERENCES teams(id), lang TEXT NOT NULL, ctx TEXT NOT NULL, name TEXT NOT NULL, page_slug TEXT, PRIMARY KEY(team_id,lang,ctx));
""")
db.execute("insert or ignore into regions(id,name_ar,name_en) values(8,'الدوريات الوطنية (كبار)','National leagues (seniors)')")
db.execute("insert or ignore into age_groups(code,max_age,gender,name_ar,name_en,results_allowed,team_level_only) values('men-senior',99,'M','رجال','Men',1,0),('women-senior',99,'F','سيدات','Women',1,0)")
ag={c:i for i,c in db.execute('select id,code from age_groups')}
def mk_tourn(name,en,agc):
    c=db.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,name_en,starts_on,status) values(1,8,?,1,?,?,?, 'active')",(ag[agc],name,en,'2026-09-01')); return c.lastrowid
TEAM={}   # (league,ar)->team_id
def norm(x): return re.sub(r'[\sأإآ]','ا' if False else '',x.replace('أ','ا').replace('إ','ا').replace('آ','ا'))
def team(league,ar,en,ar_slug,en_slug,ctx='main'):
    k=(league,norm(ar))
    if k not in TEAM:
        cid=db.execute("insert into clubs(name_ar,name_en,slug,region_id) values(?,?,?,8)",(ar,en,'sr:%s:%s'%(league,ar))).lastrowid
        TEAM[k]=db.execute("insert into teams(club_id,squad_label,name_ar,name_en) values(?,NULL,?,?)",(cid,ar,en)).lastrowid
    t=TEAM[k]
    for lang,nm,sl in (('ar',ar,ar_slug),('en',en,en_slug)):
        db.execute("insert or replace into team_page_link values(?,?,?,?,?)",(t,lang,ctx,nm,sl))
    return t
def stage(t,name,o,hs): return db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,'league')",(t,name,o,hs)).lastrowid
GN=['المجموعة الأولى','المجموعة الثانية','المجموعة الثالثة','المجموعة الرابعة']
# ------------- men first division -------------
TM=mk_tourn('الدرجة الأولى رجال','First Division, Men','men-senior')
S1=stage(TM,'حتى لقطة الترتيب (26-11-2026)',1,0); S2=stage(TM,'بعد اللقطة',2,1)
sa=blk(show('p/standings.html'),'d-first-men'); se=blk(show('en/p/en-standings.html'),'d-first-men')
ra=blk(show('p/results.html'),'d-first-men'); re_=blk(show('en/p/en-results.html'),'d-first-men')
def tables(b): return re.findall(r'<tbody>(.*?)</tbody>',b,re.S)
GRP={}; gid={}
for gi,(ta,te) in enumerate(zip(tables(sa),tables(se))):
    g=db.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)",(S2,GN[gi],gi+1)).lastrowid; gid[gi]=g
    for ra_,re2 in zip(re.findall(r'<tr>(.*?)</tr>',ta,re.S),re.findall(r'<tr>(.*?)</tr>',te,re.S)):
        ca,ce=cells(ra_),cells(re2); (an,asl),(en,esl)=lnk(ca[1]),lnk(ce[1])
        t=team('men',an,en,asl,esl,'standings'); GRP[t]=g
        db.execute("insert or ignore into group_teams values(?,?)",(g,t)); db.execute("insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)",(TM,t))
        n=[int(txt(c)) for c in ca[0:1]+ca[2:]]
        as_of='2026-11-26'
        db.execute("insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,pf,pa,diff,pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?)",(TM,GN[gi],n[0],an,n[1],n[2],n[3],n[4],n[5],n[6],n[7],'p/standings.html (live page state before 2026-11-29)','as_of=%s'%as_of))
# results (stage 1): AR first number = away score; EN first = home
def days(b): 
    parts=re.split(r'<h3 class="wp-block-heading">',b)[1:]
    out=[]
    for p in parts:
        d=re.search(r'#day-(\d{4}-\d\d-\d\d)',p).group(1); out.append((d,re.findall(r'<tr>(.*?)</tr>',p.split('<tbody>')[1].split('</tbody>')[0],re.S)))
    return out
for (d,rows_a),(d2,rows_e) in zip(days(ra),days(re_)):
    assert d==d2
    for r1,r2 in zip(rows_a,rows_e):
        c1,c2=cells(r1),cells(r2); (h,hs),(a,as_)=lnk(c1[0]),lnk(c1[2]); (he,hes),(ae,aes)=lnk(c2[0]),lnk(c2[2])
        th=team('men',h,he,hs,hes,'results'); ta=team('men',a,ae,as_,aes,'results'); sc=txt(c1[1])
        grp=GRP[th]; assert GRP[ta]==grp,(h,a)
        if 'مؤجلة' in sc:
            mi=db.execute("insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,status,notes) values(?,?,?,NULL,?,?,'postponed',?)",(TM,S2,grp,th,ta,'scheduled=%s'%d)).lastrowid
        else:
            x,y=[int(v) for v in re.findall(r'\d+',sc)]; # ar: away - home
            mi=db.execute("insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,score_a,score_b,status) values(?,?,?,?,?,?,?,?,'finished')",(TM,S1,grp,d,th,ta,y,x)).lastrowid
        for lang,side,(nm,sl) in (('ar','a',(h,hs)),('ar','b',(a,as_)),('en','a',(he,hes)),('en','b',(ae,aes))):
            db.execute("insert into match_side_link values(?,?,?,?,?)",(mi,lang,side,nm,sl))
# ------------- women premier B -------------
src=open('/tmp/womenb.py',encoding='utf8').read()
ns={}; exec(src.split("for r in G1+G2:")[0].replace("R='/tmp/gm/'","R=''"),ns)
N=ns['N']; G1=ns['G1']; G2=ns['G2']
TW=mk_tourn('الدوري الممتاز (ب) سيدات','Premier League B, Women','women-senior')
W1=stage(TW,'الذهاب (الأسابيع 1-7)',1,0); W2=stage(TW,'الإياب',2,1)
WG={}
for gi,rows in enumerate((G1,G2)):
    g=db.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)",(W2,GN[gi],gi+1)).lastrowid
    for rk,(k,p,w,l,f,a,d,pt) in enumerate(rows,1):
        ar,en,sl=N[k]; t=team('wb',ar,en,sl,sl,'main'); WG[k]=(g,t)
        db.execute("insert or ignore into group_teams values(?,?)",(g,t)); db.execute("insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)",(TW,t))
        db.execute("insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,pf,pa,diff,pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?)",(TW,GN[gi],rk,ar,p,w,l,f,a,d,pt,'p/standings.html (live page state before 2026-11-29)','after_week=7; مصر للبترول: خصم نقطة انسحاب مضمّن في النقاط'))
FX=[('G1',[('giyad','dg',49,77),('qanat','oct',41,90),('qah','tram',24,25),('petrol','ghaba',78,45)]),('G2',[('remo','tayaran',86,55),('rowad','raya',49,66),('zayed','maadi',28,71),('smouha','obour',33,46)])]
for gk,games in FX:
    for h,a,hs,as_ in games:
        g=WG[h][0]; assert WG[a][0]==g
        note='' if h=='qanat' else 'new_2026-11-29: source=third-party graphic (أسرة كرة السلة) 2026-11-28 results'
        db.execute("insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,score_a,score_b,status,notes,round_no) values(?,?,?,'2026-11-28',?,?,?,?,'finished',?,8)",(TW,W2,g,WG[h][1],WG[a][1],hs,as_,note))
# the 2 men's postponed games: scores taken from the standings difference (graphic of 2026-11-28), not written in any source
def mid(a,b): return db.execute("select m.id from matches m join teams x on x.id=m.team_a_id join teams y on y.id=m.team_b_id where m.tournament_id=? and x.name_ar=? and y.name_ar=? and m.status='postponed'",(TM,a,b)).fetchone()[0]
for a,b,sa_,sb_ in (('م ش النصر','دسوق',57,84),('ريمو','هليوليدو',72,63)):
    db.execute("update matches set status='finished',score_a=?,score_b=?,notes=? where id=?",(sa_,sb_,'new_2026-11-29: scheduled=2026-11-26; date unknown; score inferred from the 2026-11-28 standings graphic difference (أسرة كرة السلة), not stated in any source',mid(a,b)))
db.execute("insert into import_batches(started_at,source,source_commit) values(datetime('now'),'senior_import.py from live pages',?)",(TAG,))
db.commit(); print('ok',TM,TW, db.execute('select count(*) from matches where tournament_id in (?,?)',(TM,TW)).fetchone())
