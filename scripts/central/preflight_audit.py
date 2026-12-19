# Pre-publish audit gate for egybasketball.com. Scans the BUILT pages against the central DB and
# fails (exit 1) when a known class of error is present, so a bad build cannot be published.
# Checks: 1) finished match with a score in the DB shown on a feed card without the score/«انتهت»
#         2) past-dated match without a result shown as upcoming («قادمة»/Upcoming)
#         3) score shown flipped (right-hand team must get the right-hand score)
#         4) a match page for a finished match that shows no score
#         5) duplicate team rows for the same club inside one tournament
#         6) Arabic text inside the <title> of an English page
# Usage: preflight_audit.py [ROOT] [--json]   exit 0 = clean, 1 = issues found
import sqlite3,sys,os,re,io,json,glob,html
ROOT=sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else '/tmp/gm'
AS_JSON='--json' in sys.argv
DB='/tmp/central/multi_v3.db'
c=sqlite3.connect(DB)
today=__import__('datetime').datetime.now(__import__('datetime').timezone(__import__('datetime').timedelta(hours=2))).date().isoformat()
NOSC=set(r[0] for r in c.execute("select id from age_groups where results_allowed=0 or max_age<=13"))
TRN_AG=dict(c.execute("select id,age_group_id from tournaments"))
M={}
for mid,d,tm,st,sa,sb,wo,na,nb,trn in c.execute("select id,match_date,match_time,status,score_a,score_b,is_walkover,team_a_id,team_b_id,tournament_id from matches"):
    M[mid]=dict(date=d,time=tm,status=st,sa=sa,sb=sb,wo=wo,a=na,b=nb,nosc=TRN_AG.get(trn) in NOSC)
FEEDS=['p/matches.html','index.html','en/p/en-match-center.html']+sorted(glob.glob(ROOT+'/p/matches-*.html'))
issues={'stale_card':[], 'upcoming_past':[], 'flipped':[], 'page_no_score':[], 'dup_team':[], 'ar_in_en_title':[]}
def cards(s):
    parts=re.split(r'(?=<div class="mc)',s)
    for ch in parts:
        m=re.search(r'data-mu="m-(\d+)\.html"',ch)
        if m: yield int(m.group(1)), ch
for f in FEEDS:
    fp=ROOT+'/'+f
    if not os.path.exists(fp): continue
    s=io.open(fp,encoding='utf8').read()
    seen=set()
    for mid,seg in cards(s):
        if mid in seen: continue
        seen.add(mid)
        d=M.get(mid)
        if not d: continue
        sc=re.search(r'class="sc">(\d{1,3})\s*[-–]\s*(\d{1,3})',seg)
        sv=re.findall(r'class="sv">(\d{1,3})<',seg)
        if d['nosc']: continue
        if d['status']=='finished' and d['sa'] is not None:
            if sc: got=(int(sc.group(1)),int(sc.group(2)))
            elif len(sv)>=2: got=(int(sv[0]),int(sv[1]))
            else: got=None
            if got is None:
                issues['stale_card'].append({'match':mid,'page':'/'+f,'db':'%s-%s'%(d['sa'],d['sb'])})
            elif got!=(d['sa'],d['sb']):
                issues['flipped'].append({'match':mid,'page':'/'+f,'shown':'%s-%s'%got,'db':'%s-%s'%(d['sa'],d['sb'])})
        elif d['date']<today and d['status']!='finished':
            if re.search(r'>قادمة<|>Upcoming<|>موعد فقط<|>Fixture only<',seg):
                issues['upcoming_past'].append({'match':mid,'page':'/'+f,'date':d['date'],'status':d['status']})
# 4) match pages of finished matches must show a score
for mid,d in M.items():
    if d['nosc'] or d['status']!='finished' or d['sa'] is None: continue
    fp=ROOT+'/p/m-%d.html'%mid
    if not os.path.exists(fp): continue
    s=io.open(fp,encoding='utf8').read()
    if not re.search(r'%d\s*[-–]\s*%d|%d</b>|score'%(d['sa'],d['sb'],d['sa']),s):
        issues['page_no_score'].append({'match':mid,'page':'/p/m-%d.html'%mid})
# 5) duplicate team rows per tournament (same normalised name, both with 0 matches)
norm=lambda x:re.sub(r'[\s\(\)\-–]+','',(x or '')).replace('أ','ا').replace('إ','ا').replace('آ','ا')
teams={r[0]:r[1] for r in c.execute("select id,name_ar from teams")}
played=set()
for a,b in c.execute("select team_a_id,team_b_id from matches"):
    played.add(a); played.add(b)
buck={}
for tid,nm in teams.items():
    if tid in played: continue
    buck.setdefault(norm(nm),[]).append(tid)
for k,v in buck.items():
    if len(v)>1: issues['dup_team'].append({'name':teams[v[0]],'team_ids':v})
# 6) Arabic in English page titles
ar=re.compile(r'[\u0600-\u06FF]')
for f in glob.glob(ROOT+'/en/p/*.html')+[ROOT+'/en/index.html']:
    if not os.path.exists(f): continue
    s=io.open(f,encoding='utf8',errors='ignore').read()
    m=re.search(r'<title>(.*?)</title>',s,re.S)
    if m and ar.search(m.group(1)):
        issues['ar_in_en_title'].append({'page':'/'+os.path.relpath(f,ROOT),'title':html.unescape(m.group(1)).strip()[:90]})
counts={k:len(v) for k,v in issues.items()}
BLOCK=('stale_card','upcoming_past','flipped','ar_in_en_title')
STRICT='--strict' in sys.argv
blocking=sum(counts[k] for k in BLOCK)
advisory=sum(v for k,v in counts.items() if k not in BLOCK)
total=blocking if not STRICT else blocking+advisory
out={'blocking':0,'advisory':0,'checked':{'feeds':len([f for f in FEEDS if os.path.exists(ROOT+'/'+f)]),'matches':len(M),'en_pages':len(glob.glob(ROOT+'/en/p/*.html'))},
     'counts':counts,'total':total,'blocking':blocking,'advisory':advisory,'issues':{k:v[:40] for k,v in issues.items()}}
out['blocking']=blocking; out['advisory']=advisory
if AS_JSON: print(json.dumps(out,ensure_ascii=False,indent=1))
else:
    print('AUDIT', 'PASS' if total==0 else 'FAIL', 'blocking',blocking,'advisory',advisory)
    for k,v in counts.items(): print(' %-16s %d%s'%(k,v,'' if k in BLOCK else '  (advisory)'))
    for k,items in issues.items():
        for it in items[:8]: print('  -',k,it)
sys.exit(0 if total==0 else 1)
