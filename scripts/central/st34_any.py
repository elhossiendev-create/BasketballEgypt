# -*- coding: utf-8 -*-
"""Stage hub pages p/st-<stage id>.html built from the DB: stage matches + group standings + related news. Idempotent. Usage: stage_hub.py ROOT
Shell/head comes from the stage's first group page (g-<id>.html) so site chrome stays identical."""
import sqlite3,re,sys,os,html,datetime,json
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
# Giza foundation stage pages: upcoming match days first, completed days at the end (owner request 2026-12-10)
PAST_LAST={130,131,132,133,134,135,136,137}
def _ord(sid):
    if True:
        return ("order by m.match_date is null,"
                "(case when m.match_date>=date('now','+2 hours') then 0 else 1 end),"
                "(case when m.match_date>=date('now','+2 hours') then m.match_date end) asc,"
                "(case when m.match_date<date('now','+2 hours') then m.match_date end) desc,"
                "m.match_time,m.id")
    return "order by m.match_date is null,m.match_date,m.match_time,m.id"
E=lambda s:html.escape(str(s),quote=True)
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
B='https://egybasketball.com/'
START="<div class='post-body entry-content float-container'>"
import importlib.util
def _ld(nm):
    sp=importlib.util.spec_from_file_location(nm,'/tmp/central/%s.py'%nm); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
MC=_ld('match_card'); TL=_ld('team_link'); MC.load_coaches(); MC.load_stages()
n=0
stages=c.execute("""select st.id,st.name_ar sn,t.id tid,t.name_ar tn,r.name_ar rn,s.label sea from stages st join tournaments t on t.id=st.tournament_id join seasons s on s.id=t.season_id join regions r on r.id=t.region_id
  where exists(select 1 from matches m where m.stage_id=st.id) and s.label like '2026%' """).fetchall()
