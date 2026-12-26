# English matches page (same row design + search + cascading filters as p/matches.html). Output: en/p/en-match-center.html
# Names: DB English (teams.name_en / team_page_link lang=en / tournaments.name_en) first, then DRAFT names from en_names.py, else the Arabic name.
import os,sys,re,sqlite3,datetime,html,json
os.environ['MC_LANG']='en'
sys.path.insert(0,'/tmp/central')
import match_card as MC, en_names as EN, team_link as TL
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
TODAY=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()
DAYS=21;PAST=35
c=sqlite3.connect('/tmp/central/multi_v3.db')
MC.load_stages()
src=open('/tmp/central/matches_strip.py',encoding='utf-8').read()
CSS=eval(re.search(r"^CSS=('''.*?''')\n",src,re.S|re.M).group(1)).replace('</style>',MC.ROWCSS+'.ms .mvr .tl:last-child{text-align:right}.ms .mf2,.ms .mf2 *{direction:ltr}</style>')
JS=eval(re.search(r"^JS=('''.*?''')\n",src,re.S|re.M).group(1))
FLT=open('/tmp/central/flt.html',encoding='utf-8').read().strip()
R=[('dir="rtl"','dir="ltr"'),("ابحث باسم فريق أو نادي أو ملعب…","Search a team, club or venue…"),
('كل المناطق','All regions'),('كل الفئات','All categories'),('كل الأعمار','All ages'),('كل البطولات','All competitions'),('كل المراحل','All stages'),
('📅 اليوم','📅 Today'),('مسح الفلاتر','Clear filters'),(' إخفاء المنتهية',' Hide finished'),(' مباراة',' matches'),(' (كل الأيام)',' (all days)'),
('لا توجد مباريات بهذه الفلاتر — جرّب مسح بعضها.','No matches for these filters. Try clearing some.'),('⏳ بانتظار النتيجة','⏳ Awaiting result'),
("'تحت ' + v","'U' + v"),("a.localeCompare(b, 'ar')","a.localeCompare(b, 'en')"),
("['الاتحاد المصري', 'القاهرة', 'الإسكندرية', 'الجيزة', 'البحيرة', 'الشرقية', 'بورسعيد', 'الغربية']","['Egyptian Federation','Cairo','Alexandria','Giza','Beheira','Sharqia','Port Said','Gharbia']"),
("['ناشئين', 'ناشئات', 'شباب', 'شابات', 'رجال', 'سيدات']","['Boys','Girls','Young Men','Young Women','Men','Women']"),
('aria-label="بحث"','aria-label="Search"'),('aria-label="المنطقة"','aria-label="Region"'),('aria-label="الفئة"','aria-label="Category"'),('aria-label="السن"','aria-label="Age"'),('aria-label="البطولة"','aria-label="Competition"'),('aria-label="المرحلة"','aria-label="Stage"')]
for a,b in R: FLT=FLT.replace(a,b)
# English names
enT={}
for tid,n in c.execute("select team_id,name from team_page_link where lang='en' and name is not null"): enT.setdefault(tid,n)
for tid,n in c.execute("select id,name_en from teams where name_en is not null and name_en!=''"): enT[tid]=n
tname=dict(c.execute('select id,name_ar from teams'))
def tn(tid,ar):
    return enT.get(tid) or (EN.team(tname.get(tid) or ar or '') if (tid or ar) else None) or (ar or 'TBA')
TN={i:(n or EN.tournament(a) or a) for i,a,n in c.execute('select id,name_ar,name_en from tournaments')}
STG={}
for sid,nm,disp in c.execute('select id,name_ar,display_ar from stages'): STG[sid]=EN.stage(disp or nm) or (disp or nm)
MULTI=MC.MULTI
def lab(tid,sid):
    b=TN.get(tid,'')
    return (b+' - '+STG[sid]) if (tid in MULTI and sid in STG and b) else (b or STG.get(sid,''))
REGN={i:n for i,n in c.execute('select id,name_en from regions')}; REGN[8]='Egyptian Federation'
def cat_of(code):
    if code=='men-senior': return 'Men'
    if code=='women-senior': return 'Women'
    if code.startswith('u20'): return 'Young Men' if code.endswith('boys') else 'Young Women'
    return 'Boys' if code.endswith('boys') else 'Girls'
end=TODAY+datetime.timedelta(days=DAYS-1)
rows=c.execute("""select m.match_date,m.match_time,t.name_ar,m.team_a_id,ta.name_ar,m.slot_a,m.team_b_id,tb.name_ar,m.slot_b,v.name_ar,m.status,m.venue_id,v.map_url,m.score_a,m.score_b,m.is_walkover,t.age_group_id,t.name_ar,m.id,m.tournament_id,m.stage_id,t.region_id,ag.max_age,ag.code,sg.display_ar,sg.name_ar
 from matches m join tournaments t on t.id=m.tournament_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id join age_groups ag on ag.id=t.age_group_id left join stages sg on sg.id=m.stage_id
 where m.match_date between ? and ? and (m.status in ('scheduled','postponed') or (m.status='finished' and m.score_a is not null and m.score_b is not null and m.match_date<=?))""",((TODAY-datetime.timedelta(days=PAST)).isoformat(),end.isoformat(),TODAY.isoformat())).fetchall()
