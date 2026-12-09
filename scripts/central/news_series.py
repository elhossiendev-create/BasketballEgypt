# News series generator (permanent content pipeline):
#  A) "نتائج" items: group leaders per stage (age group) from DB standings, verified against matches.
#  B) "المباريات القادمة" items: upcoming fixtures per stage from DB matches.
#  Both: AR rows in the news table (rendered by news_pages.py with the auto-link rule), EN pages under en/p/,
#  SEO fields (meta keywords + JSON-LD), and the homepage news grid = latest 6 news + pinned murtabit card
#  (6 cards = 3 rows, the display rule). AR + EN homepages.
#  Rules: real DB data only; age groups with results_allowed=0 (U13 and younger) never appear in leaders items;
#  provisional 'مجموعة تقديرية' groups are excluded from leaders; walkover = winner 2 / loser 0.
#  Idempotent; wired into daily.sh before news_pages.py. Usage: news_series.py ROOT
import sqlite3,sys,html,re,datetime,json
import importlib.util
_spec=importlib.util.spec_from_file_location('news_links','/tmp/central/news_links.py'); nl=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(nl)
_spec2=importlib.util.spec_from_file_location('team_link','/tmp/central/team_link.py'); tl=importlib.util.module_from_spec(_spec2); _spec2.loader.exec_module(tl)
_spec3=importlib.util.spec_from_file_location('comp_link','/tmp/central/comp_link.py'); cl=importlib.util.module_from_spec(_spec3); _spec3.loader.exec_module(cl)
def tnlink(mtid,tn,pref=''):
    cf=cl.get(ROOT,mtid)
    return '<a href="%s%s" style="color:#1B2A41;text-decoration:underline">%s</a>'%(pref,cf,E(tn)) if cf else E(tn)
def snlink(mtid,sn,pref=''):
    cf=cl.get(ROOT,mtid)
    return '<a href="%s%s" style="color:#1B2A41;text-decoration:underline">%s</a>'%(pref,cf,E(sn)) if cf else E(sn)
def tlink(tid,teamid,name,pref=''):
    sl=tl.get(ROOT,tid,teamid)
    return '<a href="%s%s" style="color:#E8590C;font-weight:700;text-decoration:underline">%s</a>'%(pref,sl,E(name)) if sl else E(name)
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
con=sqlite3.connect('/tmp/central/multi_v3.db'); c=con.cursor()
for col in ('label','keywords','jsonld'):
    try: c.execute("alter table news add column %s text"%col)
    except Exception: pass
con.commit()
CAIRO=datetime.timezone(datetime.timedelta(hours=2))
TODAY=datetime.datetime.now(CAIRO).date()
ARD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
ENWD=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
EMO={1:'January',2:'February',3:'March',4:'April',5:'May',6:'June',7:'July',8:'August',9:'September',10:'October',11:'November',12:'December'}
def ard(d): return '%s %d %s %d'%(ARD[d.weekday()],d.day,MO[d.month],d.year)
def end(d): return '%s %d %s %d'%(ENWD[d.weekday()],d.day,EMO[d.month],d.year)
def tm_ar(t):
    if not t: return ''
    try: h,m=int(t[:2]),int(t[3:5])
    except Exception: return t
    return '%d:%02d %s'%((h%12) or 12,m,'ص' if h<12 else 'م')
def tm_en(t):
    if not t: return ''
    try: h,m=int(t[:2]),int(t[3:5])
    except Exception: return t
    return '%d:%02d %s'%((h%12) or 12,m,'AM' if h<12 else 'PM')
def en_age(code):
    if code=='men-senior': return 'Men'
    if code=='women-senior': return 'Women'
    a,g=code.split('-',1); return a.upper()+' '+('Boys' if g=='boys' else 'Girls')
