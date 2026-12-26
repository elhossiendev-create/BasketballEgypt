from match_state import state_label
"""Phase 1: venues directory (filters, rental state, share) + one page per venue (matches, clubs). From DB only.
usage: gen_venue_pages_p1.py ROOT  -> writes p/match-venues.html, en/p/en-match-venues.html, p/v-<id>.html, en/p/en-v-<id>.html"""
import re,sqlite3,sys,html,collections,json,glob,os,urllib.parse,datetime
ROOT=sys.argv[1].rstrip('/');E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db');c.row_factory=sqlite3.Row
NA='غير متاح'
ST={'ar':{'unverified':'لم يتم التحقق','available':'متاح للإيجار','unavailable':'غير متاح للإيجار'},'en':{'unverified':'Not verified','available':'Available for rent','unavailable':'Not available for rent'}}
GEN={'القاهرة':'Cairo','الجيزة':'Giza','القليوبية':'Qalyubia','الإسكندرية':'Alexandria','الشرقية':'Sharqia','البحيرة':'Beheira','بورسعيد':'Port Said'}
ORDER=list(GEN)
places=c.execute("select * from venue_places order by gov,area is null,area,name_ar").fetchall()
byid={p['id']:p for p in places}
VEN_EN=dict(c.execute('select id,name_en from venues'))
import importlib.util as _iu
_sp=_iu.spec_from_file_location('translit_ar','/tmp/central/translit_ar.py'); _tr=_iu.module_from_spec(_sp); _sp.loader.exec_module(_tr)
def _en_name(pid,ar_name):
    # the venue's own English name in the DB wins (owner renamed صالة الاتحاد to كمال شلبي with an EN name)
    try:
        _r=__import__('sqlite3').connect('/tmp/central/multi_v3.db').execute(
            'select name_en from venues where name_ar=? and name_en is not null and name_en<>""',(ar_name,)).fetchone()
        if _r and _r[0] and not __import__('re').search('[\u0600-\u06FF]',_r[0]): return _r[0]
    except Exception: pass
    v=VEN_EN.get(pid) or ''
    if v and not __import__('re').search('[\u0600-\u06FF]',v): return v
    try: return _tr.translit(ar_name)
    except Exception: return ar_name
# club -> club page (only when exactly one club page exists)
cp={}
for f in glob.glob('/tmp/central/linkmap_*.json'):
    for pg,m in json.load(open(f)).items():
        for k,v in m.items():
            if v.startswith('t-'):cp.setdefault(k,set()).add(re.sub(r'-u\d+.*$','',v[2:]))
def clubpage(name):
    s=cp.get(name)
    if s and len(s)==1:
        b=list(s)[0]
        if os.path.exists('%s/p/club-%s.html'%(ROOT,b)) or os.path.exists('/tmp/gm/p/club-%s.html'%b):return 'club-%s.html'%b
M=collections.defaultdict(list)
for r in c.execute("""select a.place_id pid,m.match_date d,m.match_time tm,m.status st,m.score_a sa,m.score_b sb,m.is_walkover wo,
 ta.name_ar na,tb.name_ar nb,ca.name_ar cna,cb.name_ar cnb,t.name_ar tn
 from matches m join venue_alias a on a.venue_id=m.venue_id and a.venue_id>0
 join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id join clubs ca on ca.id=ta.club_id join clubs cb on cb.id=tb.club_id
 join tournaments t on t.id=m.tournament_id group by m.id order by m.match_date,m.match_time"""):M[r['pid']].append(r)
def dfmt(d):
    try:return datetime.date.fromisoformat(d).strftime('%d/%m/%Y')
    except:return d or NA
