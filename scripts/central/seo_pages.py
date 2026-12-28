# Per-match (p/m-<id>.html) and per-group (p/g-<id>.html) pages, DB-driven. SEO phrases come from DB table seo_templates (editable); extra keywords from seo_keywords.
# Rules: U13 and younger (age_groups.results_allowed=0) or "تأسيس": no score, no winner, no standings. Winner only from finished matches with a score. Champion only from a finished match in a stage named exactly النهائي.
import re,sqlite3,sys,html,os,datetime,json
sys.path.insert(0,'/tmp/central')
from match_card import card,longdate
import match_card as _MC; _MC.load_coaches(); _MC.load_stages()
sys.path.insert(0,'/tmp/central')
import poll_block
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape;B='https://egybasketball.com/'
c=sqlite3.connect('/tmp/central/multi_v3.db')
c.executescript("""create table if not exists seo_templates(page_type text,field text,template text,primary key(page_type,field));
create table if not exists seo_keywords(entity_type text,entity_id integer,phrase text,primary key(entity_type,entity_id,phrase));
create table if not exists seo_pages(page_key text primary key,page_type text,entity_id integer,slug text,seo_title text,meta_description text,canonical_url text,og_image text,index_status text,schema_data text,updated_at text,source text);
create table if not exists seo_overrides(page_key text primary key,seo_title text,meta_description text,og_image text,index_status text,note text,updated_by text,updated_at text);
create table if not exists seo_edit_log(id integer primary key autoincrement,page_key text,field text,old_value text,new_value text,source text,at text);""")
_NOW=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).strftime('%Y-%m-%d %H:%M')
OVR={r[0]:r[1:] for r in c.execute("select page_key,seo_title,meta_description,og_image,index_status from seo_overrides")}
_OLD={r[0]:r[1:] for r in c.execute("select page_key,seo_title,meta_description,canonical_url,og_image,index_status,schema_data from seo_pages")}
SEEN={};TTL={}
def seo_reg(key,ptype,eid,fn,title,desc,og,idx,ld):
    """One row per page: the final SEO fields (auto-generated defaults, with any editor override already applied) + an edit log of every change."""
    canon=B.rstrip('/')+'/p/'+fn; lds=json.dumps(ld,ensure_ascii=False,separators=(',',':')) if ld else ''
    new=(title,desc,canon,og,idx,lds); old=_OLD.get(key)
    if old!=new:
        names=['seo_title','meta_description','canonical_url','og_image','index_status','schema_data']
        if old is not None:
            for nm,o,n_ in zip(names,old,new):
                if o!=n_ and nm!='schema_data': c.execute("insert into seo_edit_log(page_key,field,old_value,new_value,source,at) values(?,?,?,?,?,?)",(key,nm,o,n_,'override' if key in OVR else 'auto',_NOW))
        c.execute("insert or replace into seo_pages values(?,?,?,?,?,?,?,?,?,?,?,?)",(key,ptype,eid,fn,title,desc,canon,og,idx,lds,_NOW,'override' if key in OVR else 'auto'))
    SEEN[key]=1

DEF={('match','title_scheduled'):'موعد ومكان مباراة {a} × {b} {date} | {tour} {season}',
('match','title_finished'):'موعد ونتيجة ومكان مباراة {a} {sa}-{sb} {b} {date} | {tour} {season}',
('match','title_finished_winner'):'موعد ونتيجة ومكان مباراة {a} {sa}-{sb} {b} {date} | {tour} {season} - بطل المباراة: {winner}',
('match','desc_scheduled'):'موعد مباراة {a} و{b} يوم {longdate} في {tour} {season}. مكان المباراة: {venue}. الوقت: {time}.',
('match','desc_finished'):'نتيجة مباراة {a} و{b} يوم {longdate} في {tour} {season}: {a} {sa} - {sb} {b}.',
('match','desc_finished_noscore'):'انتهت مباراة {a} و{b} يوم {longdate} في {tour} {season}.',
('group','title'):'ترتيب ونتائج {group} | {tour} {season}',
('group','title_stage'):'ترتيب ونتائج {group} - {stage} | {tour} {season}',
('group','desc'):'ترتيب ونتائج ومباريات {group} في {tour} {season}: {n} فرق. {teams}.',
('group','desc_nostand'):'مباريات {group} في {tour} {season}: {n} فرق. {teams}.',
('tournament','champion'):'بطل {tour} {season}: {team}'}
for (pt,f),t in DEF.items(): c.execute("insert or ignore into seo_templates values(?,?,?)",(pt,f,t))
c.commit()
T={(a,b):t for a,b,t in c.execute("select page_type,field,template from seo_templates")}
import sys;sys.path.insert(0,"/tmp/central")
import team_link as TL
slug={}
for tid,sl in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
    if sl and tid not in slug and os.path.exists(ROOT+'/p/'+sl): slug[tid]=sl