notes=[]
ENT={}  # slug -> EN title
# English twins (data/en-twins/*.json, built by en_twin_news.py): the EN homepage grid shows the EN title and EN page when the twin page exists
import glob as _g,json as _j,os as _o
for _f in _g.glob(ROOT+'/data/en-twins/news-*.json'):
    try: _d=_j.load(open(_f,encoding='utf8'))
    except Exception: continue
    _sl=_d['slug'][5:]
    if _o.path.exists('%s/en/p/en-news-%s.html'%(ROOT,_sl)): ENT[_sl]=_d['en_title']

def leaders_for(agid):
    out=[]
    for tid,tname in c.execute("select id,name_ar from tournaments where age_group_id=? and status='active' order by id",(agid,)).fetchall():
        stgs=c.execute("select id,name_ar from stages where tournament_id=? and has_standings=1 and name_ar not like '%تحديد المراكز%' and name_ar not like '%كروس%' order by ordinal desc",(tid,)).fetchall()
        for sid,sname in stgs:
            rows=[]
            for gid,gname in c.execute("select id,name_ar from groups where stage_id=? order by ordinal",(sid,)).fetchall():
                if gname.strip().startswith('مجموعة تقديرية'):
                    notes.append('skip provisional group %d %s (%s)'%(gid,gname,tname)); continue
                top=c.execute("select st.team_id,st.pts,t.name_ar from standings st join teams t on t.id=st.team_id where st.group_id=? and st.rank=1 order by st.pts desc, st.diff desc",(gid,)).fetchall()
                if not top: continue
                pts={};pf={};fin=0
                for a,b,sa,sb,wo in c.execute("select team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id=? and status='finished' and score_a is not null and score_b is not null",(gid,)):
                    fin+=1
                    for t in (a,b): pts.setdefault(t,0); pf.setdefault(t,0)
                    pf[a]+=sa-sb; pf[b]+=sb-sa
                    if sa>sb: pts[a]+=2; pts[b]+=0 if wo else 1
                    else: pts[b]+=2; pts[a]+=0 if wo else 1
                if fin==0:
                    notes.append('skip group %d %s: no finished matches'%(gid,gname)); continue
                mx=max(pts.values())
                topids=set(t for t in pts if pts[t]==mx)
                if not topids & set(x[0] for x in top):
                    notes.append('MISMATCH group %d %s: DB rank1=%s recomputed top ids=%s'%(gid,gname,[x[2] for x in top],sorted(topids)))
                    continue
                rows.append((gname,top))
            if rows:
                out.append((tname,sname,rows,tid)); break
        else:
            continue
    return out

def upcoming_for(agid,lim=12):
    return c.execute("""select m.match_date,m.match_time,ta.name_ar,tb.name_ar,v.name_ar,t.name_ar,s.name_ar,m.tournament_id,m.team_a_id,m.team_b_id
      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
      join tournaments t on t.id=m.tournament_id join stages s on s.id=m.stage_id
      left join venues v on v.id=m.venue_id
      where m.status='scheduled' and m.match_date>=? and t.age_group_id=?
      order by m.match_date,m.match_time,m.id limit ?""",(str(TODAY),agid,lim)).fetchall()

def upsert(slug,title,summary,body,label,kw,jl):
    ex=c.execute("select published_on from news where slug=?",(slug,)).fetchone()
    pd=ex[0] if ex else str(TODAY)
    c.execute("""insert into news(slug,title_ar,summary_ar,body_html,image,published_on,source_note,status,label,keywords,jsonld)
      values(?,?,?,?,?,?,'','published',?,?,?)
      on conflict(slug) do update set title_ar=excluded.title_ar,summary_ar=excluded.summary_ar,
      body_html=excluded.body_html,label=excluded.label,keywords=excluded.keywords,jsonld=excluded.jsonld""",
      (slug,title,summary,body,None,pd,label,kw,jl))

# ---------- EN page rendering (shell from the EN coach-month page) ----------
try:
    eshell=open(ROOT+'/en/p/en-coach-month-mohamed-ragab.html',encoding='utf8').read()
    EI=eshell.find("<div class='post-body"); EJ=eshell.find("<div class='post-bottom'")
    assert EI>0 and EJ>EI