def wa_link(text,url):return 'https://wa.me/?text='+urllib.parse.quote(text+'\n'+url,safe='')
WA_SVG='<svg viewBox="0 0 24 24" aria-hidden="true" width="16" height="16"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 2a8 8 0 1 1-4.2 14.8l-.3-.2-2.4.6.6-2.3-.2-.3A8 8 0 0 1 12 4zm-3 3.5c-.2 0-.5.1-.7.4-.3.4-.9 1-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.8 2.2.9 2.6.7 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.6-.3l-1.7-.8c-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1-.8-.4-1.7-.9-2.5-2.2-.1-.2 0-.3.1-.5l.4-.5.2-.4c.1-.2 0-.4 0-.5l-.8-1.9c-.2-.5-.4-.5-.6-.5z"/></svg>'
CSS='<style>.vn td,.vn th{white-space:normal!important}table.vn{width:100%}table.vn.vl td:nth-child(n+2),table.vn.vl th:nth-child(n+2){white-space:nowrap!important;padding:4px 5px!important;font-size:12px!important}table.vn.vl td:first-child{padding:4px 6px!important;width:60%}.wsh{display:inline-flex;align-items:center;gap:4px;background:#107C41;color:#fff!important;-webkit-text-fill-color:#fff;border-radius:16px;padding:3px 9px;font:700 12px/1.3 inherit;text-decoration:none!important}.vf{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}.vf input,.vf select{flex:1 1 140px;padding:9px;border:2px solid #E8590C;border-radius:10px;font:inherit;background:#fff;color:#1B2A41}.vst{display:inline-block;font-size:11px!important;padding:2px 5px!important;white-space:nowrap!important;border-radius:10px;padding:2px 8px;font-weight:800;font-size:12px;background:#eee;color:#1B2A41}.vst.available{background:#d7f5e0;color:#0b5d2a}.vst.unavailable{background:#fde0e0;color:#8a1c1c}.vk{margin:6px 0;line-height:1.9}.vk b{color:#1B2A41}</style>'
JS='''<script>(function(){var q=document.getElementById('vq'),g=document.getElementById('vg'),a=document.getElementById('va'),cl=document.getElementById('vc'),rs=[].slice.call(document.querySelectorAll('tr[data-n]'));function norm(s){return (s||'').replace(/[\\u064B-\\u0652]/g,'').replace(/[\\u0623\\u0625\\u0622]/g,'\\u0627').replace(/\\u0629/g,'\\u0647').replace(/\\u0649/g,'\\u064A').toLowerCase()}function fill(sel,vals,all){var cur=sel.value;sel.innerHTML='<option value="">'+all+'</option>'+vals.map(function(v){return '<option>'+v+'</option>'}).join('');sel.value=cur}function run(){var t=norm(q.value),G=g.value,A=a.value,C=cl.value,any=!!(t||G||A||C);rs.forEach(function(r){var ok=(!t||norm(r.dataset.n).indexOf(t)>-1)&&(!G||r.dataset.g==G)&&(!A||r.dataset.a==A)&&(!C||(r.dataset.c||'').split('|').indexOf(C)>-1);r.style.display=ok?'':'none'});[].slice.call(document.querySelectorAll('details.grp')).forEach(function(d){var v=d.querySelectorAll('tr[data-n]:not([style*="none"])').length;d.style.display=v?'':'none';if(any&&v)d.open=true;var s=d.querySelector(':scope>summary>span:last-child');if(s&&any)s.textContent=v})}var gs={},as={},cs={};rs.forEach(function(r){gs[r.dataset.g]=1;as[r.dataset.a]=1;(r.dataset.c||'').split('|').forEach(function(x){if(x)cs[x]=1})});var AL=q.dataset.all;fill(g,Object.keys(gs).sort(),q.dataset.lg);fill(a,Object.keys(as).sort(),q.dataset.la);fill(cl,Object.keys(cs).sort(),q.dataset.lc);[q,g,a,cl].forEach(function(e){e.addEventListener('input',run);e.addEventListener('change',run)})})()</script>'''
def page_url(lang,pid):return ('/en/p/en-v-%d.html' if lang=='en' else '/p/v-%d.html')%pid
def template(lang):
    en=lang=='en';src='en/p/en-courts.html' if en else 'p/courts.html'
    return open(ROOT+'/'+src,encoding='utf8').read(),en
def finish(s,en,body,self_,oth,T,D):
    a=s.index('<div dir="'+('ltr' if en else 'rtl')+'" style=');b=s.index("<div class='post-bottom'>");b=s.rindex('</div>',0,b)
    s=s[:a]+body+'\n'+s[b:]
    old=('en/p/en-courts.html' if en else 'p/courts.html')
    ot=('en' if en else 'ar')
    s=s.replace('Basketball courts in Egypt and where to find them',T[0]).replace('ملاعب كرة السلة في مصر وأماكنها',T[0])
    s=s.replace('Basketball courts in Egypt: locations and map',T[1]).replace('ملاعب كرة السلة في مصر: المواقع والخريطة',T[1])
    s=s.replace('Locations of basketball courts and halls in Egypt on the map, with the venue name and city.',D).replace('مواقع ملاعب وصالات كرة السلة في مصر على الخريطة، مع اسم الملعب والمدينة.',D)
    s=s.replace('https://egybasketball.com/'+old,'https://egybasketball.com'+self_)
    s=s.replace('https://egybasketball.com/'+('p/courts.html' if en else 'en/p/en-courts.html'),'https://egybasketball.com'+oth)
    cs=open(ROOT+'/p/c-u16-boys.html',encoding='utf8').read();m=re.search(r"<style data-acc='1'>.*?</style>",cs,re.S)
    if m:s=s.replace('</head>',m.group(0)+'</head>',1)
    return s