PLACE={}
for vid,mu in c.execute("select va.venue_id,vp.map_url from venue_alias va join venue_places vp on vp.id=va.place_id where va.venue_id is not null and vp.map_url is not null and vp.map_url!=''"): PLACE.setdefault(vid,mu)
shell=open(ROOT+'/p/coach-ali-samir.html',encoding='utf8').read()
i=shell.find("<div class='post-body");j=shell.find("<div class='post-bottom'")
OLDT='كابتن علي سمير علي مرسي: مدرب كرة سلة'
CSS='<style>.nw{direction:rtl;text-align:right;line-height:1.9;font-size:17px}.nw .bx{background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:10px 0}.nw table{border-collapse:collapse;width:100%;margin:8px 0}.nw td,.nw th{border:1px solid #f2d9bf;padding:6px 8px;text-align:center}.nw th{background:#1B2A41;color:#fff}.nw td.n{text-align:right}.nw a{color:#E8590C}</style>'
def mk(fn,h1,title,desc,body,crumb,ld=None,idx='index',og='img/og-default-ar.jpg'):
    h=shell[:i].replace(OLDT,E(h1)).replace('img/og-coach-ali-samir.jpg',og)
    if idx=='noindex': h=h.replace('content="index,follow,max-image-preview:large"','content="index,follow"')
    h=re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">','',h)
    h=h.replace('coach-ali-samir.html',fn)
    h=h.replace('<title>%s | Egy Basketball</title>'%E(h1),'<title>%s</title>'%E(title))
    h=re.sub(r'(property="og:title" content=")[^"]*',lambda m:m.group(1)+E(title,True),h)
    h=re.sub(r'(name="twitter:title" content=")[^"]*',lambda m:m.group(1)+E(title,True),h)
    h=h.replace('"name":"المدربين","item":"https://egybasketball.com/p/coaches.html"','"name":"%s","item":"%s"'%(crumb[0],B+crumb[1]))
    h=h.replace('"name":"%s","item":"https://egybasketball.com/p/%s"'%(E(h1),fn),'"name":"%s","item":"https://egybasketball.com/p/%s"'%(h1.replace('"',''),fn))
    for k in ('name="description" content="','property="og:description" content="','name="twitter:description" content="'):
        h=re.sub('('+re.escape(k)+')[^"]*',lambda m:m.group(1)+E(desc,True),h)
    h=h.replace('</head>',CSS+('<script type="application/ld+json">%s</script>'%json.dumps(ld,ensure_ascii=False,separators=(',',':')) if ld else '')+'</head>',1)
    return h+"<div class='post-body entry-content float-container'>"+body+"</div>"+shell[j:]
def hm(t):
    return None if not t else t[:5]
def timetxt(t):
    if not t: return ''
    h,m=map(int,t.split(':')[:2]); return '%d:%02d %s'%((h-1)%12+1,m,'م' if h>=12 else 'ص')
def shortdate(d):
    x=datetime.date.fromisoformat(d); MO=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
    return '%d %s %d'%(x.day,MO[x.month-1],x.year)
rows=c.execute("""select m.id,m.match_date,m.match_time,m.status,m.is_walkover,m.score_a,m.score_b,m.team_a_id,ta.name_ar,m.team_b_id,tb.name_ar,m.venue_id,v.name_ar,v.map_url,t.name_ar,s.label,t.age_group_id,ag.results_allowed,st.name_ar,st.id,m.group_id,g.name_ar,r.name_ar,t.id,m.slot_a,m.slot_b
 from matches m join tournaments t on t.id=m.tournament_id join seasons s on s.id=t.season_id join age_groups ag on ag.id=t.age_group_id join stages st on st.id=m.stage_id join regions r on r.id=t.region_id
 left join groups g on g.id=m.group_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.match_date is not null and m.status in('scheduled','finished','postponed')""").fetchall()