except Exception as e:
    eshell=None; print('EN shell unavailable:',e)
def mk_en(fn,title,desc,body,kw,jl):
    h=eshell[:EI]
    h=re.sub(r'<title>.*?</title>','<title>%s | Egy Basketball</title>'%E(title),h,flags=re.S)
    for pat,txt in ((r'(name="description" content=")[^"]*',desc),(r'(property="og:description" content=")[^"]*',desc),
                    (r'(name="twitter:description" content=")[^"]*',desc),(r'(property="og:title" content=")[^"]*',title),
                    (r'(name="twitter:title" content=")[^"]*',title)):
        h=re.sub(pat,lambda m:m.group(1)+E(txt),h)
    h=re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">','',h)
    h=re.sub(r'<script type="application/ld\+json">.*?</script>','',h,flags=re.S)
    h=h.replace('en-coach-month-mohamed-ragab.html',fn)
    if kw: h=h.replace('</head>','<meta name="keywords" content="%s"></head>'%E(kw),1)
    if jl: h=h.replace('</head>','<script type="application/ld+json">%s</script></head>'%jl,1)
    if '.nsh{' not in h: h=h.replace('</head>','<style>%s</style></head>'%nl.SHARE_CSS,1)
    return h+"<div class='post-body entry-content float-container'>"+body+nl.SHARE_JS+"</div>"+eshell[EJ:]

made=0
# ---------- A) leaders items ----------
for agid,code,agname in c.execute("select id,code,name_ar from age_groups where results_allowed=1 order by id").fetchall():
    out=leaders_for(agid)
    if not out: continue
    eage=en_age(code)
    title='أوائل المجموعات في بطولات %s'%agname
    slug='nataej-'+code
    parts=['<p>في ختام الجولات الأخيرة، هذه هي الفرق المتصدرة لمجموعاتها في بطولات %s. مبروك 👏</p>'%E(agname)]
    eparts=['<p>At the end of the latest rounds, these teams lead their groups in the %s competitions. Congratulations!</p>'%E(eage)]
    names=[]
    for tname,sname,rows,tid0 in out:
        parts.append('<div class="tn"><b>%s، %s</b><br>'%(tnlink(tid0,tname),snlink(tid0,sname)))
        eparts.append('<div class="tn"><b>%s، %s</b><br>'%(tnlink(tid0,tname,'../p/'),snlink(tid0,sname,'../p/')))
        for gname,top in rows:
            tt=' و '.join('<b>%s</b> (%d نقطة)'%(tlink(tid0,ti,nm),p) for ti,p,nm in top)
            parts.append('%s: %s<br>'%(E(gname),tt))
            te=' &amp; '.join('<b>%s</b> (%d pts)'%(tlink(tid0,ti,nm,'../p/'),p) for ti,p,nm in top)
            eparts.append('%s: %s<br>'%(E(gname),te))
            names+= [nm for _,_,nm in top]
        parts.append('</div>'); eparts.append('</div>')
    parts.append('<p>بالتوفيق لكل الفرق في الجولات القادمة 🏀</p>')
    eparts.append('<p>Good luck to all teams in the coming rounds.</p>')
    summary='الفرق المتصدرة لمجموعاتها في بطولات %s حسب آخر ترتيب مسجل.'%agname
    kw='كرة السلة المصرية, نتائج كرة السلة, %s, أوائل المجموعات, ترتيب المجموعات, Egy Basketball'%agname
    jl=json.dumps({"@context":"https://schema.org","@type":"ItemList","name":title,
        "itemListElement":[{"@type":"ListItem","position":i+1,"name":n} for i,n in enumerate(names[:20])]},ensure_ascii=False)
    upsert(slug,title,summary,''.join(parts),'نتائج',kw,jl)
    ENT[slug]='Group leaders: %s'%eage
    if eshell:
        url='https://egybasketball.com/en/p/en-news-%s.html'%slug
        ebody='<div class="nw">%s%s</div>'%(''.join(eparts),nl.share_row(url,ENT[slug],'en'))
        open(ROOT+'/en/p/en-news-%s.html'%slug,'w',encoding='utf8').write(mk_en('en-news-%s.html'%slug,ENT[slug],'Group leaders in the %s competitions.'%eage,ebody,kw,jl))
    made+=1