today=datetime.date.today().isoformat()
def build_list(lang):
    s,en=template(lang);NAx='N/A' if en else NA
    g=collections.defaultdict(lambda:collections.defaultdict(list))
    for p in places:g[p['gov'] or NA][p['area'] or NA].append(p)
    tot=len(places);wm=sum(1 for p in places if p['map_url'])
    def row(p):
        n=E(p['name_ar'])
        if p['courts'] and p['courts']>1:n+=f" <small>({p['courts']} courts)</small>" if en else f" <small>({p['courts']} ملاعب)</small>"
        u=page_url(lang,p['id']);base='https://egybasketball.com'+u
        loc=f'<a href="{E(p["map_url"])}" target="_blank" rel="noopener" style="color:#E8590C!important;font-weight:800">📍 {"Map" if en else "الخريطة"}</a>' if p['map_url'] else NAx
        st=f'<span class="vst {p["rental_status"]}">{ST[lang][p["rental_status"]]}</span>'
        clubs='|'.join(sorted({x for m in M[p['id']] for x in (m['cna'],m['cnb'])}))
        wa=f'<a class="wsh" target="_blank" rel="noopener nofollow" href="{E(wa_link(p["name_ar"]+(" - "+(GEN.get(p["gov"],p["gov"]) if en else p["gov"]) if p["gov"] else ""),base))}">{WA_SVG} {"Share" if en else "شارك"}</a>'
        return f'<tr data-n="{E(p["name_ar"])}" data-g="{E((GEN.get(p["gov"],p["gov"]) if en else p["gov"]) or NAx)}" data-a="{E(p["area"] or NAx)}" data-c="{E(clubs)}"><td><a href="{posix_rel(u,lang)}" style="color:#1B2A41!important;font-weight:800">{n}</a><br>{wa}</td><td>{loc}</td><td>{st}</td></tr>'
    hd=('<th>Venue</th><th>Location</th><th>Rental</th>' if en else '<th>الملعب</th><th>الموقع</th><th>الإيجار</th>')
    out=''
    for gv in sorted(g,key=lambda x:(ORDER.index(x) if x in ORDER else 99,x)):
        ar_=g[gv];n=sum(len(v) for v in ar_.values());inner=''
        for a in sorted(ar_,key=lambda a:(a==NA,a)):
            rows=''.join(row(p) for p in ar_[a])
            inner+=f'<details class="grp dt"><summary><span>{E(NAx if a==NA else a)}</span><span>{len(ar_[a])}</span></summary><div class="gin"><div class="tw"><table class="vn vl"><tr>{hd}</tr>{rows}</table></div></div></details>'
        out+=f'<details class="grp"><summary><span>{E(GEN.get(gv,gv) if en else gv)}</span><span>{n}</span></summary><div class="gin">{inner}</div></details>'
    if en:
        top=f'<div dir="ltr" style="text-align:left"><p><a href="../../p/match-venues.html">🌐 Arabic</a></p><div style="border-radius:16px;background:#FFF4E8;padding:20px 18px"><h2 style="color:#1B2A41;font-size:26px;line-height:1.4">📍 Match venues</h2><p style="font-size:17px;line-height:1.9">Every venue where matches on this site were played, by governorate and area. Venues: {tot}, {wm} with a map location. Anything not recorded shows "N/A". Rental is "Not verified" until confirmed. Names are shown as recorded in Arabic. Last updated: {today}.</p></div>'
        fl='<div class="vf"><input id="vq" type="search" placeholder="Search venue" data-lg="All governorates" data-la="All areas" data-lc="All clubs"><select id="vg"></select><select id="va"></select><select id="vc"></select></div>'
        tail='<p style="text-align:center;color:#1B2A41;margin-top:14px">Know a venue location or rental details? <a href="en-contact.html" style="color:#E8590C!important;font-weight:800">Contact us</a></p></div>'
        T=('Match venues in Egypt','Match venues in Egypt: locations, rental and matches');D='Basketball match venues in Egypt by governorate and area, with map location, rental status and matches.'
    else:
        top=f'<div dir="rtl" style="text-align:right"><p><a href="../en/p/en-match-venues.html">🌐 الإنجليزية</a></p><div style="border-radius:16px;background:#FFF4E8;padding:20px 18px"><h2 style="color:#1B2A41;font-size:26px;line-height:1.4">📍 ملاعب المباريات</h2><p style="font-size:17px;line-height:1.9">كل الملاعب اللي اتلعب فيها مباريات على الموقع، بالمحافظة ثم المنطقة. عدد الملاعب: {tot}، ومنها {wm} ليها موقع على الخريطة. أي معلومة مش مسجلة بتظهر "{NA}". الإيجار "لم يتم التحقق" لحد ما يتأكد. آخر تحديث: {today}.</p></div>'
        fl='<div class="vf"><input id="vq" type="search" placeholder="ابحث عن ملعب" data-lg="كل المحافظات" data-la="كل المناطق" data-lc="كل الأندية"><select id="vg"></select><select id="va"></select><select id="vc"></select></div>'
        tail='<p style="text-align:center;color:#1B2A41;margin-top:14px">عندك معلومة عن ملعب (موقع أو إيجار)؟ <a href="contact.html" style="color:#E8590C!important;font-weight:800">كلمنا</a></p></div>'
        T=('ملاعب المباريات في مصر','ملاعب المباريات في مصر: المواقع والإيجار والمباريات');D='ملاعب مباريات كرة السلة في مصر حسب المحافظة والمنطقة، مع الموقع على الخريطة وحالة الإيجار والمباريات.'
    body=top+CSS+fl+out+tail+JS
    return finish(s,en,body,'/en/p/en-match-venues.html' if en else '/p/match-venues.html','/p/match-venues.html' if en else '/en/p/en-match-venues.html',T,D)