MD={}
nm=0;champ={}
TINFO={t:(r,code,mx) for t,r,code,mx in c.execute("select t.id,t.region_id,a.code,a.max_age from tournaments t join age_groups a on a.id=t.age_group_id")}
VPL={v:p for v,p in c.execute("select va.venue_id,min(va.place_id) from venue_alias va where va.venue_id is not null and va.place_id is not null group by va.venue_id")}
CPAGE={2:lambda code,mx:'c-%s.html'%code,3:lambda code,mx:'s-alexandria-u%d.html'%mx,4:lambda code,mx:'z-gz-%s.html'%code,6:lambda code,mx:'z-shq-%s.html'%code,7:lambda code,mx:'z-ps-%s.html'%code,5:lambda code,mx:'z-bhr-%s.html'%code}
PLC={}
for _v,_g,_a,_m in c.execute("select va.venue_id,vp.gov,vp.area,vp.map_url from venue_alias va join venue_places vp on vp.id=va.place_id where va.venue_id is not null"): PLC.setdefault(_v,(_g,_a,_m))
NWS={}
for _s,_t in c.execute("select slug,title_ar from news where status='published'"):
    _mn=re.match(r'^(preview|match)-(\d+)$',_s or '')
    if _mn and os.path.exists(ROOT+'/p/news-%s.html'%_s): NWS.setdefault(int(_mn.group(2)),[]).append((_mn.group(1),_s,_t or ''))

# --- matches that must not get a page (no result and not an upcoming live fixture) ---
import datetime as _dt
_TODAY = _dt.date.today().isoformat()
SKIP_MIDS = set()
try:
    _DWIDS = set(r[0] for r in c.execute('select match_id from match_declared_win'))
except Exception:
    _DWIDS = set()
try:
    _rows = c.execute('''select m.id, m.match_date, m.score_a, t.status tstat from matches m
                         left join tournaments t on t.id=m.tournament_id''').fetchall()
    for _r in _rows:
        _id, _d, _sa, _ts = _r[0], _r[1], _r[2], _r[3]
        if _sa is not None:
            continue
        if _id in _DWIDS:  # a declared win still gets its page (winner known, score never recorded)
            continue
        upcoming = bool(_d) and _d >= _TODAY and (_ts == 'active')
        if not upcoming:
            SKIP_MIDS.add(_id)
except Exception:
    SKIP_MIDS = set()