# ---------- B) upcoming fixtures items ----------
for agid,code,agname in c.execute("select id,code,name_ar from age_groups order by id").fetchall():
    rows=upcoming_for(agid)
    if not rows: continue
    eage=en_age(code)
    title='المباريات القادمة في بطولات %s'%agname
    slug='qadema-'+code
    parts=['<p>جدول المباريات القادمة في بطولات %s. كل المواعيد بتوقيت القاهرة.</p>'%E(agname)]
    eparts=['<p>Upcoming fixtures in the %s competitions. All times Cairo time.</p>'%E(eage)]
    evs=[];cur=None
    for d,t_,ta,tb,v,tn,sn,mtid,ia,ib in rows:
        dd=datetime.date.fromisoformat(d)
        if d!=cur:
            if cur is not None: parts.append('</div>'); eparts.append('</div>')
            parts.append('<div class="tn"><b>%s</b><br>'%E(ard(dd)))
            eparts.append('<div class="tn"><b>%s</b><br>'%E(end(dd)))
            cur=d
        line='%s %s × %s – %s، %s'%(tm_ar(t_),tlink(mtid,ia,ta),tlink(mtid,ib,tb),tnlink(mtid,tn),snlink(mtid,sn))
        eline='%s %s vs %s – %s، %s'%(tm_en(t_),tlink(mtid,ia,ta,'../p/'),tlink(mtid,ib,tb,'../p/'),tnlink(mtid,tn,'../p/'),snlink(mtid,sn,'../p/'))
        if v: line+=' – %s'%E(v); eline+=' – %s'%E(v)
        parts.append(line+'<br>'); eparts.append(eline+'<br>')
        evs.append({"@type":"SportsEvent","name":"%s vs %s"%(ta,tb),"sport":"Basketball",
                    "startDate":"%sT%s:00+02:00"%(d,(t_ or '00:00')[:5]),
                    "location":{"@type":"Place","name":v or tn}})
    parts.append('</div>'); eparts.append('</div>')
    summary='مواعيد وملاعب المباريات القادمة في بطولات %s.'%agname
    kw='كرة السلة المصرية, مباريات كرة السلة, %s, جدول المباريات, مواعيد المباريات, Egy Basketball'%agname
    jl=json.dumps({"@context":"https://schema.org","@type":"ItemList","name":title,
        "itemListElement":[{"@type":"ListItem","position":i+1,"item":e} for i,e in enumerate(evs[:20])]},ensure_ascii=False)
    upsert(slug,title,summary,''.join(parts),'المباريات القادمة',kw,jl)
    ENT[slug]='Upcoming matches: %s'%eage
    if eshell:
        url='https://egybasketball.com/en/p/en-news-%s.html'%slug
        ebody='<div class="nw">%s%s</div>'%(''.join(eparts),nl.share_row(url,ENT[slug],'en'))
        open(ROOT+'/en/p/en-news-%s.html'%slug,'w',encoding='utf8').write(mk_en('en-news-%s.html'%slug,ENT[slug],'Upcoming fixtures in the %s competitions.'%eage,ebody,kw,jl))
    made+=1

# keep the Sekka photo headline as the newest item so it leads the homepage grid
r=c.execute("select slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,status,label,keywords,jsonld from news where slug='sekka-u16-super'").fetchone()
if r:
    c.execute("delete from news where slug='sekka-u16-super'")
    c.execute("insert into news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,status,label,keywords,jsonld) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",r)
con.commit()

