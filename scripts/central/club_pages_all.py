# -*- coding: utf-8 -*-
"""Generate club record pages (p/club-cN.html) from the central DB, in the live page template.
Shell: an existing live club page (head/nav/footer untouched); only body + head fields are replaced.
Usage: club_pages_all.py ROOT [--ids 2,4,5] [--limit N] [--out DIR]
Rules: never invent a link (competition/venue/region links only when the target page exists),
only stored scores (no 0-0, no guessed results), no player names.
"""
import os,re,sys,html,sqlite3,json,datetime
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld

E=html.escape
args=sys.argv[1:]; ROOT=args[0] if args and not args[0].startswith('--') else '/tmp/gm'
def opt(n,d=None):
    return args[args.index(n)+1] if n in args else d
OUT=opt('--out',ROOT+'/p'); LIMIT=opt('--limit'); IDS=opt('--ids')
DB=os.environ.get('CENTRAL_DB','/tmp/central/multi_v3.db')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import comp_link
db=sqlite3.connect(DB); db.row_factory=sqlite3.Row
TODAY=datetime.date.today().isoformat()
SHELL=clean_shell(open(ROOT+'/p/club-c1.html',encoding='utf8').read())
B0=SHELL.index("<div class='post-body entry-content float-container'>")
B1=SHELL.index('<div class="nsh">')
HEAD=SHELL[:B0]; TAIL=SHELL[B1:]
SHARE=SHELL[B1:B1+4000]

def _norm(x):
    x=re.sub(r'[\u0623\u0625\u0622]','\u0627',x or '')
    return re.sub(r'\s+','',x).replace('\u0649','\u064a').replace('\u0629','\u0647')

CLUBNAME={}   # normalized variant -> official display name
def build_name_map():
    from collections import Counter,defaultdict
    per=defaultdict(Counter); off={}
    for cid_,nm in db.execute("select id,name_ar from clubs"):
        off[cid_]=nm; CLUBNAME.setdefault(_norm(nm),nm)
    for cid_,tn in db.execute("select club_id,name_ar from teams where club_id is not null"):
        b=re.sub(r'\s*\((?:أ|ب|ج)\)\s*$','',tn or '')
        if b: per[cid_][b]+=1
    for cid_,cnt in per.items():
        best=cnt.most_common(1)[0][0]; o=off.get(cid_) or best
        # keep the clubs-table spelling unless the teams differ only by hamza/alef forms
        canon = best if _norm(best)==_norm(o) else o
        CLUBNAME[_norm(o)]=canon
        for v in cnt: CLUBNAME[_norm(v)]=canon
    global DIFF
    DIFF={cid_:c for cid_,c in off.items() if CLUBNAME.get(_norm(c)) and CLUBNAME[_norm(c)]!=c}
    return per
TEAMPER=build_name_map()
def official(nm):
    return CLUBNAME.get(_norm(nm),nm)

def region_link(rid, fallback_name):
    """region page href taken from an existing live club page of the same region (never guessed)"""
    row=db.execute("""select c.id from clubs c join teams t on t.club_id=c.id join tournament_teams tt on tt.team_id=t.id
                      join tournaments tr on tr.id=tt.tournament_id where tr.region_id=? limit 1""",(rid,)).fetchone()
    if row:
        p=ROOT+'/p/club-c%d.html'%row[0]
        if os.path.exists(p):
            s=open(p,encoding='utf8').read()
            m=re.search(r'نادٍ ضمن <a href="([^"]+)"',s) or re.search(r'href="(z-[a-z0-9\-]+\.html)"',s)
            if m: return m.group(1)
    return None

def vlink(vid,vname):
    vname=official(vname) if vname else vname
    if vid and os.path.exists(ROOT+'/p/v-%d.html'%vid):
        return '<a class="vl" href="v-%d.html" style="color:#E8590C!important;text-decoration:underline dotted">%s</a>'%(vid,E(vname or ''))
    return E(vname or '')

