# -*- coding: utf-8 -*-
"""English twins of the auto result articles (per match, stage/group round-ups, U20 women day one), from DB facts only, built on the EN news shell.
Teams/tournaments/stages are translated through en_names; anything without a known English name is SKIPPED (no guessing). Links AR<->EN via the language switch + hreflang. Usage: news_en_auto.py ROOT [days]"""
import sqlite3,sys,re,json,datetime,urllib.parse as U,html
sys.path.insert(0,'/tmp/central')
import en_names as EN
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
DAYS=int(sys.argv[2]) if len(sys.argv)>2 else 8
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
E=lambda s:html.escape(str(s),quote=False)
shell=open(R+'/en/p/en-news-qadema-men-senior.html',encoding='utf8').read()
i=shell.find("<div class='post-body"); j=shell.find("<div class='post-bottom'")
mid=shell[i:j]; k=mid.find('<!--SHR-->'); shr=mid[k:]
OT='Upcoming matches: Men'; OS='en-news-qadema-men-senior'
STG={'الدور النهائي - الدورة المجمعة الأولى':'Final Round - First Cluster Round','مرحلة تحديد المراكز (السوبر)':'Super League Placement Stage'}
VEN={'صالة 3 باستاد القاهرة الدولي':'Hall 3, Cairo International Stadium','صالة 1 باستاد القاهرة الدولي':'Hall 1, Cairo International Stadium'}
def stage_en(ar):
    return STG.get(ar) or EN.stage(ar)
def dt(d):
    x=datetime.date.fromisoformat(d); return x.strftime('%A ')+str(x.day)+x.strftime(' %B %Y')
def team(n): return EN.team(n)
def build(slug,title,desc,body,ar_slug):
    T=title
    def fix(x): return x.replace(OS,slug).replace(U.quote(OT,safe=''),U.quote(T,safe='')).replace(OT,T)
    head=fix(shell[:i])
    for pat in ('name="description" content="','property="og:description" content="','name="twitter:description" content="'):
        head=re.sub('('+re.escape(pat)+')[^"]*',lambda m:m.group(1)+html.escape(desc,quote=True),head)
    head=head.replace("href='../../index.html' hreflang='ar'","href='../../p/%s.html' hreflang='ar'"%ar_slug)
    head=head.replace('</head>','<link rel="alternate" hreflang="ar" href="https://egybasketball.com/p/%s.html"><link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/%s.html"></head>'%(ar_slug,slug),1)
    import json as _j,re as _r
    head=_r.sub(r'<script type=.application/ld\+json.>(?:(?!</script>).)*BlogPosting.*?</script>','',head,flags=_r.S)
    dd=datetime.date.today().isoformat()
    for s_ in (slug,):
        mm=_r.search(r'(\d{4}-\d{2}-\d{2})',slug); dd=mm.group(1) if mm else dd
    if slug.startswith('en-news-match-'):
        r_=c.execute('select match_date from matches where id=?',(int(slug.rsplit('-',1)[1]),)).fetchone(); dd=r_[0] if r_ else dd
    jl=_j.dumps({"@context":"https://schema.org","@type":"NewsArticle","mainEntityOfPage":{"@type":"WebPage","@id":"https://egybasketball.com/en/p/%s.html"%slug},"headline":T[:110],"description":desc,"datePublished":dd+"T12:00:00+02:00","dateModified":dd+"T12:00:00+02:00","inLanguage":"en","image":{"@type":"ImageObject","url":"https://egybasketball.com/img/og-default-en.jpg","width":1200,"height":630},"author":{"@type":"Person","name":"Elhossien Mohamed"},"publisher":{"@type":"Organization","name":"Egy Basketball","url":"https://egybasketball.com/"}})
    head=head.replace('</head>','<script type="application/ld+json">%s</script></head>'%jl,1)
    out=head+"<div class='post-body entry-content float-container'>"+body+fix(shr)+shell[j:]
    open('%s/en/p/%s.html'%(R,slug),'w',encoding='utf8').write(out)
    # AR twin: language switch -> this EN page + hreflang
    f='%s/p/%s.html'%(R,ar_slug)
    try: a=open(f,encoding='utf8').read()
    except Exception: return
    a2=a.replace("href='../en/index.html' hreflang='en'","href='../en/p/%s.html' hreflang='en'"%slug)
    if 'hreflang="en"' not in a2: a2=a2.replace('</head>','<link rel="alternate" hreflang="ar" href="https://egybasketball.com/p/%s.html"><link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/%s.html"></head>'%(ar_slug,slug),1)
    if a2!=a: open(f,'w',encoding='utf8').write(a2)
