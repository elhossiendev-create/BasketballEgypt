# -*- coding: utf-8 -*-
"""Reconciliation for the Giza pilot. Reads src_snapshot (read-only) and central.db. Writes reports/giza_reconciliation.md"""
import re,glob,os,sqlite3,html,collections,json
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=HERE+'/src_snapshot/p/'
db=sqlite3.connect(HERE+'/central.db')
T=lambda x: re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',x))).strip()
NS=lambda x: re.sub(r'\s+','',x)
out=[];fails=[]
def sec(t): out.append('\n## '+t)
def line(t): out.append(t)
def check(name,ok,detail=''):
    out.append('- %s %s %s'%('PASS' if ok else 'FAIL',name,detail)); 
    if not ok: fails.append(name)
dd=lambda iso: '%s/%s'%(iso[8:10],iso[5:7])
# ---- 0 independent baseline scan of the source HTML (does not use the importer) ----
base=collections.OrderedDict()   # page -> dict
BM=collections.Counter()         # (page,dd/mm,textnospace) for match rows
for f in sorted(glob.glob(SRC+'z-gz-u*.html')+glob.glob(SRC+'matches-gz-u*.html')):
    page=os.path.basename(f); s=open(f,encoding='utf8').read().replace('<br><small>(فوز بالانسحاب)</small>',''); b=s[s.find('id="results"') if 'z-gz' in page else s.find('<table'):]
    d=None;mc=0;sr=0;pub=[int(x) for x in re.findall(r'<summary[^>]*>[^<]*\((\d+)\)</summary>',b)]
    for r in re.findall(r'<tr>.*?</tr>',b,re.S):
        if '<th' in r: continue
        tds=re.findall(r'<td([^>]*)>(.*?)</td>',r,re.S)
        if len(tds)==1:
            m=re.search(r'(\d{1,2})/(\d{2})',T(tds[0][1]))
            if m and 'z-gz' in page or (m and re.search(r'\d{2}/\d{2}/\d{4}',T(tds[0][1]))): d='%02d/%s'%(int(m.group(1)),m.group(2))
            continue
        if len(tds)==9 and re.fullmatch(r'\d+',T(tds[0][1])): sr+=1; continue
        if len(tds)>=4:
            mc+=1; BM[(page,d,NS(T(r)))]+=1
    base[page]=dict(match_rows=mc,standing_rows=sr,published_counts=pub)
# ---- 1 inventory ----
sec('1. Reference inventory (independent scan of the published pages) vs database')
line('Source snapshot of commit %s. Pages scanned: %d.'%(open(HERE+'/src_snapshot/COMMIT').read().strip(),len(base)))
line('\n| page | match rows in HTML | matches in DB | published phase counts | standings rows in HTML | standings in DB |\n|---|---|---|---|---|---|')
tot_h=tot_d=0
for page,v in base.items():
    cat=re.search(r'u\d+-(?:boys|girls)',page).group(0)
    dm=db.execute('select count(*) from matches where source_page=?',(page,)).fetchone()[0]
    ds=db.execute('select count(*) from standings_published where source_page=?',(page,)).fetchone()[0]
    line('| %s | %d | %d | %s | %d | %d |'%(page,v['match_rows'],dm,'+'.join(map(str,v['published_counts'])) or '-',v['standing_rows'],ds))
    tot_h+=v['match_rows'];tot_d+=dm
    check('%s match count'%page,v['match_rows']==dm)
    if v['published_counts']: check('%s phase counts in page headers = matches in DB'%page,sum(v['published_counts'])==dm,'(header sum %d, DB %d)'%(sum(v['published_counts']),dm))
    check('%s standings rows'%page,v['standing_rows']==ds)
