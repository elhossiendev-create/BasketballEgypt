# -*- coding: utf-8 -*-
"""Generate public team pages (one per team per tournament) from the central DB into /tmp/gm/p. NEW FILES ONLY.
usage: gen_team_pages.py REGION_ID [--dry]   Guard: never overwrites a file that is not in the manifest (prints ALERT)."""
import os,sys,re,glob,html,json,hashlib,collections
REG=int(sys.argv[1]); DRY='--dry' in sys.argv
OUT='/tmp/gm/p' if not DRY else '/tmp/central/team_live_dry'; os.makedirs(OUT,exist_ok=True)
os.environ['TEAM_OUT']=OUT
sys.path.insert(0,'/tmp/central'); import team_pages as tp
tp.LIVE=True; db=tp.db
CFG={2:('cai',lambda c,mx:('c-%s.html'%c),'none',True),3:('alx',lambda c,mx:('s-alexandria-u%d.html'%mx),'none',True),4:('gz',lambda c,mx:('z-gz-%s.html'%c),'db',True),
     5:('bhr',lambda c,mx:('z-bhr-%s.html'%c),'imported',False),6:('shq',lambda c,mx:('z-shq-%s.html'%c),'none',True),7:('ps',lambda c,mx:('z-ps-%s.html'%c),'imported',False)}
PFX,BACKF,STM,SHOWUP=CFG[REG]
tp.STMODE=STM; tp.SHOWUP=SHOWUP
MAN='/tmp/central/team_manifest_%d.json'%REG
man=json.load(open(MAN)) if os.path.exists(MAN) else {}
RP={'t-gz-':4,'t-alex-':3,'t-shq-':6,'t-ps-':7,'t-bhr-':5}
def preg(b):
    for p,r in RP.items():
        if b.startswith(p): return r
    return 2
h1={}; anch=collections.defaultdict(set)
for f in glob.glob('/tmp/gm/p/*.html'):
    b=os.path.basename(f); s0=open(f,encoding='utf8').read()
    if b.startswith('t-') and not re.search(r'-u\d\d-(boys|girls)',b) and preg(b)==REG:
        m=re.search(r'<h1 class="pt">([^<]*)</h1>',s0)
        if m: h1.setdefault(html.unescape(m.group(1)).strip(),set()).add(b[:-5])
    for h,n in re.findall(r'<a [^>]*href="(t-[^"#]*\.html)"[^>]*>([^<]*)</a>',s0):
        if preg(h)==REG and not re.search(r'-u\d\d-(boys|girls)',h): anch[html.unescape(n).strip()].add(h[:-5])
SQ={'أ':'a','ب':'b','ج':'c'}
ents=db.execute("select tr.id,a.code,a.max_age,a.name_ar,t.id,t.name_ar,t.squad_label,c.name_ar from tournament_teams tt join teams t on t.id=tt.team_id join clubs c on c.id=t.club_id join tournaments tr on tr.id=tt.tournament_id join age_groups a on a.id=tr.age_group_id where tr.region_id=? order by tr.id,t.id",(REG,)).fetchall()
BASEC={}; SKIPPED=set()
# Slug bases decided from live-site evidence / site convention (see report): (region, DB club name) -> base
OVR={(3,'الاتحاد السكندري'):'t-alex-ittihad',                           # renamed club 35 (was الاتحاد): keep published slugs stable
     (2,'م.ش.التجمع الاول'):'t-markaz-shabab-el-tagamoa-el-awal',   # live squad pages -a/-b of this club already use this base
     (2,'المصرية الاتصالات'):'t-telecom-egypt-2',                    # variant spelling of an existing club: site convention is the original slug + -2
     (2,'دجلة المعادي'):'t-degla-maadi',                             # 'دجلة X' -> t-degla-X (t-degla-lotus, t-degla-palms)
     (2,'سيتي كلوب'):'t-city-club',                                  # 'سيتي كلوب X' -> t-city-club-X
     (6,'الصفوه (الشرقية)'):'t-shq-safwa',(6,'الصفوه أ (الشرقية)'):'t-shq-safwa',(6,'الصفوه ب (الشرقية)'):'t-shq-safwa'}
SQN={(6,'الصفوه أ (الشرقية)'):'أ',(6,'الصفوه ب (الشرقية)'):'ب'}   # squad letter taken from the club name (teams 251/252 play each other)
def base(cn):
    if cn in BASEC: return BASEC[cn]
    if (REG,cn) in OVR: BASEC[cn]=OVR[(REG,cn)]; return BASEC[cn]
    c=h1.get(cn) or set()
    if len(c)!=1: c=anch.get(cn) or set()
    BASEC[cn]=c.copy().pop() if len(c)==1 else None
    if BASEC[cn] is None: SKIPPED.add(cn)
    return BASEC[cn]
byt=collections.defaultdict(dict); slugs={}
shared=collections.defaultdict(set)
for e in ents:
    if e[2]>13 and base(e[7]): shared[base(e[7])].add(e[7])
for tid,code,mx,an,team,tn,sq,cn in ents:
    if mx<=13: continue          # U13 and younger: fixtures only, no team pages
    b0=base(cn)
    if not b0: continue
    sq=sq or SQN.get((REG,cn))
    s=b0+'-'+code+('-'+SQ[sq] if sq else '')
    if len(shared[b0])>1 and (REG,cn) not in OVR:        # two DB clubs share one live club page: keep them apart by the number in the name
        m=re.search(r'(\d+)\s*$',cn)
        if not m:
            SKIPPED.add(cn); continue
        s+='-'+m.group(1)
    slugs[(tid,team)]=s; byt[tid][tn]=s+'.html'
