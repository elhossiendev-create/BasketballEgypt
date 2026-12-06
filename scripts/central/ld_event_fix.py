#!/usr/bin/env python3
# Normalise Event JSON-LD on every page so Search Console shows no Events errors. Idempotent. Usage: ld_event_fix.py /tmp/gm
import re,json,sys,glob,os
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SITE='https://egybasketball.com/'
BAD={'يُعلن لاحقاً','يعلن لاحقا','To be announced','TBA',''}
PAT=re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)',re.S)

# ---- address enrichment from the DB (venue gov/area, else single-region tournament); never invents a street
import sqlite3
_DB='/tmp/central/multi_v3.db'
_VEN={}; _REG=[]; _EN={}
SINGLE={'القاهرة','الإسكندرية','الجيزة','البحيرة','الشرقية','بورسعيد','الغربية','كفرالشيخ','أسيوط'}
MULTI={'السويس والإسماعيلية','قنا والأقصر والبحر الأحمر','الدقهلية ودمياط'}
NOTPLACE={'الدوريات الوطنية (كبار)','أولمبياد الجامعات المصرية'}
try:
    _c=sqlite3.connect(_DB)
    for n,g,a in _c.execute("select name_ar,gov,area from venue_places"): _VEN[n.strip()]=(g,a)
    for al,pid in _c.execute("select alias,place_id from venue_alias where place_id is not null"):
        r=_c.execute("select gov,area from venue_places where id=?",(pid,)).fetchone()
        if r and al: _VEN.setdefault(al.strip(),r)
    for ar,en in _c.execute("select name_ar,name_en from regions"):
        _EN[ar]=en
        if ar in SINGLE: _REG.append(ar)
except Exception as ex: print('db enrich off',ex)

def _by_match(e):
    """gov/area from the actual DB match (same date, same two teams): venue first, else the tournament region."""
    try:
        import re as _r
        parts=_r.split(r'\s+(?:vs|×|-)\s+',str(e.get('name','')))
        if len(parts)!=2 or not e.get('startDate'): return None
        d=str(e['startDate'])[:10]
        rows=_c.execute("""select v.name_ar, rg.name_ar from matches m join teams a on a.id=m.team_a_id join teams b on b.id=m.team_b_id
          join tournaments t on t.id=m.tournament_id join regions rg on rg.id=t.region_id left join venues v on v.id=m.venue_id
          where m.match_date=? and ((a.name_ar=? and b.name_ar=?) or (a.name_ar=? and b.name_ar=?))""",(d,parts[0].strip(),parts[1].strip(),parts[1].strip(),parts[0].strip())).fetchall()
        if len(rows)==0: return None
        out=set()
        for vn,rn in rows:
            v=_VEN.get((vn or '').strip())
            out.add((v[0],v[1]) if v else ((rn,None) if rn in SINGLE else (None,None)))
        if len(out)==1:
            g=list(out)[0]
            return g if g[0] else None
    except Exception: return None
def enrich(e,loc,en=False):
    ad=loc.get('address')
    if not isinstance(ad,dict): return
    if ad.get('addressRegion') in NOTPLACE: ad.pop('addressRegion',None)
    if ad.get('addressLocality') in NOTPLACE: ad.pop('addressLocality',None)
    if ad.get('addressLocality'): return
    gov=area=None
    v=_VEN.get(str(loc.get('name','')).strip())
    if v: gov,area=v
    if not gov:
        txt=' '.join(str(x) for x in ((e.get('superEvent') or {}).get('name','') if isinstance(e.get('superEvent'),dict) else '',loc.get('name','')))
        hit=[r for r in _REG if r in txt]
        if len(hit)==1: gov=hit[0]
    if not gov:
        r=_by_match(e)
        if r: gov,area=r
    if not gov or gov not in _EN or gov in NOTPLACE: return
    if en:
        ad['addressRegion']=_EN[gov]
        if not (gov in MULTI and not area): ad['addressLocality']=_EN[gov]
        return
    ad['addressRegion']=gov
    if area: ad['addressLocality']=area
    elif gov not in MULTI: ad['addressLocality']=gov
def isev(n): return isinstance(n,dict) and 'Event' in str(n.get('@type'))
def fix_ev(e,url,en=False):
    """return fixed event or None to drop"""
    if not e.get('startDate'): return None
    loc=e.get('location')
    if not isinstance(loc,dict) or str(loc.get('name','')).strip() in BAD: return None
    if not loc.get('address'): loc['address']={"@type":"PostalAddress","addressCountry":"EG"}
    enrich(e,loc,en)
    se=e.get('superEvent')
    if isinstance(se,dict) and not (se.get('startDate') and se.get('location')): del e['superEvent']
    e.setdefault('eventStatus',"https://schema.org/EventScheduled")
    e.setdefault('url',url)
    og=e.get('organizer')
    if isinstance(og,dict) and not og.get('url'): og['url']=SITE
    if 'organizer' not in e: e['organizer']={"@type":"Organization","name":"Egy Basketball","url":SITE}
    if not e.get('image'): e['image']=SITE+'img/og-cover.webp'
    if not e.get('performer'):
        t=[x for x in (e.get('homeTeam'),e.get('awayTeam')) if isinstance(x,dict) and x.get('name')]
        if not t:
            import re as _r
            parts=_r.split(r'\s+(?:vs|×|-)\s+',str(e.get('name','')))
            if len(parts)==2 and all(parts): t=[{"@type":"SportsTeam","name":x.strip()} for x in parts]
        if t: e['performer']=t
    if not e.get('description'):
        d=e['startDate'][:10]
        e['description']=('Basketball match %s on %s. Details on Egy Basketball.'%(e.get('name',''),d)) if en else ('مباراة كرة السلة %s بتاريخ %s. التفاصيل على موقع Egy Basketball.'%(e.get('name',''),d))
    return e
def walk(n,url):
    global EN
    if isinstance(n,list):
        out=[]
        for x in n:
            r=walk(x,url)
            if r is not None: out.append(r)
        return out or None
    if isev(n): return fix_ev(n,url,EN)
    if isinstance(n,dict):
        if n.get('@type')=='ItemList' and isinstance(n.get('itemListElement'),list):
            items=[]
            for it in n['itemListElement']:
                x=it.get('item') if isinstance(it,dict) else None
                if isev(x):
                    x=fix_ev(x,url,EN)
                    if x is None: continue
                    it['item']=x
                items.append(it)
            if not any(isev(i.get('item')) for i in items): return None if any(isev((i.get('item') if isinstance(i,dict) else None)) for i in n['itemListElement']) else n
            for k,i in enumerate(items): i['position']=k+1
            n['itemListElement']=items; return n
        if '@graph' in n:
            g=walk(n['@graph'],url)
            if g is None: return None
            n['@graph']=g
        return n
    return n
ch=0
EN=False
for f in glob.glob(ROOT+'/**/*.html',recursive=True):
    s=open(f,encoding='utf8').read()
    if 'Event"' not in s: continue
    rel=os.path.relpath(f,ROOT); url=SITE+('' if rel=='index.html' else rel); EN=rel.startswith('en/')
    def sub(m):
        t=m.group(2)
        if 'Event"' not in t: return m.group(0)
        try: j=json.loads(t)
        except Exception: return m.group(0)
        r=walk(j,url)
        if r is None: return ''
        return m.group(1)+json.dumps(r,ensure_ascii=False)+m.group(3)
    s2=PAT.sub(sub,s)
    if s2!=s: open(f,'w',encoding='utf8').write(s2); ch+=1
print('ld_event_fix pages changed',ch)