for (mid,d,tm,stt,wo,sa,sb,ia,na,ib,nb,vid,vn,vmu,tn,sea,agid,ra,stn,stid,gid,gn,rn,tid,slot_a,slot_b) in rows:
    # Owner rule (19 Dec 2026): a match page is generated only for
    #   (a) a match that has a recorded result, or
    #   (b) an upcoming match (date today or later) in an active tournament.
    # Postponed / cancelled / old matches without a result get no new page.
    if SKIP_MIDS and mid in SKIP_MIDS:
        continue
    na=na or slot_a or 'غير متاح'; nb=nb or slot_b or 'غير متاح'
    nos=(not ra) or ('تأسيس' in (tn or ''))
    fin=(stt=='finished' and sa is not None and sb is not None)
    miss=(stt=='finished' and sa is None and sb is None)
    win=None
    if fin and not nos and not wo and sa!=sb: win=na if sa>sb else nb
    tourn=tn if (rn in tn or 'الدوريات الوطنية' in rn) else tn+' '+rn
    if tid in _MC.MULTI and stid in _MC.STG: tourn=tourn+' — '+_MC.STG[stid]
    ctx=dict(a=na,b=nb,date=shortdate(d),longdate=longdate(d),tour=tourn,season=sea,venue=vn or '',time=timetxt(tm),winner=win or '',sa=sa,sb=sb)
    if miss: title=('مباراة %s × %s %s | %s %s '%(na,nb,shortdate(d),tourn,sea));desc=T['match','desc_finished_noscore']
    elif fin and not nos and win: title=T['match','title_finished_winner'];desc=T['match','desc_finished']
    elif fin and not nos and not wo: title=T['match','title_finished'];desc=T['match','desc_finished'].replace(' بطل المباراة: {winner}.','')
    elif fin: title=T['match','title_finished'] if (not nos) else T['match','title_scheduled'];desc=T['match','desc_finished_noscore']
    else: title=T['match','title_scheduled'];desc=T['match','desc_scheduled']
    title=title.format(**ctx);desc=desc.format(**ctx)
    # owner rule 2026-12-08: match titles stay inside ~60 chars; the full detail (venue, stage, full competition name)
    # lives in the description, the H1 and the JSON-LD.
    _code=(TINFO.get(tid) or (None,'',None))[1] or ''
    _ag=''
    if _code.startswith('u') and '-' in _code:
        _n,_g=_code.split('-',1); _ag=('ناشئات ' if _g.startswith('girls') else 'ناشئين ')+_n[1:]
    elif _code=='women': _ag='سيدات'
    elif _code=='men': _ag='رجال'
    _comp=''
    for _k in ('السوبر','المرتبط','الدرجة الأولى','الممتاز','كأس مصر'):
        if _k in tn: _comp=_k; break
    _reg='' if (not rn or rn.strip()=='مصر' or 'الدوريات' in rn or 'الوطنية' in rn) else rn.strip()
    _parts=[x for x in (_comp,_ag,_reg) if x]
    _dm=re.sub(r'\s*20\d\d\s*$','',shortdate(d))
    _core=('%s %s-%s %s'%(na,sa,sb,nb)) if (fin and sa not in (None,'') and sb not in (None,'')) else ('%s × %s'%(na,nb))
    _age_reg=' '.join(x for x in (_ag,_reg) if x)
    _cands=[]
    for _c in ((' | '+' '.join(x for x in (_comp,_ag,_reg) if x)+' '+_dm),
                (' | '+_age_reg+' '+_dm) if _age_reg else None,
                (' | '+_ag+' '+_dm) if _ag else None,
                (' | '+_reg+' '+_dm) if _reg else None,
                (' '+_dm),
                (' | '+_age_reg) if _age_reg else None,
                ''):
        if _c and _c not in _cands: _cands.append(_c)
    title=None
    for _c in _cands:
        _t=_core+_c
        if len(_t)<=62: title=_t; break
    if title is None: title=_core
    if len(title)>105: title=title.replace(' | %s %s'%(tourn,sea),' | %s'%tourn)
    if len(desc)>158: desc=desc[:155].rsplit(' ',1)[0]+'...'
    ov=OVR.get('m-%d'%mid); idx='index'; ogp='img/og-default-ar.jpg'
    if ov:
        # owner rule 2026-12-08: an old long override title must not beat the new short title
        if ov[0] and len(ov[0])<=65: title=ov[0]
        desc=ov[1] or desc; ogp=ov[2] or ogp; idx=ov[3] or idx
    h1='%s × %s'%(na,nb)
    sc=((None,None,False) if nos else (sa,sb,bool(wo))) if fin else ((None,None,False) if miss else None)
    cd=card(tourn,d,tm,na,TL.get(ROOT,tid,ia,slug.get(ia)),nb,TL.get(ROOT,tid,ib,slug.get(ib)),vn,vmu or PLACE.get(vid),stt=='postponed',pref='',score=sc,mid=mid,tids=(ia,ib))
    # owner via Main 2026-12-14: a finished match page carries the result, not the fixture line
    _dwname=_MC._dw().get(mid) if mid else None
    lines=[] if (fin or _dwname) else ['<p>%s</p>'%E('موعد ومكان مباراة %s و%s في %s %s: %s%s.'%(na,nb,tourn,sea,longdate(d),('، '+timetxt(tm)) if tm else ''))]
    if fin and not nos and not wo: lines.append('<p>نتيجة المباراة: %s %s - %s %s.</p>'%(E(na),sa,sb,E(nb)))
    elif fin: lines.append('<p>انتهت المباراة%s.</p>'%(' بانسحاب أحد الفريقين' if (wo and not nos) else ''))
    elif miss:
        if _dwname: lines.append('<p>انتهت المباراة بفوز <b>%s</b>. الأرقام: غير متاح.</p>'%E(_dwname))
    if nos: lines.append('<p><b>ملحوظة: مباريات تأسيس، لا تُحسب نتيجة في هذه المباراة.</b></p>')
    _nw=NWS.get(mid)
    if _nw:
        _nw.sort(key=lambda x:0 if x[0]=='match' else 1)
        for _k,_s,_t in _nw: lines.append('<p><a href="news-%s.html">%s: %s</a></p>'%(_s,'اقرأ الخبر' if _k=='match' else 'اقرأ خبر المعاينة',E(_t)))
    _ti=TINFO.get(tid); _cp=CPAGE[_ti[0]](_ti[1],_ti[2]) if _ti and _ti[0] in CPAGE else None
    if stid and os.path.exists(ROOT+'/p/st-%d.html'%stid): lines.append('<p><a href="st-%d.html">المرحلة: %s</a></p>'%(stid,E(stn)))
    if _cp and os.path.exists(ROOT+'/p/'+_cp): lines.append('<p>البطولة: <a href="%s">%s %s: كل المباريات والترتيب</a></p>'%(_cp,E(tourn),E(sea)))
    _vp=VPL.get(vid)
    _mp=vmu or PLACE.get(vid)
    _vl=[]
    if vn:
        if os.path.exists(ROOT+'/p/v-%d.html'%vid): _vp=vid   # link the match's own venue page; the alias
        # place id is a different numbering and pointed at another venue's page
        _vok=_vp and os.path.exists(ROOT+'/p/v-%d.html'%_vp)
        _vl.append('<b>مكان المباراة:</b> '+(('<a href="v-%d.html">%s</a>'%(_vp,E(vn))) if _vok else E(vn)))
        if _mp: _vl.append('<a href="%s" target="_blank" rel="noopener">الموقع على الخريطة</a>'%E(_mp,quote=True))
    # venue unknown: omit the line
    lines.append('<p>'+' | '.join(_vl)+'</p>')
    if gid: lines.append('<p><a href="g-%d.html">%s: الترتيب والنتائج</a> | المرحلة: %s</p>'%(gid,E(gn),E(stn)))
    pb=poll_block.poll(mid,na,nb,B.rstrip('/')+'/p/m-%d.html?s=2#poll'%mid,int(__import__('datetime').datetime.fromisoformat(d+'T'+hm(tm)+':00+02:00').timestamp()*1000) if tm else None,tourn,closed=bool(fin),tt=(timetxt(tm) if tm else '')) if (os.environ.get('POLL_LIVE')=='1' and ((not fin) or d>='2026-11-30') and not nos and stt!='postponed') else ''
    body='<div class="nw"><div id="mcard">'+cd+'</div>'+pb+''.join(lines)+'<p><a href="matches.html">كل المباريات</a></p></div>'
    ld={"@context":"https://schema.org","@type":"SportsEvent","name":h1,"sport":"Basketball","startDate":d+('T'+hm(tm)+':00+02:00' if tm else ''),"eventStatus":"https://schema.org/EventScheduled" if stt!='postponed' else "https://schema.org/EventPostponed","homeTeam":{"@type":"SportsTeam","name":na},"awayTeam":{"@type":"SportsTeam","name":nb},"organizer":{"@type":"Organization","name":"الاتحاد المصري لكرة السلة","url":"https://egypt.basketball/"},"performer":[{"@type":"SportsTeam","name":na},{"@type":"SportsTeam","name":nb}]}
    if vn: ld["location"]={"@type":"Place","name":vn}
    ld.update({"url":B.rstrip('/')+'/p/m-%d.html'%mid,"description":desc,"image":B+'img/logo-b-512.png',"inLanguage":"ar","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","superEvent":{"@type":"SportsEvent","name":(tourn+' '+sea).strip()}})
    if vn and vid in PLC:
        _g,_a,_m=PLC[vid]; _ad={"@type":"PostalAddress","addressCountry":"EG"}
        if _a: _ad["addressLocality"]=_a
        if _g: _ad["addressRegion"]=_g
        ld["location"]["address"]=_ad
        if _m: ld["location"]["hasMap"]=_m
    # keep the SportsEvent markup even when no venue is known: teams, date, competition and result are still valid
    seo_reg('m-%d'%mid,'match',mid,'m-%d.html'%mid,title,desc,B+ogp,idx,ld)
    if title in TTL: print('ALERT duplicate match title',mid,TTL[title],file=sys.stderr)
    TTL[title]=mid
    open(ROOT+'/p/m-%d.html'%mid,'w',encoding='utf8').write(mk('m-%d.html'%mid,h1,title,desc,body,('المباريات','p/matches.html'),ld,idx,ogp));nm+=1
    MD.setdefault(gid,[]).append((d,tm or '99',card(tourn,d,tm,na,TL.get(ROOT,tid,ia,slug.get(ia)),nb,TL.get(ROOT,tid,ib,slug.get(ib)),vn,vmu or PLACE.get(vid),stt=='postponed',pref='',score=sc,href='m-%d.html'%mid,mid=mid,tids=(ia,ib))))
    # champion: final stage named exactly النهائي, finished, with a winner, results allowed
    if fin and not nos and stn.strip()=='النهائي' and win: champ[tid]=(tourn,sea,win)