def posix_rel(u,lang):return os.path.basename(u)
def build_venue(lang,p):
    s,en=template(lang);NAx='N/A' if en else NA;L=lambda a,b:a if en else b
    gv=GEN.get(p['gov'],p['gov']) if en else p['gov']
    u=page_url(lang,p['id']);base='https://egybasketball.com'+u
    ms=M[p['id']]
    clubs=collections.OrderedDict()
    for m in ms:
        for x in (m['cna'],m['cnb']):clubs[x]=clubpage(x)
    cl=' · '.join((f'<a href="{pg if not en else pg}" style="color:#E8590C!important;font-weight:700">{E(n)}</a>' if pg else E(n)) for n,pg in sorted(clubs.items())) or NAx
    if en: cl=cl.replace('href="club-','href="club-')
    def mr(m):
        if m['st']=='finished' and m['sa'] is not None:
            sc=f'<span dir="{"ltr" if en else "rtl"}">{m["sa"]} - {m["sb"]}</span>'+(f' <small>({L("walkover","انسحاب")})</small>' if m['wo'] else '')
        else:sc=state_label(m['st'],m['d'],m['sa'] is not None,en)
        return f'<tr><td style="white-space:nowrap!important">{dfmt(m["d"])}<br><small>{m["tm"] or ""}</small></td><td>{E(m["na"])}</td><td>{sc}</td><td>{E(m["nb"])}</td><td><small>{E(m["tn"])}</small></td></tr>'
    hdr=L('<th>Date</th><th>Team 1</th><th>Result</th><th>Team 2</th><th>Competition</th>','<th>التاريخ</th><th>الفريق الأول</th><th>النتيجة</th><th>الفريق الثاني</th><th>المسابقة</th>')
    mt=f'<div class="tw"><table class="vn"><tr>{hdr}</tr>{"".join(mr(m) for m in ms)}</table></div>' if ms else f'<p>{L("No matches recorded at this venue yet.","لا توجد مباريات مسجلة في هذا الملعب بعد.")}</p>'
    loc=f'<a href="{E(p["map_url"])}" target="_blank" rel="noopener" style="color:#E8590C!important;font-weight:800">📍 {L("Open on map","افتح على الخريطة")}</a>' if p['map_url'] else NAx
    ver=p['rental_verified_at'] or NAx
    rs=f'<span class="vst {p["rental_status"]}">{ST[lang][p["rental_status"]]}</span>'
    rsrc=f'<br><small dir="ltr">({L("source","المصدر")}: {E(p["rental_source"])})</small>' if p['rental_source'] and p['rental_status']!='unverified' else ''
    wa=f'<a class="wsh" target="_blank" rel="noopener nofollow" href="{E(wa_link(p["name_ar"]+" - "+(gv or ""),base))}">{WA_SVG} {L("Share on WhatsApp","شارك على واتساب")}</a>'
    import importlib.util as _iu
    _sp=_iu.spec_from_file_location('news_links','/tmp/central/news_links.py');_nl=_iu.module_from_spec(_sp);_sp.loader.exec_module(_nl)
    wa=_nl.share_row('https://egybasketball.com'+page_url(lang,p['id']),(p['name_ar']+' - '+(gv or '')),'en' if en else 'ar')
    if p['lat'] is not None:
        _q='%s,%s'%(p['lat'],p['lon'])
        loc+=('<div style="margin:10px 0"><iframe title="%s" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q=%s&z=16&output=embed" style="border:0;width:100%%;height:260px;border-radius:10px"></iframe></div>'%(L('Venue map','خريطة الملعب'),_q))
        if p['loc_status']=='needs_check': loc+='<br><small>%s</small>'%L('Location needs checking.','الموقع يحتاج مراجعة.')
    back='match-venues.html' if not en else 'en-match-venues.html'
    kv=[(L('Governorate','المحافظة'),E(gv or NAx)),(L('Area','المنطقة'),E(p['area'] or NAx)),(L('Address','العنوان'),E(p['address'] or NAx)+(f'<br><small dir="ltr">({L("source","المصدر")}: '+' ; '.join((f'<a href="{E(u.strip())}" rel="nofollow noopener" target="_blank">{E(u.strip().split("/")[2])}</a>' if u.strip().startswith('http') else E(u.strip())) for u in p['address_source'].split(';'))+')</small>' if p['address'] and p['address_source'] else '')),(L('Location','الموقع'),loc),(L('Rental','إمكانية الإيجار'),rs+rsrc),(L('Rental last verified','آخر تحقق من الإيجار'),E(ver))]  # owner-club line removed on the owner's instruction: no trusted venue-owner data in the DB yet
    dl=''.join(f'<p class="vk"><b>{k}:</b> {v}</p>' for k,v in kv)
    name=E(p['name_ar'])
    if en:
        top=f'<div dir="ltr" style="text-align:left"><p><a href="{back}">← All match venues</a> · <a href="../../p/v-{p["id"]}.html">🌐 Arabic</a></p>'
    else:
        top=f'<div dir="rtl" style="text-align:right"><p><a href="{back}">← كل ملاعب المباريات</a> · <a href="../en/p/en-v-{p["id"]}.html">🌐 الإنجليزية</a></p>'
    body=top+f'<div style="border-radius:16px;background:#FFF4E8;padding:18px"><h2 style="color:#1B2A41;font-size:24px;line-height:1.4">📍 {name}</h2>{dl}<p>{wa}</p></div><h3 style="color:#1B2A41;margin-top:16px">{L("Matches at this venue","المباريات في هذا الملعب")} ({len(ms)})</h3>'+CSS+mt+'</div>'
    _vn=_en_name(p['id'],p['name_ar']) if en else p['name_ar']
    T=(f'{_vn}: '+L('match venue','ملعب مباريات'),)*2
    D=L(f'{_vn}: venue details, rental status and matches played there.',f'{p["name_ar"]}: بيانات الملعب وحالة الإيجار والمباريات اللي اتلعبت فيه.')
    s=finish(s,en,body,u,page_url('ar' if en else 'en',p['id']),T,D)
    s=re.sub(r'<title>[^<]*</title>','<title>%s | Egy Basketball</title>'%E(T[0]),s,1)
    return s
for lang in('ar','en'):
    open(ROOT+('/en/p/en-match-venues.html' if lang=='en' else '/p/match-venues.html'),'w',encoding='utf8').write(build_list(lang))
    for p in places:open(ROOT+page_url(lang,p['id']),'w',encoding='utf8').write(build_venue(lang,p))
print('ok',len(places))