today=datetime.date.today(); since=(today-datetime.timedelta(days=DAYS)).isoformat()
try: FORCE=json.load(open('/tmp/central/news_force_ids.json'))
except Exception: FORCE=[]
n=0;skipped=0
def wl(m):
    return (m['an'],m['bn'],m['score_a'],m['score_b']) if m['score_a']>m['score_b'] else (m['bn'],m['an'],m['score_b'],m['score_a'])
# per match
rows=c.execute("""select m.*,t.name_ar tn,ta.name_ar an,tb.name_ar bn,s.name_ar sn from matches m join tournaments t on t.id=m.tournament_id join age_groups ag on ag.id=t.age_group_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join stages s on s.id=m.stage_id
 where m.status='finished' and m.score_a is not null and m.score_a!=m.score_b and m.is_walkover=0 and ag.max_age>=14 and (m.match_date>=? or m.id in (%s))"""%(since,','.join(str(int(x)) for x in FORCE) or '0'),()) if False else None
q="""select m.*,t.name_ar tn,ta.name_ar an,tb.name_ar bn,s.name_ar sn from matches m join tournaments t on t.id=m.tournament_id join age_groups ag on ag.id=t.age_group_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join stages s on s.id=m.stage_id
 where m.status='finished' and m.score_a is not null and m.score_a!=m.score_b and m.is_walkover=0 and ag.max_age>=14 and (m.match_date>=? or m.id in (%s))"""%(','.join(str(int(x)) for x in FORCE) or '0')
for m in c.execute(q,(since,)).fetchall():
    ar=c.execute("select title_ar from news where slug=?",('match-%d'%m['id'],)).fetchone()
    if not ar: continue
    w,l,sw,sl=wl(m); we,le,te=team(w),team(l),EN.tournament(m['tn'])
    if not (we and le and te): skipped+=1; continue
    lead=not ar[0].startswith('فوز')
    day1=m['stage_id']==95 and m['match_date']==c.execute('select min(match_date) from matches where stage_id=95').fetchone()[0]
    se=stage_en(m['sn']) if m['sn'] else None
    if lead:
        mm=re.search(r'(المجموعة \d+) \((.*?)\) في',ar[0]); pm=c.execute("select body_html from news where slug=?",('match-%d'%m['id'],)).fetchone()[0]
        pp=re.search(r'برصيد (\d+) نقاط، متقدماً بفارق (نقطة واحدة|\d+) ?(?:نقاط)? عن (?:<a[^>]*>)?(.+?)(?:</a>)?\.',pm)
        gnum=re.search(r'\d+',mm.group(1)).group(0) if mm else None
        sec=team(re.sub('<[^>]+>','',pp.group(3))) if pp else None
        if not (gnum and pp and sec): lead=False
    if lead:
        title='%s go top of Group %s after beating %s %d-%d'%(we,gnum,le,sw,sl)
        gap='1 point' if pp.group(2)=='نقطة واحدة' else '%s points'%pp.group(2)
        extra='<p>The win lifts %s to the top of Group %s in the %s%s with %s points, %s ahead of %s.</p>'%(E(we),gnum,E(te),(' ('+E(se)+')') if se else '',pp.group(1),gap,E(sec))
    else:
        title='%s beat %s %d-%d'%(we,le,sw,sl)+(' on day one of the cluster round that decides the Alexandria U20 women\'s champion' if day1 else '')
        extra='<p>It was played on day one of the first cluster round that decides the Alexandria U20 women\'s champion.</p>' if day1 else ''
    body='<div class="nw"><p class="dt">%s</p><p>%s beat %s %d-%d in the %s%s, in the game played on %s.</p><p>%s won by %d points.</p>%s<p><a href="../../p/m-%d.html">Match page (Arabic)</a></p></div>'%(dt(m['match_date']),E(we),E(le),sw,sl,E(te),(', '+E(se)) if se else '',dt(m['match_date']),E(we),sw-sl,extra,m['id'])
    desc='%s beat %s %d-%d in the %s.'%(we,le,sw,sl,te)
    build('en-news-match-%d'%m['id'],title,desc,body,'news-match-%d'%m['id']); n+=1