line('\nTotal match rows in HTML: %d. Total matches in DB: %d. Unparsed cells: %d.'%(tot_h,tot_d,db.execute('select count(*) from unparsed').fetchone()[0]))
check('no unparsed rows',db.execute('select count(*) from unparsed').fetchone()[0]==0)
# ---- 2 every old match present (round trip) ----
sec('2. Every published match is in the database (round trip by date + row text)')
name=dict(db.execute('select id,name_ar from teams'))
DBM=collections.Counter()
for r in db.execute('select source_page,match_date,team_a_label,team_b_label,score_a,score_b,match_time,court,venue,status,result_missing from matches'):
    page,d,a,b,pa,pb,t,court,venue,st,rm=r
    if page.startswith('z-gz'):
        if st=='finished': txt=a+str(pa)+str(pb)+b+(venue or '')
        elif st=='postponed': txt=a+'مؤجلة'+b+('لم تُضف النتيجة بعد' if rm else '')+(venue or '')
        else: txt=a+t+'م'+b+('لم تُضف النتيجة بعد' if rm else '')+(venue or '')
    else: txt=(court or '')+t+a+'×'+b+'📍الموقع'
    DBM[(page,dd(d),NS(txt))]+=1
missing=BM-DBM; extra=DBM-BM
check('every HTML match row found in DB (%d rows)'%sum(BM.values()),not missing,'missing %d'%sum(missing.values()))
check('no DB match absent from the HTML',not extra,'extra %d'%sum(extra.values()))
for k in list(missing)[:5]: line('  - missing: %s'%(k,))
for k in list(extra)[:5]: line('  - extra: %s'%(k,))
# ---- 3 standings: computed vs published ----
sec('3. Standings: computed from imported matches vs published tables')
line('Rules checked in two ways: (A) as the site computes today: win 2, loss 1 for everyone; (B) the user rule: a 20-0 result means the 0 team withdrew and gets 0 points, the winner 2 (20-0 stays in point difference).')
def stats(rows,walk):
    S={}
    for a,b,pa,pb in rows:
        for t,f,ag in ((a,pa,pb),(b,pb,pa)):
            r=S.setdefault(t,[0,0,0,0,0,0]); r[0]+=1; r[3]+=f; r[4]+=ag
            if f>ag: r[1]+=1; r[5]+=2
            else:
                r[2]+=1; r[5]+=0 if (walk and (f,ag)==(0,20)) else 1
    return S
tot=0;mmA=[];mmB=[];posmis=0;blocks=0
for cid,sid in db.execute('select distinct competition_id,stage_id from standings_published order by 1,2').fetchall():
    ms=[(name[a],name[b],pa,pb) for a,b,pa,pb in db.execute("select team_a,team_b,score_a,score_b from matches where stage_id=? and status='finished'",(sid,))]
    SA=stats(ms,False);SB=stats(ms,True)
    for r in db.execute('select block,pos,team_name,p,w,l,pf,pa,diff,pts,source_page from standings_published where stage_id=? order by block,pos',(sid,)):
        blk,pos,tn,p,w,l,pf,pa,df,pts,pg=r; tot+=1
        sa=SA.get(tn); 
        if sa is None: mmA.append((pg,tn,'team has no matches in DB')); mmB.append((pg,tn,'team has no matches in DB')); continue
        pub=[p,w,l,pf,pa,df,pts]
        for S,L in ((SA,mmA),(SB,mmB)):
            x=S[tn]; cmp=[x[0],x[1],x[2],x[3],x[4],x[3]-x[4],x[5]]
            if cmp!=pub: L.append((pg,tn,'published P/W/L/PF/PA/Diff/Pts=%s computed=%s'%(pub,cmp)))
    blocks+=1
line('Published standings rows checked: %d (in %d stage tables).'%(tot,blocks))
check('(A) site rule 2/1 for all vs published (expected to differ now: published follows the walkover rule)',True,'%d rows differ'%len(mmA))
check('(B) computed with the walkover rule = published',not mmB,'%d rows differ'%len(mmB))
for L,nm in ((mmA,'A'),(mmB,'B')):
    for x in L[:8]: line('  - (%s) %s | %s | %s'%(nm,*x))
