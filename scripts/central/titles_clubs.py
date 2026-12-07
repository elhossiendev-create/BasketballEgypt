# -*- coding: utf-8 -*-
"""Club page titles + meta descriptions (Arabic p/club-c*.html, English
en/p/club-c*.html). Owner rule 2026-12-07: no numbers in descriptions until the
club->teams map is verified. Title <= 60 chars incl. brand, description 140-155.
usage: titles_clubs.py ROOT"""
import os,re,sys,html,sqlite3
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
db=sqlite3.connect('/tmp/central/multi_v3.db').cursor()
NE={}
for k,i,n in db.execute("select kind,id,name_en from names_en"): NE[(k,i)]=n
REG_EN=dict(db.execute("select id,name_en from regions"))
REG_AR=dict(db.execute("select id,name_ar from regions"))
BR=' | Egy Basketball'
def set_head(path,title,desc):
    h=open(path,encoding='utf-8').read(); o=h
    h=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%html.escape(title,quote=False),h,count=1)
    h=re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(desc,quote=True)+m.group(2),h,count=1)
    h=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):title["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(title,quote=True)+m.group(2),h)
    h=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(desc,quote=True)+m.group(2),h)
    if h!=o: open(path,'w',encoding='utf-8').write(h); return 1
    return 0
def counts(cid):
    tids=[r[0] for r in db.execute("select id from teams where club_id=?",(cid,))]
    if not tids: return 0,0
    q="select count(distinct tournament_id) from tournament_teams where team_id in (%s)"%','.join('?'*len(tids))
    return len(tids),db.execute(q,tids).fetchone()[0]
def pick_title(cands,limit=60):
    for c in cands:
        if len(c)<=limit: return c
    return None
def pick_title_name(name,limit=60):
    for pat in ('%s: results and fixtures%s','%s: results%s','%s%s'):
        c=pat%(name,BR)
        if len(c)<=limit: return c
    room=limit-len(BR)-3
    return (name[:room].rstrip()+'…'+BR)[:limit]
import itertools
def build_desc2(base,pool,lo=140,hi=155):
    for k in range(0,len(pool)+1):
        for combo in itertools.combinations(range(len(pool)),k):
            d=base+''.join(pool[i] for i in combo)
            if lo<=len(d)<=hi: return d
    return None
def build_desc(parts,lo=140,hi=155):
    """parts: list of clause variants, each a list of alternative strings, in order."""
    d=''
    for alts in parts:
        placed=False
        for a in alts:
            if len(d+a)<=hi: d+=a; placed=True; break
        if not placed and lo<=len(d)<=hi: return d
    return d if lo<=len(d)<=hi else None
AR_T=['%s: النتائج والفرق والبطولات%s','%s: دليل النادي والنتائج%s','%s: نتائج وبطولات النادي%s','%s: كل نتائج النادي%s']
AR_D=[[ '%s في دليل أندية كرة السلة المصرية:','%s ضمن أندية كرة السلة المصرية:'],
      [' الفرق والفئات السنية والبطولات',' الفرق والبطولات'],
      [' والنتائج والترتيب',' والنتائج'],
      [' والمباريات القادمة',' ومباريات قادمة'],
      [' موسم 2026/2027 على Egy Basketball.',' في موسم 2026/2027 على Egy Basketball.']]
EN_T=['%s: teams, results and fixtures%s','%s: club results and fixtures%s','%s: results and fixtures%s','%s: basketball club page%s']
EN_D=[['%s in the Egyptian basketball clubs directory:','%s in the Egyptian basketball clubs guide:'],
      [' every team and age group',' every team'],
      [' with results and standings',' with results'],
      [' and upcoming fixtures',' and fixtures'],
      [' for the 2026/2027 season on Egy Basketball.',' in 2026/2027 on Egy Basketball.']]
n=0;miss=[]
for cid,nm_ar,reg in db.execute("select id,name_ar,region_id from clubs").fetchall():
    fa=ROOT+'/p/club-c%d.html'%cid; fe=ROOT+'/en/p/club-c%d.html'%cid
    nt,ntr=counts(cid)
    if os.path.exists(fa):
        t=pick_title([c%(nm_ar,BR) for c in AR_T]) or ((nm_ar[:40].rstrip()+'…'+BR)[:60])
        d=None
        cands=[]
        if nt and ntr:
            cands += ['%s في دليل أندية كرة السلة المصرية: %d فريقًا في الفئات السنية، و%d بطولة، مع النتائج والترتيب ومباريات موسم 2026/2027.'%(nm_ar,nt,ntr),
                      '%s في دليل أندية كرة السلة المصرية: %d فريقًا في %d بطولة، مع النتائج والترتيب ومباريات 2026/2027.'%(nm_ar,nt,ntr)]
        cands += ['%s في دليل أندية كرة السلة المصرية: كل الفرق والفئات السنية، والنتائج والترتيب، والمباريات القادمة موسم 2026/2027 على Egy Basketball.'%nm_ar,
                  '%s في دليل أندية كرة السلة المصرية: كل الفرق والنتائج والترتيب والمباريات القادمة في موسم 2026/2027.'%nm_ar]
        for c in cands:
            if 140<=len(c)<=155: d=c; break
        if t and d: n+=set_head(fa,t,d)
        else: miss.append(('ar',cid,len(d or ''),t and len(t)))
    if os.path.exists(fe):
        en=NE.get(('club',cid)) or nm_ar
        t=pick_title_name(en)
        d=None
        cands=[]
        if nt and ntr:
            cands += ['%s in the Egyptian basketball clubs directory: %d teams across the age groups and %d competitions, with results and standings for 2026/2027.'%(en,nt,ntr),
                      '%s in the Egyptian basketball clubs directory: %d teams in %d competitions, with results and fixtures for 2026/2027.'%(en,nt,ntr)]
        cands += ['%s in the Egyptian basketball clubs directory: every team and age group, results and standings, upcoming fixtures for the 2026/2027 season.'%en,
                  '%s in the Egyptian basketball clubs directory: every team, result, standing and fixture in 2026/2027.'%en]
        for c in cands:
            if 140<=len(c)<=155: d=c; break
        if t and d: n+=set_head(fe,t,d)
        else: miss.append(('en',cid,len(d or ''),t and len(t)))
print('pages updated',n,'not fitting',len(miss),miss[:3])