import collections as _c
_cnt=_c.Counter(slugs.values())
for _k,_v in _cnt.items():
    if _v>1: print('DUP',_k,[(k,db.execute('select name_ar,squad_label,club_id from teams where id=?',(k[1],)).fetchone() if isinstance(k[1],int) else k[1]) for k,v in slugs.items() if v==_k])
_seen={}
for _k in sorted(list(slugs)):
    _v=slugs[_k]
    if _v in _seen:
        print('SKIP second tournament for slug',_v,_k); del slugs[_k]
        for _tn,_f in list(byt[_k[0]].items()):
            if _f==_v+'.html' and _k[1]!=None and 0: pass
    else: _seen[_v]=_k
for _k in list(slugs):
    if not os.path.exists('/tmp/gm/p/'+slugs[_k]+'.html'): print('NO LIVE PAGE, skipped (not creating):',slugs[_k]); del slugs[_k]
json.dump({v+'.html':[k[0],k[1]] for k,v in slugs.items()},open('/tmp/central/slugmap_%d.json'%REG,'w'))
_lm={}
for tid,code,mx,an,team,tn,sq,cn in ents:
    if mx>13 and (tid,team) in slugs: _lm.setdefault(CFG[REG][1](code,mx),{})[tn]=slugs[(tid,team)]+'.html'
json.dump(_lm,open('/tmp/central/linkmap_%d.json'%REG,'w'),ensure_ascii=False)
PILOT={'t-gz-zamalek-u16-boys-a.html'}   # the only team page open to search engines (user approved 29/11)
def pilot_seo(path,tn,an,regname,club_slug,back_href,back_lbl,hub):
    import json as _j
    h=open(path,encoding='utf8').read()
    if '<!--seo-custom-->' in h: return
    url='https://egybasketball.com/p/'+os.path.basename(path)
    h=h.replace('<meta name="robots" content="noindex,nofollow">','')
    title='%s %s | نتائج ومباريات %s | Egy Basketball'%(tn,an,regname)
    desc='نتائج ومباريات وترتيب فريق %s في بطولة %s %s: النتائج السابقة والمباريات القادمة وترتيب المجموعة.'%(tn,regname,an)
    ld={'@context':'https://schema.org','@graph':[
      {'@type':'SportsTeam','name':'%s - %s'%(tn,an),'sport':'Basketball','url':url,'inLanguage':'ar-EG','memberOf':{'@type':'SportsOrganization','name':'الزمالك','url':'https://egybasketball.com/p/'+club_slug+'.html'}},
      {'@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':1,'name':'الرئيسية','item':'https://egybasketball.com/'},
        {'@type':'ListItem','position':2,'name':regname,'item':'https://egybasketball.com/p/'+hub},
        {'@type':'ListItem','position':3,'name':'%s %s'%(regname,an),'item':'https://egybasketball.com/p/'+back_href},
        {'@type':'ListItem','position':4,'name':tn,'item':url}]}]}
    E_=html.escape
    tags=('<!--seo-custom--><link rel="canonical" href="%s"><meta name="description" content="%s"><meta name="robots" content="index,follow,max-image-preview:large">'
      '<meta property="og:type" content="website"><meta property="og:site_name" content="Egy Basketball"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:locale" content="ar_EG">'
      '<meta name="twitter:card" content="summary"><script type="application/ld+json">%s</script>')%(url,E_(desc),E_(title),E_(desc),url,_j.dumps(ld,ensure_ascii=False))
    h=re.sub(r'<title>.*?</title>','<title>%s</title>'%E_(title,quote=False),h,count=1,flags=re.S)
    h=re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>','',h)
    h=re.sub(r'<link[^>]*rel="canonical"[^>]*>','',h)
    h=h.replace('</head>',tags+'</head>',1)
    nav='<p><small>← <a href="%s.html">نادي %s</a> · <a href="%s">%s</a> · <a href="%s">%s</a></small></p>'%(club_slug,'الزمالك',back_href,back_lbl,hub,regname)
    mm=re.search(r'<p><a href="[^"]*'+re.escape(back_href)+r'">← [^<]*</a></p>',h)
    assert mm, 'pilot back link not found'
    h=h[:mm.end()]+nav+h[mm.end():]
    open(path,'w',encoding='utf8').write(h)
made=skipped=0; alerts=[]
for tid,code,mx,an,team,tn,sq,cn in ents:
    if mx<=13 or (tid,team) not in slugs: continue
    fn=slugs[(tid,team)]+'.html'; path=OUT+'/'+fn
    if os.path.exists(path) and fn not in man and not DRY: alerts.append(fn); continue
    tp.tid=tid; tp.age=(mx,an); tp.TEAMID=team; tp.LINKMAP=byt[tid]; tp.BACK=[BACKF(code,mx),'مباريات منطقة %s %s'%(db.execute('select name_ar from regions where id=?',(REG,)).fetchone()[0],an)]
    tp.REGION='منطقة '+db.execute('select name_ar from regions where id=?',(REG,)).fetchone()[0]
    tp.SAMPLES=[]
    tp.PAGEFN=fn; tp.CLUBSLUG=base(cn); tp.CLUBNAME=cn
    tp.page(tn); made+=1; man[fn]=1
    if fn in PILOT and not DRY or fn in PILOT and DRY:
        rn=db.execute('select name_ar from regions where id=?',(REG,)).fetchone()[0]
        pilot_seo(path,tn,an,'منطقة '+rn,base(cn),tp.BACK[0],tp.BACK[1],'z-giza.html')
if not DRY: json.dump(man,open(MAN,'w'))
for a in alerts: print('ALERT team page exists outside manifest, not touched:',a)
print('SKIPPED clubs (no unique live club slug):',sorted(SKIPPED))
print('team pages generated:',made,'alerts:',len(alerts))