def build(cid):
    c=db.execute("select id,name_ar,name_en,region_id,lat,lon from clubs where id=?",(cid,)).fetchone()
    if not c: return None
    name=c['name_ar']; rid=c['region_id']
    # display name: the spelling the club's own teams use most often (e.g. مصر للتأمين vs مصر للتامين)
    name=official(c['name_ar'])
    reg=db.execute("select name_ar from regions where id=?",(rid,)).fetchone()
    rname=reg[0] if reg else ''
    rl=region_link(rid,rname)
    intro='<p>%s نادٍ ضمن %s.</p>'%(E(name),('<a href="%s">منطقة %s</a>'%(rl,E(rname)) if rl else 'منطقة '+E(rname)))
    # teams x tournaments
    rows=db.execute("""select tr.id tid,tr.name_ar tname,ag.code,ag.max_age,t.squad_label,t.name_ar team
                       from teams t join tournament_teams tt on tt.team_id=t.id join tournaments tr on tr.id=tt.tournament_id
                       join age_groups ag on ag.id=tr.age_group_id where t.club_id=? order by ag.max_age,ag.code,tr.name_ar""",(cid,)).fetchall()
    seen=set(); li=''
    for r in rows:
        f=comp_link.get(ROOT,r['tid'])
        lab=E(r['team'])
        if f:
            href=f.split('#')[0]+(('#'+f.split('#')[1]) if '#' in f else '')
            item='%s في <a href="%s">%s</a>'%(lab,E(href),E(r['tname']))
        else:
            item='%s في %s'%(lab,E(r['tname']))
        if item in seen: continue
        seen.add(item); li+='<li>%s</li>'%item
    teams='<h2>الفرق والبطولات</h2><ul>'+li+'</ul>' if li else ''
    # matches: finished results + upcoming
    ms=db.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,m.team_a_id,m.team_b_id,
                            m.slot_a,m.slot_b,m.is_walkover,m.venue_id,v.name_ar vn,ta.name_ar na,tb.name_ar nb
                     from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                     left join venues v on v.id=m.venue_id
                     where (ta.club_id=? or tb.club_id=?) and m.match_date is not null
                     order by m.match_date desc, m.id desc""",(cid,cid)).fetchall()
    res=[];upc=[]
    for m in ms:
        d=m['match_date']
        def own(tn,raw):
            if not raw: return tn
            b=re.sub(r'\s*\((أ|ب|ج)\)\s*$','',raw); suf=raw[len(b):]
            return official(b)+suf
        na=own(m['na'] or 'غير متاح',m['na']); nb=own(m['nb'] or 'غير متاح',m['nb'])
        wo=' <small>(انسحاب)</small>' if m['is_walkover'] else ''
        if m['status']=='finished' and m['score_a'] is not None and m['score_b'] is not None and not (m['score_a']==0 and m['score_b']==0):
            res.append('<li>%s: %s <b>\u200e%d-%d\u200e</b> %s%s%s</li>'%(E(d),E(na),m['score_a'],m['score_b'],E(nb),wo,(' · الملعب: '+vlink(m['venue_id'],m['vn'])) if m['venue_id'] else ''))
        elif m['status']=='scheduled' and d>=TODAY:
            t=(' '+m['match_time']) if m['match_time'] else ''
            upc.append('<li>%s%s: %s أمام %s%s</li>'%(E(d),E(t),E(na),E(nb),(' · الملعب: '+vlink(m['venue_id'],m['vn'])) if m['venue_id'] else ''))
    resb=('<h2>آخر النتائج</h2><ul>'+''.join(res[:12])+'</ul>') if res else ''
    upb=('<h2>المباريات القادمة</h2><ul>'+''.join(upc[:12])+'</ul>') if upc else ''
    geo=''
    if c['lat'] and c['lon']:
        geo=('<h2>الموقع</h2><div style="margin:10px 0"><iframe title="خريطة %s" loading="lazy" src="https://maps.google.com/maps?q=%s,%s&z=16&output=embed" style="border:0;width:100%%;height:240px;border-radius:10px"></iframe></div>'%(E(name),c['lat'],c['lon']))
    safety='<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">سياسات حماية الناشئين واللاعبات: <a href="safety-girls-code.html">مدونة السلوك 2025 لحماية اللاعبات والفتيات</a> — قواعد ملزمة للأندية والمنشآت الرياضية وقنوات الشكوى الرسمية.</p>'
    foot=('<p><a href="%s">تابع النتائج والترتيب في منطقة %s</a></p>'%(rl,E(rname))) if rl else ''
    body='<div class="nw">'+intro+teams+resb+upb+geo+foot+safety+'</div>'
    h=HEAD+body+TAIL
    title='%s: النتائج والفرق والبطولات | Egy Basketball'%name
    desc='%s: نتائج وفرق وبطولات نادي %s في كرة السلة المصرية موسم 2026/2027 على Egy Basketball.'%(name,name)
    h=re.sub(r'<title>.*?</title>','<title>%s</title>'%E(title),h,count=1,flags=re.S)
    h=re.sub(r"<h1 class='post-title entry-title'>[^<]*",'<h1 class=\'post-title entry-title\'>%s'%E(name),h,count=1)
    slug='club-c%d.html'%cid; url='https://egybasketball.com/p/'+slug
    h=re.sub(r'<link data-seo="1" rel="canonical" href="[^"]*"','<link data-seo="1" rel="canonical" href="%s"'%url,h,count=1)
    h=re.sub(r'<meta data-seo="1" name="description" content="[^"]*"','<meta data-seo="1" name="description" content="%s"'%E(desc),h,count=1)
    h=re.sub(r'<meta data-seo="1" property="og:title" content="[^"]*"','<meta data-seo="1" property="og:title" content="%s"'%E(title),h,count=1)
    h=re.sub(r'<meta data-seo="1" property="og:url" content="[^"]*"','<meta data-seo="1" property="og:url" content="%s"'%url,h,count=1)
    h=re.sub(r'<meta name="twitter:title" content="[^"]*"','<meta name="twitter:title" content="%s"'%E(title),h,count=1)
    h=re.sub(r'<meta name="twitter:description" content="[^"]*"','<meta name="twitter:description" content="%s"'%E(desc),h,count=1)
    h=re.sub(r'data-u="[^"]*"','data-u="%s"'%url,h)
    h=re.sub(r'data-t="[^"]*"','data-t="%s"'%E(title),h)
    h=re.sub(r'(https%3A//egybasketball\.com/p/)club-c1\.html',r'\g<1>'+slug,h)
    h=h.replace('egybasketball.com/p/club-c1.html',url)
    return slug,h,len(rows),len(res),len(upc)

q="select id from clubs where coalesce(verification_status,'')!='merged' order by id"
if IDS: q="select id from clubs where id in (%s) order by id"%IDS
else:
    have={int(m.group(1)) for m in (re.search(r'club-c(\d+)\.html$',p) for p in __import__('glob').glob(ROOT+'/p/club-c*.html')) if m}
    q="select id from clubs where coalesce(verification_status,'')!='merged' and id not in (%s) order by id"%(','.join(map(str,have)) or '0')
ids=[r[0] for r in db.execute(q)]
if LIMIT: ids=ids[:int(LIMIT)]
os.makedirs(OUT,exist_ok=True); ok=0
for cid in ids:
    r=build(cid)
    if not r: continue
    slug,h,nt,nr,nu=r
    open(os.path.join(OUT,slug),'w',encoding='utf8').write(h); ok+=1
    print('%s teams=%d results=%d upcoming=%d'%(slug,nt,nr,nu))
print('generated',ok,'of',len(ids),'->',OUT)
print('display names differing from clubs.name_ar:',len(DIFF))
for k,v in list(DIFF.items())[:10]: print('  c%d: %s -> %s'%(k,db.execute('select name_ar from clubs where id=?',(k,)).fetchone()[0],v))