# previews (scheduled matches in the window, AR preview published)
for m in c.execute("""select m.*,t.name_ar tn,ta.name_ar an,tb.name_ar bn,s.name_ar sn,v.name_ar vn from matches m join tournaments t on t.id=m.tournament_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join stages s on s.id=m.stage_id left join venues v on v.id=m.venue_id where m.status='scheduled' and m.match_date>=? and m.match_date<=?""",(today.isoformat(),(today+datetime.timedelta(days=DAYS)).isoformat())).fetchall():
    if not c.execute("select 1 from news where slug=? and status='published'",('preview-%d'%m['id'],)).fetchone(): continue
    ae,be,te=team(m['an']),team(m['bn']),EN.tournament(m['tn'])
    se=stage_en(m['sn']) if m['sn'] else None; ve=(VEN.get(m['vn']) or EN.venue(m['vn'])) if m['vn'] else None
    if not (ae and be and te and m['match_time']) or (m['sn'] and not se) or (m['vn'] and not ve): skipped+=1; continue
    hh,mi=map(int,m['match_time'].split(':')); tt='%d:%02d %s'%((hh%12) or 12,mi,'PM' if hh>=12 else 'AM')
    rk=re.search(r'من (\S+) إلى (\S+)',m['notes'] or '') 
    title='%s v %s: %s preview, %s'%(ae,be,te,dt(m['match_date']))
    body='<div class="nw"><p class="dt">%s</p><p>%s play %s on %s at %s%s in the %s%s.</p>%s<p><a href="../../p/m-%d.html">Match page (Arabic)</a>%s</p></div>'%(dt(m['match_date']),E(ae),E(be),dt(m['match_date']),tt,(', at '+E(ve)) if ve else '',E(te),(', '+E(se)) if se else '','<p>%s</p>'%E('This is a placement game as set out in the official poster.') if 'الترتيب من' in (m['notes'] or '') else '',m['id'],(' | <a href="../../p/st-%d.html">Stage page (Arabic)</a>'%m['stage_id']) if m['stage_id'] else '')
    build('en-news-preview-%d'%m['id'],title,'%s v %s, %s, %s at %s.'%(ae,be,te,dt(m['match_date']),tt),body,'news-preview-%d'%m['id']); n+=1