for st in stages:
    sid=st['id']
    groups=c.execute("select id,name_ar from groups where stage_id=? order by ordinal,id",(sid,)).fetchall()
    segs=[];shell=None;fbg=None
    for g in groups:
        f=ROOT+'/p/g-%d.html'%g['id']
        if not os.path.exists(f): continue
        s=open(f,encoding='utf8').read()
        i=s.find(START); j=s.find('<!--SHR-->')
        if j<0: j=s.find("<div class='post-bottom'>")
        if i<0 or j<0: continue
        if shell is None: shell=s
        seg=s[i+len(START):j]
        if seg.endswith('</div>'): seg=seg[:-6]
        seg=re.sub(r'<p><a href="matches.html">كل المباريات</a></p>','',seg)
        segs.append('<h2 id="g%d"><a href="g-%d.html">%s</a></h2>%s'%(g['id'],g['id'],E(g['name_ar']),seg))
    _fell=False
    if shell is None:
        ra_=c.execute("select a.results_allowed from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?",(st['tid'],)).fetchone()[0]
        cards=[]
        for m in c.execute("""select m.match_date d,m.match_time tm,m.status st,m.is_walkover wo,m.score_a sa,m.score_b sb,coalesce(ta.name_ar,m.slot_a) na,coalesce(tb.name_ar,m.slot_b) nb,ta.id ia,tb.id ib,v.name_ar vn,v.map_url vmu,m.id mid from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.stage_id=? and m.status!='cancelled' """+_ord(sid)+""" """,(sid,)).fetchall():
            if not ra_ and m['st']=='finished': continue
            if not m['na'] or not m['nb']: continue
            pa=TL.get(ROOT,st['tid'],m['ia']) if m['ia'] else None; pb=TL.get(ROOT,st['tid'],m['ib']) if m['ib'] else None
            mh='m-%d.html'%m['mid'] if os.path.exists(ROOT+'/p/m-%d.html'%m['mid']) else None
            cards.append(MC.card(MC.label_for(st['tid'],sid),m['d'],m['tm'],m['na'],pa,m['nb'],pb,m['vn'] or None,m['vmu'] or None,m['st']=='postponed',pref='',href=mh,score=(m['sa'],m['sb'],bool(m['wo'])) if (m['st']=='finished' and ra_) else None,mid=m['mid'] if mh else None,tids=(m['ia'],m['ib'])))
        if not cards: continue
        import glob as _g
        gf=sorted(_g.glob(ROOT+'/p/g-*.html'))[0]
        shell=open(gf,encoding='utf8').read(); fbg=int(re.search(r'g-(\d+)',os.path.basename(gf)).group(1))
        segs.append('<h2>المباريات</h2>'+''.join(cards))
        _fell=True
    if 'class="mc' not in ''.join(segs):
        _ra=c.execute("select a.results_allowed from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?",(st['tid'],)).fetchone()[0]
        _cards=[]
        for m in c.execute("""select m.match_date d,m.match_time tm,m.status st,m.is_walkover wo,m.score_a sa,m.score_b sb,coalesce(ta.name_ar,m.slot_a) na,coalesce(tb.name_ar,m.slot_b) nb,ta.id ia,tb.id ib,v.name_ar vn,v.map_url vmu,m.id mid from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.stage_id=? and m.status!='cancelled' """+_ord(sid)+""" """,(sid,)).fetchall():
            if not m['na'] or not m['nb']: continue
            if not _ra and m['st']=='finished': continue
            _pa=TL.get(ROOT,st['tid'],m['ia']) if m['ia'] else None; _pb=TL.get(ROOT,st['tid'],m['ib']) if m['ib'] else None
            _mh='m-%d.html'%m['mid'] if os.path.exists(ROOT+'/p/m-%d.html'%m['mid']) else None
            _cards.append(MC.card(MC.label_for(st['tid'],sid),m['d'],m['tm'],m['na'],_pa,m['nb'],_pb,m['vn'] or None,m['vmu'] or None,m['st']=='postponed',pref='',href=_mh,score=(m['sa'],m['sb'],bool(m['wo'])) if (m['st']=='finished' and _ra) else None,mid=m['mid'] if _mh else None,tids=(m['ia'],m['ib'])))
        if _cards: segs.append('<h2>المباريات</h2>'+''.join(_cards))
        _fell=True

    # completeness: every non-cancelled match in the stage must be listed, including matches that sit
    # outside any group (finals, knockout rounds) and rounds added later. Only when the page body came
    # from group pages; otherwise the fallback block above already listed every match of the stage.
    _inc=[g['id'] for g in groups if os.path.exists(ROOT+'/p/g-%d.html'%g['id'])]
    if _inc and not _fell:
        _seen=set()
        for _g in _inc:
            _seen|=set(int(x) for x in re.findall(r'm-(\d+)\.html',open(ROOT+'/p/g-%d.html'%_g,encoding='utf8').read()))
        _ra2=c.execute("select a.results_allowed from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?",(st['tid'],)).fetchone()[0]
        _miss=[]
        for m in c.execute("""select m.match_date d,m.match_time tm,m.status st,m.is_walkover wo,m.score_a sa,m.score_b sb,coalesce(ta.name_ar,m.slot_a) na,coalesce(tb.name_ar,m.slot_b) nb,ta.id ia,tb.id ib,v.name_ar vn,v.map_url vmu,m.id mid from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.stage_id=? and m.status!='cancelled' """+_ord(sid)+""" """,(sid,)).fetchall():
            if m['mid'] in _seen: continue
            if not m['na'] or not m['nb']: continue
            if not _ra2 and m['st']=='finished': continue
            _pa=TL.get(ROOT,st['tid'],m['ia']) if m['ia'] else None; _pb=TL.get(ROOT,st['tid'],m['ib']) if m['ib'] else None
            _mh='m-%d.html'%m['mid'] if os.path.exists(ROOT+'/p/m-%d.html'%m['mid']) else None
            _miss.append(MC.card(MC.label_for(st['tid'],sid),m['d'],m['tm'],m['na'],_pa,m['nb'],_pb,m['vn'] or None,m['vmu'] or None,m['st']=='postponed',pref='',href=_mh,score=(m['sa'],m['sb'],bool(m['wo'])) if (m['st']=='finished' and _ra2) else None,mid=m['mid'] if _mh else None,tids=(m['ia'],m['ib'])))
        if _miss: segs.append('<h2>بقية مباريات المرحلة</h2>'+''.join(_miss))
    tname=st['tn'] if (st['rn'] in st['tn'] or 'الدوريات الوطنية' in st['rn']) else st['tn']+' '+st['rn']
    h1='%s: %s'%(tname,st['sn'])
    title='%s | %s %s'%(st['sn'],tname,st['sea']); desc='المباريات وجدول الترتيب وأخبار %s في %s %s.'%(st['sn'],tname,st['sea'])
    if len(desc)>158: desc=desc[:155].rsplit(' ',1)[0]+'...'
    news=c.execute("""select n.slug,n.title_ar,n.published_on from news n join matches m on n.slug='match-'||m.id where m.stage_id=? and n.status='published' order by n.published_on desc,m.id desc""",(sid,)).fetchall()
    news=list(c.execute("select slug,title_ar,published_on from news where slug like ? and status='published' order by published_on desc",('rd-%d-%%'%sid,)).fetchall())+list(news)
    news=list(c.execute("select n.slug,n.title_ar,n.published_on from news n join matches m on n.slug='preview-'||m.id where m.stage_id=? and n.status='published' and m.status='scheduled' order by m.match_date,m.match_time limit 12",(sid,)).fetchall())+list(news)
    if sid==95: news=list(c.execute("select slug,title_ar,published_on from news where slug like 'u20g-day1-%' and status='published'").fetchall())+list(news)
    nh=''
    if news: nh='<h2 id="news">أخبار المرحلة</h2><ul class="nl">'+''.join('<li><a href="news-%s.html">%s</a></li>'%(x['slug'],E(x['title_ar'])) for x in news)+'</ul>'
    import datetime as _d
    _t=_d.date.today().isoformat()
    allst=c.execute("select st2.id,st2.name_ar,st2.ordinal,(select min(match_date) from matches m where m.stage_id=st2.id) d0,(select min(match_date) from matches m where m.stage_id=st2.id and m.status='scheduled' and m.match_date>=?) nxt,(select max(match_date) from matches m where m.stage_id=st2.id and m.status='finished') lastd from stages st2 where st2.tournament_id=? and exists(select 1 from matches m where m.stage_id=st2.id) and st2.name_ar not like 'المباريات القادمة%' order by coalesce((select min(match_date) from matches m where m.stage_id=st2.id),(select max(match_date) from matches m join stages s2 on s2.id=m.stage_id where s2.tournament_id=st2.tournament_id and s2.ordinal<st2.ordinal),'9999'),st2.ordinal,st2.id",(_t,st['tid'])).fetchall()
    cur=None
    pend=[x for x in allst if x['nxt']]
    if pend: cur=min(pend,key=lambda x:(x['nxt'],x['ordinal']))['id']
    elif allst: cur=allst[-1]['id']
    sh=''
    if len(allst)>1:
        li=''
        for x in allst:
            tag=' <span style="background:#E8590C;color:#fff;border-radius:8px;padding:1px 7px;font-size:12px">المرحلة الحالية</span>' if x['id']==cur else ''
            if x['id']==sid: li+='<li><strong>%s</strong> (هذه الصفحة)%s</li>'%(E(x['name_ar']),tag)
            else: li+='<li><a href="st-%d.html">%s</a>%s</li>'%(x['id'],E(x['name_ar']),tag)
        sh='<h2>مراحل البطولة بالترتيب</h2><ol class="nl">'+li+'</ol>'
    body='<div class="nw"><h2 class="pt" style="font-size:22px;color:#1B2A41">%s</h2><p>%s</p><p><a href="#news">أخبار المرحلة</a></p></div>'%(E(h1),E('مركز المرحلة: كل المباريات وجدول الترتيب والأخبار لـ %s في %s %s.'%(st['sn'],tname,st['sea'])))+''.join(segs)+'<div class="nw">'+nh+sh+'<p><a href="matches.html">كل المباريات</a></p></div>'
    fn='st-%d.html'%sid
    h=shell[:shell.find(START)]
    _j=shell.find('<!--SHR-->')
    if _j<0: _j=shell.find("<div class='post-bottom'>")
    tail=shell[_j:]
    # the share row belongs to the source group page, not to this stage page: drop it and
    # let share_all.py build one from this page's own title and URL.
    if tail.startswith('<!--SHR-->'):
        _k=tail.find('</div>')
        if _k>0: tail=tail[_k+6:]
    h=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%E(title),h,1)
    h=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+E(desc),h)
    h=re.sub(r'(property="og:description" content=")[^"]*',lambda m:m.group(1)+E(desc),h)
    h=re.sub(r'(name="twitter:description" content=")[^"]*',lambda m:m.group(1)+E(desc),h)
    h=re.sub(r'(property="og:title" content=")[^"]*',lambda m:m.group(1)+E(title),h)
    h=re.sub(r'(name="twitter:title" content=")[^"]*',lambda m:m.group(1)+E(title),h)
    gid0=fbg or groups[0]['id']
    h=h.replace('p/g-%d.html'%gid0,'p/'+fn).replace('/g-%d.html'%gid0,'/'+fn)
    h=re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)",lambda m:m.group(1)+E(h1)+m.group(3),h,count=1,flags=re.S)
    h=re.sub(r'<script type="application/ld\+json">.*?</script>','',h,flags=re.S) if False else h
    out=h+START+body+'</div>'+tail
    _esc=json.dumps(title,ensure_ascii=False)[1:-1]
    out=re.sub(r'("position":3,"name":")[^"]*(")',lambda m:m.group(1)+_esc+m.group(2),out,count=1)
    open(ROOT+'/p/'+fn,'w',encoding='utf8').write(out); n+=1
print('stage hubs',n)