# ---------- homepage grids: latest 5 news + pinned murtabit card ----------
ENLAB={'نتائج':'Results','المباريات القادمة':'Upcoming matches'}
def bal(s,i):
    d=0;k=i
    while True:
        a=s.find('<div',k); b=s.find('</div>',k)
        if a>=0 and a<b: d+=1;k=a+4
        else: d-=1;k=b+6
        if d==0 or k>=len(s): return k
def card(slug,title,sm,img,alt,pd,label,src,lang):
    d=datetime.date.fromisoformat(pd)
    lab=label or src or ('خبر' if lang=='ar' else 'News')
    dts=('%s | %s'%(lab,ard(d))) if lang=='ar' else ('%s | %d %s %d'%(ENLAB.get(lab,lab),d.day,EMO[d.month],d.year))
    if lang=='ar':
        href='p/news-%s.html'%slug; url='https://egybasketball.com/'+href; tt=title; ip=''
    elif slug in ENT:
        href='p/en-news-%s.html'%slug; url='https://egybasketball.com/en/'+href; tt=ENT[slug]; ip='../'
    else:
        href='../p/news-%s.html'%slug; url='https://egybasketball.com/p/news-%s.html'%slug; tt=title; ip='../'
    imh=''
    if img: imh='<div class="ni" style="padding:0"><img src="%simg/%s" alt="%s" style="width:100%%;height:100%%;object-fit:cover;display:block"></div>'%(ip,img,E(alt or tt))
    smx=sm if len(sm or '')<=110 else (sm or '')[:107]+'...'
    return '<div class="nw">%s<small>%s</small><h3><a href="%s">%s</a></h3><p>%s</p>%s</div>'%(imh,E(dts),href,E(tt),E(smx),nl.share_row(url,tt,lang))
rows=c.execute("select slug,title_ar,summary_ar,image,image_alt,published_on,label,source_note from news where status='published' and slug not like 'preview-%' and slug not like 'leader-%' and slug not like 'match-%' order by published_on desc,rowid desc limit 6").fetchall()
# AR homepage: home_latest_news.py (<!--NWL-->, newest 6) runs after this and already shows the newest 6, so this grid starts after them (no duplicate cards)
rows_ar=c.execute("select slug,title_ar,summary_ar,image,image_alt,published_on,label,source_note from news where status='published' and slug not like 'preview-%' and slug not like 'leader-%' and slug not like 'match-%' order by published_on desc,rowid desc limit 5 offset 6").fetchall()
for f,lang in (('index.html','ar'),('en/index.html','en')):
    p=ROOT+'/'+f
    try: s=open(p,encoding='utf8').read()
    except Exception as e: print('skip',f,e); continue
    gi=s.find('<div class="news">')
    if gi<0: print('no grid in',f); continue
    mcard=''
    mk_=s.find('id="murtabit-final"')
    if mk_>=0:
        st=s.rfind('<div',0,mk_); mcard=s[st:bal(s,st)]
        if 'class="nsh"' not in mcard:
            m=re.search(r'<h3><a href="([^"]+)"[^>]*>(.*?)</a></h3>',mcard,re.S)
            if m:
                u=m.group(1)
                if not u.startswith('http'): u='https://egybasketball.com/'+('' if lang=='ar' else 'en/')+u
                tx=re.sub(r'<[^>]+>','',m.group(2)).strip()
                mcard=mcard[:-len('</div>')]+nl.share_row(u,tx,lang)+'</div>'
    cards=''.join(card(*r,lang) for r in (rows if lang=='en' else rows_ar))
    ge=bal(s,gi)
    s=s[:gi]+'<div class="news"><!--NH6-->'+cards+mcard+'<!--/NH6--></div>'+s[ge:]
    if 'window.__nsh' not in s: s=s.replace('</body>',nl.SHARE_JS+'</body>',1)
    if '.nsh{' not in s: s=s.replace('</head>','<style>%s</style></head>'%nl.SHARE_CSS,1)
    open(p,'w',encoding='utf8').write(s)
    print(f,'grid rebuilt: 5 latest + murtabit')
print('news series items',made)
for n in notes: print('NOTE',n)