M={}
for d,tm,tnm,ia,na,sla,ib,nb,slb,vn,st,vid,vmu,sca,scb,wo,agid,tname_,mid,trn,sid,rid,agmax,agcode,sgd,sgn in rows:
    nos=(agid in (9,10,11,12,13)) or ('تأسيس' in (tname_ or ''))
    sc=((None,None,False) if nos else (sca,scb,wo)) if st=='finished' else None
    stg=STG.get(sid,'')
    at={'region':REGN.get(rid,'Egyptian Federation'),'catg':cat_of(agcode or ''),'age':(str(agmax) if agmax and agmax<99 else ''),'comp':TN.get(trn,tnm),'stage':stg}
    M.setdefault(d,[]).append((tm or '99:99',lab(trn,sid),tn(ia,na) if (ia or na) else (EN.team(sla or '') or sla or 'TBA'),tn(ib,nb) if (ib or nb) else (EN.team(slb or '') or slb or 'TBA'),EN.venue(vn) if vn else None,st=='postponed',sc,mid,at,TL.get(ROOT,trn,ia),TL.get(ROOT,trn,ib)))
WD=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];MO=['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
strip=[];panes=[]
NOWD=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2)))
RD={r[0]:r[1] for r in c.execute("select id,round_en from matches where round_en is not null")}
for k in range(-PAST,DAYS):
    d=TODAY+datetime.timedelta(days=k);ds=d.isoformat();has=ds in M
    lb='Today' if k==0 else ('Tomorrow' if k==1 else ('Yesterday' if k==-1 else WD[d.weekday()]))
    strip.append('<button type="button" class="dy%s%s" data-d="%s"><small>%s</small><b>%d</b><i>%s</i></button>'%(' on' if k==0 else '',' has' if has else '',ds,lb,d.day,MO[d.month]))
    cards=''
    if has:
        groups={}
        for tm,l,a,b,v,post,sc,mid,at,pa,pb in sorted(M[ds],key=lambda x:(x[0],x[1],x[2])): groups.setdefault(l,[]).append((tm,a,b,v,post,sc,mid,at,pa,pb))
        for l,items in groups.items():
            cards+='<div class="mgrp"><h3 class="mgh">%s (%d)</h3>'%(E(l),len(items))
            for tm,a,b,v,post,sc,mid,at,pa,pb in items:
                live=False
                if ds==TODAY.isoformat() and tm!='99:99' and sc is None and not post:
                    try:
                        s_=datetime.datetime.strptime(ds+' '+tm,'%Y-%m-%d %H:%M').replace(tzinfo=NOWD.tzinfo)
                        live=datetime.timedelta(0)<=NOWD-s_<=datetime.timedelta(hours=2,minutes=30)
                    except Exception: pass
                cards+=MC.row(l,ds,None if tm=='99:99' else tm,a,b,v,post,'../../p/',sc,mid if os.path.exists(ROOT+'/p/m-%d.html'%mid) else None,live,at,pa,pb,rd=RD.get(mid))
            cards+='</div>'
    else: cards='<div class="none">No matches scheduled on this day</div>'
    panes.append('<div class="pn%s" data-d="%s">%s</div>'%(' on' if k==0 else '',ds,cards))
BLOCK=('<!--MS--><div class="ms" id="ms-top"><h2 style="margin:0 0 8px;font-size:20px;color:#1B2A41;display:flex;justify-content:space-between;align-items:center;gap:8px">Matches <a class="all" data-base="en-match-center.html" href="en-match-center.html?d=%s#ms-top" style="font-size:13px;color:#E8590C!important;font-weight:700;text-decoration:none">Show all</a></h2>'
 '<div class="strip" dir="ltr"><button type="button" class="dy" data-d="all"><small>&#9776;</small><b>All</b><i>all days</i></button>%s</div>%s'
 '<div class="shr"><a class="sh wa" target="_blank" rel="noopener" href="#">📲 Share today\'s matches</a><button type="button" class="sh cp">🔗 Copy link</button></div>%s</div><!--/MS-->')%(TODAY.isoformat(),''.join(strip),FLT,''.join(panes))
s=open(ROOT+'/en/p/en-matches.html',encoding='utf-8').read()
i=s.find("id='post-body-"); i=s.find('>',i)+1
j=s.find('<!--SHR-->',i)
if j<0: j=s.find("<div class='post-bottom'",i)
s=s[:i]+BLOCK+s[j:]
s=s.replace('</head>',CSS+JS+'</head>',1)
TT='All basketball matches in Egypt: search and filter'
s=re.sub(r"(<h1 class='post-title entry-title'>)[^<]*",lambda m:m.group(1)+TT,s,count=1)
s=re.sub(r'<title>[^<]*</title>','<title>%s | Egy Basketball</title>'%TT,s,count=1)
# share card must carry the same words as the page (owner caught a cloned og:title, 26 Dec 2026)
s=re.sub(r'(<meta[^>]+property=["\']og:title["\'][^>]+content=["\'])[^"\']*', lambda m: m.group(1)+TT+' | Egy Basketball', s, count=1)
s=re.sub(r'(<meta[^>]+name=["\']twitter:title["\'][^>]+content=["\'])[^"\']*', lambda m: m.group(1)+TT+' | Egy Basketball', s, count=1)
s=re.sub(r"<link[^>]*rel='canonical'[^>]*/?>","<link href='https://egybasketball.com/en/p/en-match-center.html' rel='canonical'/>",s)
open(ROOT+'/en/p/en-match-center.html','w',encoding='utf-8').write(s)
print('EN page written, matches:',sum(len(v) for v in M.values()),'days with matches:',len(M))