# round-ups
for r in c.execute("select slug,published_on from news where slug like 'rd-%' and status='published'").fetchall():
    _,sid,gk,d=r['slug'].split('-',3)
    sid,gk=int(sid),int(gk)
    st=c.execute("select s.name_ar sn,t.name_ar tn from stages s join tournaments t on t.id=s.tournament_id where s.id=?",(sid,)).fetchone()
    ms=c.execute("select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.stage_id=? and m.match_date=? and m.status='finished' and m.score_a is not null and (?=0 or m.group_id=?) order by m.match_time,m.id",(sid,d,gk,gk)).fetchall()
    te,se=EN.tournament(st['tn']),stage_en(st['sn'])
    names=[(team(m['an']),team(m['bn'])) for m in ms]
    if not (te and se) or any(not a or not b for a,b in names): skipped+=1; continue
    gl=('Group '+re.search(r'\d+',c.execute('select name_ar from groups where id=?',(gk,)).fetchone()[0]).group(0)) if gk else ''
    if gk and not re.search(r'\d+',c.execute('select name_ar from groups where id=?',(gk,)).fetchone()[0]): skipped+=1; continue
    b='<div class="nw"><p class="dt">%s</p><p>Results from %s in the %s%s on %s:</p><ul>'%(dt(d),E(se),E(te),(', '+gl) if gl else '',dt(d))
    for m,(a,bb) in zip(ms,names):
        sa,sb=m['score_a'],m['score_b']; wn,ln,x,y=(a,bb,sa,sb) if sa>sb else (bb,a,sb,sa)
        b+='<li>%s beat %s %d-%d (<a href="../../p/m-%d.html">match page</a>).</li>'%(E(wn),E(ln),x,y,m['id'])
    b+='</ul>'
    if gk:
        rs=c.execute("select t.name_ar,s.played,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank",(gk,)).fetchall()
        if rs and all(team(x[0]) for x in rs): b+='<p>%s standings:</p><ul>'%gl+''.join('<li>%s: %d points from %d games.</li>'%(E(team(x[0])),x[2],x[1]) for x in rs)+'</ul>'
        nx=c.execute("select m.match_date,ta.name_ar,tb.name_ar from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.stage_id=? and (?=0 or m.group_id=?) and m.status='scheduled' and m.match_date>? order by m.match_date,m.id limit 8",(sid,gk,gk,d)).fetchall()
    else:
        nx=c.execute("select m.match_date,ta.name_ar,tb.name_ar from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.stage_id=? and m.status='scheduled' and m.match_date>? order by m.match_date,m.id limit 8",(sid,d)).fetchall()
    nx=[x for x in nx if team(x[1]) and team(x[2])]
    if nx: b+='<p>Upcoming in this stage: '+'; '.join('%s v %s (%s)'%(E(team(x[1])),E(team(x[2])),x[0]) for x in nx)+'.</p>'
    b+='<p><a href="../../p/st-%d.html">Stage page (Arabic): matches, standings and news</a></p></div>'%sid
    title='%s%s, %s: results from %s'%(se,(' - '+gl) if gl else '',te,dt(d))
    build('en-news-%s'%r['slug'],title,'Results, standings and upcoming games: %s%s, %s, %s.'%(se,(' - '+gl) if gl else '',te,dt(d)),b,'news-%s'%r['slug']); n+=1
# U20 women day one
r=c.execute("select slug,published_on from news where slug like 'u20g-day1-%'").fetchone()
if r:
    d=r['published_on']
    ms=c.execute("select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where stage_id=95 and match_date=? and status='finished' and score_a is not null order by m.id",(d,)).fetchall()
    if len(ms)==2 and all(team(m['an']) and team(m['bn']) for m in ms):
        W=[wl(m) for m in ms]; ws=[team(x[0]) for x in W]
        b='<div class="nw"><p class="dt">%s</p><p>The first cluster round that decides the Alexandria U20 women\'s champion opened with two wins:</p><ul>'%dt(d)
        for m,x in zip(ms,W): b+='<li>%s beat %s %d-%d (<a href="../../p/m-%d.html">match page</a>).</li>'%(E(team(x[0])),E(team(x[1])),x[2],x[3],m['id'])
        b+='</ul>'
        rs=c.execute("select t.name_ar,s.played,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=199 order by s.rank").fetchall()
        if rs and all(team(x[0]) for x in rs): b+='<p>Standings after day one:</p><ul>'+''.join('<li>%s: %d points from %d game.</li>'%(E(team(x[0])),x[2],x[1]) for x in rs)+'</ul>'
        b+='<p><a href="../../p/st-95.html">Stage page (Arabic)</a></p></div>'
        build('en-news-%s'%r['slug'],'%s and %s win on day one of the cluster round that decides the Alexandria U20 women\'s champion'%(ws[0],ws[1]),'Day-one results of the Alexandria U20 women\'s cluster round.',b,'news-%s'%r['slug']); n+=1
print('english auto articles',n,'skipped (no English name known)',skipped)