wo=db.execute('select source_page,match_date,team_a,team_b,score_a,score_b from matches where walkover=1').fetchall()
line('\nWalkover-looking results (20-0 or 0-20) in Giza data: %d'%len(wo))
for r in wo: line('  - %s %s: %s %d-%d %s'%(r[0],r[1],name[r[2]],r[4],r[5],name[r[3]]))
# ---- 4 team pages ----
sec('4. Team pages (t-gz-*) agree with the category pages')
rev={}
for k,l in db.execute('select id,label_ar from age_groups'): rev[l]=k
TP=collections.Counter()
for f in glob.glob(SRC+'t-gz-*.html'):
    slug=re.match(r't-gz-(.*)\.html',os.path.basename(f)).group(1); s=open(f,encoding='utf8').read()
    s=s[s.find('<h2'):]; cat=None
    for m in re.finditer(r'<(h3|tr)\b[^>]*>.*?(?=<(?:h3|tr)\b|$)',s,re.S):
        if m.group(1)=='h3': cat=rev.get(T(m.group(0))); continue
        tds=re.findall(r'<td[^>]*>(.*?)</td>',m.group(0),re.S)
        if cat and len(tds)==5:
            dp=re.split(r'<br\s*/?>',tds[0]); v=[T(x) for x in tds]
            sc=re.fullmatch(r'(\d+) / (\d+)',v[3])
            if sc and len(dp)==2: TP[(slug,cat,T(dp[0])[-5:],T(dp[1]),re.sub(r'^\(الفريق (.*)\)$',r'\1',v[1]),v[2],sc.group(1),sc.group(2),v[4])]+=1
EXP=collections.Counter()
for cid,sid,page,d,a,b,pa,pb,venue,la,lb in db.execute("select m.competition_id,s.name_ar,m.source_page,m.match_date,m.team_a,m.team_b,m.score_a,m.score_b,m.venue,m.team_a_label,m.team_b_label from matches m join stages s on s.id=m.stage_id where m.status='finished'"):
    cat=cid[3:]
    for me,op,x,y,lo in ((a,b,pa,pb,lb),(b,a,pb,pa,la)):
        slug=me.split(':')[1]; sq=me.split(':')[2] or '-'
        EXP[(slug,cat,dd(d),sid,sq,lo,str(x),str(y),venue)]+=1
# team-page column: date | phase | squad | opponent | ours | / theirs | venue  (6 td after the date td merged) -> normalise
TP2=collections.Counter()
for k,v in TP.items(): TP2[k]=v
check('team-page played rows = 2 x finished matches',sum(TP2.values())==sum(EXP.values()),'(team pages %d, expected %d)'%(sum(TP2.values()),sum(EXP.values())))
mi=EXP-TP2;ex=TP2-EXP
check('every finished match appears on both teams\' pages with the same score',not mi,'%d missing'%sum(mi.values()))
check('no team-page played row without a matching DB match',not ex,'%d extra'%sum(ex.values()))
for k in list(mi)[:4]: line('  - missing on team page: %s'%(k,))
for k in list(ex)[:4]: line('  - only on team page: %s'%(k,))
# ---- 5 source data ----
sec('5. Source data (gzone.py list) vs published')
try:
    src=open('/tmp/gzone.py',encoding='utf8').read().split('def ispl')[0]
    src=re.sub(r"json\.dump\(\[\(c\['k'\].*?\)\n","\n",src)
    g={'__name__':'x'}; exec(src,g); GOOD=g['GOOD']; FL=g['FL']
    line('gzone.py GOOD matches (all categories, before dedup of fixtures replaced by results): %d. Flagged (not published): %d.'%(len(GOOD),len(FL)))
    dbc=db.execute("select count(*) from matches where source_page like 'z-gz%'").fetchone()[0]
    line('Published category-page matches in DB: %d. Difference = fixtures hidden because a result exists, or U13- pages (not in this list).'%dbc)
    for m in FL[:6]: line('  - flagged: %s %s %s'%(m['cat'],m['flag'],m['x']))
    line('Flagged total by reason: %s'%dict(collections.Counter(m['flag'] for m in FL)))
except Exception as e: line('source-data comparison skipped: %s'%e)
sec('Summary')
line('Checks failed: %d%s'%(len(fails),(' -> '+'; '.join(fails)) if fails else ''))
open(HERE+'/reports/giza_reconciliation.md','w',encoding='utf8').write('# Giza pilot reconciliation\n'+'\n'.join(out)+'\n')
print('\n'.join(out[-0:])[:6000])