# groups
ng=0;titles={}
G=c.execute("""select g.id,g.name_ar,st.name_ar,t.id,t.name_ar,s.label,r.name_ar,ag.results_allowed,t.name_ar from groups g join stages st on st.id=g.stage_id join tournaments t on t.id=st.tournament_id join seasons s on s.id=t.season_id join regions r on r.id=t.region_id join age_groups ag on ag.id=t.age_group_id""").fetchall()
cnt={}
for gid,gn,stn,tid,tn,sea,rn,ra,_ in G: cnt[(tid,gn)]=cnt.get((tid,gn),0)+1
for gid,gn,stn,tid,tn,sea,rn,ra,_ in G:
    tourn=tn if (rn in tn or 'الدوريات الوطنية' in rn) else tn+' '+rn
    teams=c.execute("select t.id,t.name_ar from group_teams gt join teams t on t.id=gt.team_id where gt.group_id=? order by t.name_ar",(gid,)).fetchall()
    if not teams and gid not in MD: continue
    stand=c.execute("select t.id,t.name_ar,s.played,s.wins,s.losses,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=? order by s.rank",(gid,)).fetchall() if ra else []
    ctx=dict(group=gn,stage=stn,tour=tourn,season=sea,n=len(teams),teams='، '.join(n for _,n in teams[:8]))
    title=(T['group','title_stage'] if cnt[(tid,gn)]>1 else T['group','title']).format(**ctx)
    desc=(T['group','desc'] if stand else T['group','desc_nostand']).format(**ctx)
    if cnt[(tid,gn)]>1: desc='%s: %s'%(stn,desc)
    if len(desc)>158: desc=desc[:155].rsplit(' ',1)[0]+'...'
    tl=lambda i,n:'<a href="%s">%s</a>'%(slug[i],E(n)) if i in slug else E(n)
    body='<div class="nw"><p>%s</p>'%E('ترتيب ونتائج %s في %s %s.'%(gn,tourn,sea))
    if stand: body+='<table><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فوز</th><th>خسارة</th><th>نقاط</th></tr>'+''.join('<tr><td>%d</td><td class="n">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(k+1,tl(i,n),p or 0,w or 0,l or 0,pt or 0) for k,(i,n,p,w,l,pt) in enumerate(stand))+'</table>'
    else: body+='<div class="bx">'+'، '.join(tl(i,n) for i,n in teams)+'</div>'
    ms=''.join(x[2] for x in sorted(MD.get(gid,[]),key=lambda x:(x[0],x[1])))
    body+=('<h2>المباريات</h2>'+ms if ms else '')+'<p><a href="matches.html">كل المباريات</a></p></div>'
    ov=OVR.get('g-%d'%gid); idx='index'; ogp='img/og-default-ar.jpg'
    if ov: title=ov[0] or title; desc=ov[1] or desc; ogp=ov[2] or ogp; idx=ov[3] or idx
    seo_reg('g-%d'%gid,'group',gid,'g-%d.html'%gid,title,desc,B+ogp,idx,None)
    open(ROOT+'/p/g-%d.html'%gid,'w',encoding='utf8').write(mk('g-%d.html'%gid,'%s: %s'%(gn,tourn),title,desc,body,('المباريات','p/matches.html'),None,idx,ogp));ng+=1
c.execute("create table if not exists tournament_champion(tournament_id integer primary key,champion text)")
c.execute("delete from tournament_champion")
for tid,(tn,sea,w) in champ.items(): c.execute("insert into tournament_champion values(?,?)",(tid,T['tournament','champion'].format(tour=tn,season=sea,team=w)))
c.commit()
print('match pages',nm,'group pages',ng,'champions',len(champ))
c.commit()
# real 404 page (GitHub Pages serves /404.html with HTTP 404 for unknown URLs); links are absolute through <base>
b404=('<div class="nw"><h1>الصفحة غير موجودة</h1><p>الرابط ده مش موجود أو اتنقل. ممكن تكمل من هنا:</p><p><a href="https://egybasketball.com/">الرئيسية</a> | <a href="https://egybasketball.com/p/matches.html">المباريات</a> | <a href="https://egybasketball.com/p/news.html">الأخبار</a></p></div>')
h4=mk('404.html','الصفحة غير موجودة','الصفحة غير موجودة | Egy Basketball','الصفحة غير موجودة على Egy Basketball.',b404,('الرئيسية',''),None,'noindex')
h4=h4.replace('<head>','<head><base href="https://egybasketball.com/p/">',1)
open(ROOT+'/404.html','w',encoding='utf8').write(h4)
