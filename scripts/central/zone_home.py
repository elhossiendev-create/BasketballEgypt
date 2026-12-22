# -*- coding: utf-8 -*-
"""Unified zone home template (data-driven, one DB). Usage: zone_home.py ROOT [region_id ...]. Adding a zone = add a row to ZONES."""
import sqlite3,sys,re,html,datetime,os,importlib.util,json
from collections import defaultdict
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
MC=ld('match_card'); MC.load_coaches(); MC.load_stages(); CL=ld('comp_link'); TL=ld('team_link')
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
# region_id: (file, zone name, standings verified against official source?)
ZONES={14:('z-dakahlia.html','الدقهلية ودمياط',True),9:('z-gharbia.html','الغربية',False),11:('z-assiut.html','أسيوط',False),12:('z-qlr.html','قنا والأقصر والبحر الأحمر',False),
       6:('z-sharqia.html','الشرقية',False),5:('z-beheira.html','البحيرة',False),4:('z-giza.html','الجيزة',False),7:('z-portsaid.html','بورسعيد',False),15:('z-suez-ismailia.html','السويس والإسماعيلية',False),10:('z-kfs.html','كفرالشيخ',False),2:('z-cairo.html','القاهرة',False),3:('z-alexandria.html','الإسكندرية',False)}
EXTRA={15:['club-suez-select.html','t-suez-select.html'],2:['cairo.html'],3:['s-alexandria-first-men.html','s-alexandria-first-women.html','s-alexandria-u14.html','s-alexandria-u16.html','s-alexandria-u18.html','s-alexandria-u20.html','s-alexandria-final-u14-boys.html','s-alexandria-final-u18-boys.html','s-alexandria-final-u20-girls.html','../alex/index.html']}
ZONE_RES={9:[('gharbia-u16-boys-results.html','جدول نتائج تحت 16 سنة أولاد')],5:[('beheira-u16-girls-results.html','جدول نتائج تحت 16 سنة بنات')]}  # verified-results table pages (verified_results_pages.py)
ZONE_NEWS={12:('aluminium-u16g-qena-2026-12-02',),2:('cairo-u14-boys-2026-12-04',)}
only=[int(x) for x in sys.argv[2:]] or list(ZONES)
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
today=datetime.date.today().isoformat(); since=(datetime.date.today()-datetime.timedelta(days=10)).isoformat()
shell_src=open(R+'/p/z-kfs.html',encoding='utf8').read() if os.path.exists(R+'/p/z-kfs.html') else None
SHELL=open('/tmp/central/z_shell.html',encoding='utf8').read() if os.path.exists('/tmp/central/z_shell.html') else shell_src
if not os.path.exists('/tmp/central/z_shell.html'): open('/tmp/central/z_shell.html','w',encoding='utf8').write(shell_src)
CSS='<style data-zh="1">.zh-nav{position:sticky;top:48px;z-index:50;display:flex;gap:6px;overflow-x:auto;padding:8px 4px;background:#fff;border-bottom:2px solid #E8590C;margin:0 0 10px}.zh-nav a{flex:0 0 auto;background:#FFF4E8;border:1px solid #E8590C;color:#1B2A41!important;border-radius:16px;padding:5px 12px;font-weight:700;font-size:13px;text-decoration:none}.zh-hd{background:#1B2A41;color:#fff;border-radius:14px;padding:16px;margin:0 0 10px;text-align:center}.zh-hd h1,.zh-hd h2{margin:0;font-size:22px;color:#fff}.zh-hd p{margin:4px 0 0;color:#FFE3D1;font-size:14px}.zh-s{margin:14px 0}.zh-s>h2{margin:0 0 8px;font-size:20px;color:#1B2A41;border-bottom:2px solid #E8590C;padding-bottom:4px}.zh-s>h2 a{font-size:13px;color:#E8590C!important;font-weight:700;float:left;text-decoration:none}.zh-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}.zh-c{position:relative;border:1px solid #f2d9bf;background:#FFF4E8;border-radius:12px;padding:10px;font-size:14px;line-height:1.5}.zh-c a.l{font-weight:800;color:#1B2A41!important;text-decoration:none}.zh-c a.l:after{content:"";position:absolute;inset:0}.zh-c small{display:block;color:#666}.zh-n{list-style:none;padding:0;margin:0}.zh-n li{position:relative;border:1px solid #f2d9bf;background:#FFF4E8;border-radius:10px;padding:8px 10px;margin:0 0 6px}.zh-n li a{color:#1B2A41!important;font-weight:700;text-decoration:none}.zh-n li a:after{content:"";position:absolute;inset:0}.zh-n small{display:block;color:#666}.zh-t{width:100%;border-collapse:collapse;font-size:13px}.zh-t th{background:#1B2A41;color:#fff;padding:4px}.zh-t td{border-bottom:1px solid #f2d9bf;padding:4px 6px;white-space:nowrap}.zh-no{background:#FFF4E8;border-radius:10px;padding:10px;color:#555;font-size:14px}.zh-st h3{font-size:15px;margin:10px 0 4px;color:#E8590C}.zh-ng{grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}.zh-nc{display:block;position:relative;border:1px solid #f2d9bf;background:#FFF4E8;border-radius:12px;overflow:hidden;text-decoration:none;color:#1B2A41!important}.zh-nc img{display:block;width:100%;height:120px;object-fit:cover;background:#1B2A41}.zh-nc .tt{display:block;font-weight:800;font-size:14px;line-height:1.5;padding:8px 10px 2px}.zh-nc small{display:block;color:#666;font-size:12px;padding:0 10px 8px}.zh-nc:hover{border-color:#E8590C}</style>'
def NN(x):
    x=re.sub(r'[()\.\s]',' ',x or '')
    x=x.replace('ة','ه').replace('ى','ي').replace('أ','ا').replace('إ','ا').replace('آ','ا')
    return ''.join(re.sub(r'^ال','',w) for w in x.split())
def NK(x):
    x=re.sub(r'\(.*?\)',' ',x or '')
    ws=[w for w in x.replace('.',' ').split() if w not in ('أ','ب','ا','أبيض','ابيض','أسود','اسود','أحمر','احمر','وادي')]
    return NN(' '.join(ws))
ZCSS='<style data-zc="1">.zc{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin:12px 0}.zc .cd{background:#fff;border:1px solid #f2d9bf;border-top:4px solid #E8590C;border-radius:14px;padding:12px 14px;box-shadow:0 3px 10px rgba(27,42,65,.08);min-width:0}.zc .cd h2{margin:0 0 10px;font-size:18px;color:#1B2A41;display:flex;justify-content:space-between;align-items:center;gap:8px}.zc .cd h2 a{font-size:13px;color:#E8590C!important;font-weight:700;text-decoration:none}.zc .tw{overflow-x:auto}.zc .zt{width:100%;border-collapse:collapse;font-size:13px}.zc .zt th{background:#1B2A41;color:#fff;padding:4px}.zc .zt td{border-bottom:1px solid #f2d9bf;padding:4px 5px;text-align:center}.zc .zt td:nth-child(2){text-align:start;font-weight:700}.zc h3.zs{font-size:14px;margin:8px 0 4px;color:#E8590C}.zc .tl2{display:flex;justify-content:space-between;gap:6px;align-items:center;padding:9px 10px;border:1px solid #f2d9bf;border-radius:10px;margin-bottom:8px;background:#FFF4E8;font-weight:800;color:#1B2A41}.zc .tl2 a{color:#1B2A41!important;text-decoration:none}.zc .tl2 span a{font-size:13px;color:#fff!important;background:#E8590C;border-radius:14px;padding:3px 10px;margin-inline-start:4px}.zc .zdy{display:flex;gap:6px;overflow-x:auto;padding:2px 0 8px}.zc .zdy{justify-content:space-between}.zc .zdy button{flex:1 1 0;min-width:48px;border:1px solid #f2d9bf;background:#fff;border-radius:12px;padding:6px 4px;text-align:center;cursor:pointer;font-family:inherit;color:#1B2A41;line-height:1.3}.zc .zdy button small{display:block;font-size:11px;font-weight:700;color:#666}.zc .zdy button b{display:block;font-size:20px}.zc .zdy button.has:after{content:\'\';display:block;width:6px;height:6px;border-radius:50%;background:#E8590C;margin:2px auto 0}.zc .zdy button.on{background:#E8590C;border-color:#E8590C;color:#fff}.zc .zdy button.on small{color:#FFE3D1}.zc .zdy button.on.has:after{background:#fff}.zc .zpn{display:none}.zc .zpn.on{display:block}.zc .mc{display:block!important;width:auto!important;margin:0 0 8px!important}@media(max-width:900px){.zc{grid-template-columns:1fr}}</style>'
ZJS="<script>document.querySelectorAll('.zc .zdy').forEach(function(w){w.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var c=w.closest('.cd');w.querySelectorAll('button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');c.querySelectorAll('.zpn').forEach(function(p){p.classList.toggle('on',p.dataset.d===b.dataset.d)})})})</script>"
def sect(id,title,inner,more=None):
    return '<section class="zh-s" id="%s"><h2>%s%s</h2>%s</section>'%(id,E(title),('<a href="%s">عرض الكل ←</a>'%more) if more else '',inner)
def standings(tid):
    rows=db.execute("""select m.*,ta.name_ar an,tb.name_ar bn,m.group_id g,ta.id an_id,tb.id bn_id from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
      where m.tournament_id=? and m.score_a is not null and m.status!='cancelled'""",(tid,)).fetchall()
    st=defaultdict(lambda:[0,0,0,0])
    for m in rows:
        wa=m['score_a']>m['score_b']; wo=m['is_walkover']
        if wo: wa=(m['score_a']==20 and m['score_b']==0)
        W,L=((m['an'],m['an_id']),(m['bn'],m['bn_id'])) if wa else ((m['bn'],m['bn_id']),(m['an'],m['an_id']))
        st[W][0]+=2; st[W][1]+=1; st[W][3]+=1; st[L][0]+=0 if wo else 1; st[L][2]+=1; st[L][3]+=1
    return sorted(st.items(),key=lambda x:(-x[1][0],-x[1][1]))
def _stl(tnr,n):
    pg=TL.get(R,tnr,n[1])
    return ('<a href="%s">%s</a>'%(pg,E(n[0]))) if pg else E(n[0])
for rid in only:
    fn,zn,verified=ZONES[rid]
    NAME='منطقة %s لكرة السلة'%zn
    T=db.execute("""select t.id,t.name_ar,a.code,a.max_age,a.name_ar age from tournaments t join age_groups a on a.id=t.age_group_id
      where t.region_id=? and t.season_id=1 and t.status='active' order by a.max_age,a.gender desc""",(rid,)).fetchall()
    tids=[t['id'] for t in T]; ph=','.join('?'*len(tids)) or '0'
    nav=[('news','الأخبار'),('champs','البطولات'),('matches','المباريات'),('standings','الترتيب'),('clubs','الأندية'),('courts','الملاعب'),('community','المجتمع'),('stats','الإحصائيات'),('opps','الفرص')]
    _ntf=''
    _nf=R+'/docs/zone-notices.json'
    if os.path.exists(_nf):
        try: _ntf=''.join(json.load(open(_nf,encoding='utf8')).get(str(rid),[]))
        except Exception: _ntf=''
    body='<div dir="rtl" class="ms" style="text-align:right">'+_ntf+CSS+'<style>'+MC.ROWCSS+'</style>'+'<div class="zh-hd"><h1 class="pt">%s</h1><p>موسم 2026/2027 | كل البيانات من قاعدة بيانات الموقع وتتحدث تلقائياً</p></div>'%E(NAME)
    body+='<nav class="zh-nav">'+''.join('<a href="#%s">%s</a>'%x for x in nav)+'</nav>'
    # news (only this zone's matches/leaders)
    nw=[]
    for r in db.execute("select slug,title_ar,published_on,keywords,image from news where status='published' order by published_on desc,rowid desc"):
        sl=r['slug']; ok=False
        _zk='منطقة '+zn  # standing rule (user 2026-12-04): regional news shows in its region group, matched by region name in keywords/title
        if _zk in (r['keywords'] or '') or _zk in (r['title_ar'] or ''): ok=True
        if sl.startswith('match-'):
            x=db.execute("select tournament_id from matches where id=?",(int(sl[6:]),)).fetchone(); ok=ok or bool(x and x[0] in tids)
        elif sl.startswith('leader-t'):
            ok=ok or int(re.match(r'leader-t(\d+)',sl).group(1)) in tids
        if sl in ZONE_NEWS.get(rid,()):
            ok=True
        if sl.startswith('match-') or sl.startswith('preview-'): ok=False  # owner rule: no auto match/preview pages in the news block
        if ok and os.path.exists(R+'/p/news-%s.html'%sl): nw.append(r)
    nw=sorted(nw,key=lambda r:r['slug'].startswith('news-preview') or r['slug'].startswith('preview-'))  # real news before auto previews (stable)
    _rl=''.join('<p><a class="l" href="%s">%s</a></p>'%x for x in ZONE_RES.get(rid,()))
    _mo={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
    def _nc(r):
        im=(r['image'] or '').strip()
        cand=im.rsplit('.',1)[0]+'-og.'+im.rsplit('.',1)[1] if im and '.' in im else ''
        im=cand if (cand and os.path.exists(R+'/img/'+cand)) else im
        th='<img src="../img/%s" alt="%s" loading="lazy">'%(im,E(r['title_ar'])) if (im and os.path.exists(R+'/img/'+im)) else ''
        try:
            _d=datetime.date.fromisoformat(r['published_on']); ds='%d %s %d'%(_d.day,_mo[_d.month],_d.year)
        except Exception: ds=r['published_on'] or ''
        return '<a class="zh-nc" href="news-%s.html">%s<span class="tt">%s</span><small>%s</small></a>'%(r['slug'],th,E(r['title_ar']),ds)
    _n2=sorted(nw,key=lambda r:0 if re.search(r'بنات|ناشئات|سيدات',(r['title_ar'] or '')+' '+(r['keywords'] or '')) else 1)
    _n2=sorted(_n2,key=lambda r:r['published_on'] or '',reverse=True)
    body+=sect('news','أخبار المنطقة','<div class="zh-g zh-ng">'+''.join(_nc(r) for r in _n2[:6])+'</div>' if nw else '<div class="zh-no">لا توجد أخبار للمنطقة حالياً.</div>','news.html').replace('</section>',_rl+'</section>',1)
    # championships
    mx={}; ages=set()
    for t in T:
        code=t['code']; g='بنات' if ('girls' in code or 'women' in code) else 'بنين'
        ag='كبار' if t['max_age']>=99 else 'تحت %d'%t['max_age']; ages.add((t['max_age'],ag))
        mx.setdefault(g,{}).setdefault(ag,[]).append(t)
    cols=[a for _,a in sorted(ages)]
    ch=''
    if T:
        ch='<div class="tw"><table class="zh-t"><tr><th></th>%s</tr>'%''.join('<th>%s</th>'%c for c in cols)
        for g in ('بنين','بنات'):
            if g not in mx: continue
            ch+='<tr><td><b>%s</b></td>'%g
            for c in cols:
                cell=[]
                for t in mx[g].get(c,[]):
                    f=CL.get(R,t['id']) or (('z-kfs-%s.html'%t['code']) if (rid==10 and os.path.exists(R+'/p/z-kfs-%s.html'%t['code'])) else None)
                    cell.append('<a class="l" href="%s" title="%s">عرض</a>'%(f,E(t['name_ar'])) if f else '<span title="%s">-</span>'%E(t['name_ar']))
                ch+='<td style="text-align:center">%s</td>'%(' '.join(cell) or '')
            ch+='</tr>'
        ch+='</table></div>'
    body+=sect('champs','البطولات والمسابقات',ch if ch else '<div class="zh-no">لا توجد بطولات مسجلة.</div>')
    # matches: upcoming + recent results
    def mrows(where,order,lim,fin):
        q=db.execute("""select m.id,m.tournament_id tid,m.stage_id,m.match_date,m.match_time,ta.name_ar an,tb.name_ar bn,v.name_ar vn,m.status,m.score_a,m.score_b,m.is_walkover,a.max_age,m.team_a_id ia,m.team_b_id ib
          from matches m join tournaments t on t.id=m.tournament_id join age_groups a on a.id=t.age_group_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
          where m.tournament_id in (%s) and %s order by %s limit %d"""%(ph,where,order,lim),tids+[]).fetchall()
        out=''
        for r in q:
            sc=None
            if fin: sc=(None,None,False) if r['max_age']<=13 else (r['score_a'],r['score_b'],bool(r['is_walkover']))
            mid=r['id'] if os.path.exists(R+'/p/m-%d.html'%r['id']) else None
            out+=MC.row(MC.label_for(r['tid'],r['stage_id']),r['match_date'],r['match_time'],r['an'] or 'غير محدد',r['bn'] or 'غير محدد',r['vn'],r['status']=='postponed','',sc,mid,False,None,pa=TL.get(R,r['tid'],r['ia']),pb=TL.get(R,r['tid'],r['ib']))
        return out
    up=mrows("m.status in ('scheduled','postponed') and m.match_date>'%s'"%(datetime.date.today()+datetime.timedelta(days=2)).isoformat(),'m.match_date,m.match_time',10,False)
    rs=mrows("m.status='finished' and m.score_a is not null and m.match_date>='%s'"%since,'m.match_date desc,m.id desc',12,True)
    pp=mrows("m.status='postponed' and m.match_date is not null",'m.match_date',6,False)   # a dateless postponed row has nothing to show on a card
    body+=MC.CSS if hasattr(MC,'CSS') else ''
    body+=sect('matches','المباريات',('<h3 class="zh-sub">قادمة لاحقاً</h3>'+up if up else '')+'<h3 class="zh-sub">آخر النتائج</h3>'+(rs or '<div class="zh-no">لا توجد نتائج حديثة.</div>')+('<h3 class="zh-sub">المؤجلة</h3>'+pp if pp else ''),'matches.html')
    _MS={2:'cairo',4:'giza',14:'dakahlia'}
    if rid in _MS: body+='<p class="zh-more" style="margin:8px 0 14px"><a href="minis-%s.html">مباريات براعم منطقة %s (تحت 10 إلى تحت 13)</a></p>'%(_MS[rid],zn)
    # standings
    sh=''
    for t in T:
        if t['max_age']<=13: continue
        f=CL.get(R,t['id']); lst=standings(t['id'])
        if not lst: continue
        if True:
            sh+='<div class="zh-st"><h3>%s</h3><div class="tw"><table class="zh-t"><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فوز</th><th>خسارة</th><th>نقاط</th></tr>%s</table></div>%s</div>'%(E(t['name_ar']),''.join('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td><b>%d</b></td></tr>'%(i+1,_stl(t['id'],n),v[3],v[1],v[2],v[0]) for i,(n,v) in enumerate(lst[:5])),('<a class="l" href="%s">الترتيب الكامل ←</a>'%f) if f else '')
        else:
            sh+='<div class="zh-c"><a class="l" href="%s">%s</a><small>الترتيب الكامل</small></div>'%(f,E(t['name_ar'])) if f else ''
    body+=sect('standings','الترتيب',(sh+('' if verified else '<p class="zh-no">الترتيب محسوب من النتائج المسجلة في الموقع.</p>')) if sh else '<div class="zh-no">لا يوجد ترتيب بعد.</div>')
    if rid==10:  # Kafr El-Sheikh: season harvest + published tables (federation posters)
        _pg={t['code']:'z-kfs-%s.html'%t['code'] for t in T}
        _hl=[('دوري الشباب تحت 20 سنة','البطل مركز التنمية الشبابية بدسوق، والوصيف نادي كفر الشيخ','u20-boys'),
             ('دوري الشباب تحت 18 سنة','البطل نادي كفر الشيخ، والوصيف نادي ميت علوان','u18-boys'),
             ('دوري الأولاد تحت 16 سنة','البطل مركز التنمية الشبابية بدسوق، والوصيف نادي كفر الشيخ','u16-boys'),
             ('دوري الأولاد تحت 14 سنة','البطل مركز التنمية الشبابية بدسوق، والوصيف نادي كفر الشيخ','u14-boys')]
        _li=''
        for _t,_h,_c in _hl:
            _f=_pg.get(_c)
            _li+='<li><b>%s:</b> %s — %s</li>'%(E(_t),E(_h),('<a href="%s">جدول الترتيب</a>'%_f) if (_f and os.path.exists(R+'/p/'+_f)) else '<span style="color:#666">جدول الترتيب لم يصل بعد</span>')
        body+=sect('harvest','حصاد الموسم 2026/2027','<p>نتائج دوريات منطقة كفرالشيخ لموسم 2026/2027 كما أعلنها الاتحاد:</p><ul style="line-height:2;font-size:15px">'+_li+'</ul>')
        _pt=''
        for t in sorted(T,key=lambda x:(-x['max_age'],x['code'])):
            if not db.execute('select 1 from imported_standings where tournament_id=? limit 1',(t['id'],)).fetchone(): continue
            _nm=t['name_ar'].replace('منطقة كفرالشيخ ','').strip()
            _pt+='<li><a href="z-kfs-%s.html">%s</a></li>'%(t['code'],E(_nm))
        if _pt: body+=sect('published','جداول الترتيب المنشورة','<ul style="line-height:2;font-size:15px">'+_pt+'</ul>')
    # ---- 3-column mini homepage (same design as the main homepage) ----
    WDN=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']; MON=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
    t0=datetime.date.today(); tabs=''; panes=''; anym=False
    _has=[k for k in range(-2,3) if db.execute("select 1 from matches where tournament_id in (%s) and match_date=? and status!='cancelled' limit 1"%ph,tids+[(t0+datetime.timedelta(days=k)).isoformat()]).fetchone()]
    ON=0 if 0 in _has else (min(_has,key=lambda k:(abs(k),k)) if _has else 0)
    for k in range(-2,3):
        d=t0+datetime.timedelta(days=k); ds=d.isoformat()
        q=db.execute("""select m.id,m.tournament_id tid,m.stage_id,m.match_time,ta.name_ar an,tb.name_ar bn,v.name_ar vn,m.status,m.score_a,m.score_b,m.is_walkover,a.max_age,m.team_a_id ia,m.team_b_id ib
          from matches m join tournaments t on t.id=m.tournament_id join age_groups a on a.id=t.age_group_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
          where m.tournament_id in (%s) and m.match_date=? and m.status!='cancelled' order by m.match_time,m.id"""%ph,tids+[ds]).fetchall()
        cds=''
        for r in q[:5]:
            fin=r['status']=='finished' and r['score_a'] is not None
            sc=((None,None,False) if r['max_age']<=13 else (r['score_a'],r['score_b'],bool(r['is_walkover']))) if fin else None
            mid=r['id'] if os.path.exists(R+'/p/m-%d.html'%r['id']) else None
            cds+=MC.row(MC.label_for(r['tid'],r['stage_id']),ds,r['match_time'],r['an'] or 'غير محدد',r['bn'] or 'غير محدد',r['vn'],r['status']=='postponed','',sc,mid,False,None,pa=TL.get(R,r['tid'],r['ia']),pb=TL.get(R,r['tid'],r['ib']))
        if len(q)>5: cds+='<a class="mp" style="color:#E8590C;font-weight:700" href="matches.html?d=%s#ms-top">باقي مباريات اليوم (%d) في صفحة المباريات ←</a>'%(ds,len(q)-5)
        if q: anym=True
        lab='اليوم' if k==0 else ('الغد' if k==1 else ('أمس' if k==-1 else WDN[d.weekday()]))
        tabs+='<button type="button" class="%s%s" data-d="%s"><small>%s</small><b>%d</b><small>%s</small></button>'%('on ' if k==ON else '','has' if q else '',ds,lab,d.day,MON[d.month-1])
        panes+='<div class="zpn%s" data-d="%s">%s</div>'%(' on' if k==ON else '',ds,cds or '<div class="zh-no">لا توجد مباريات في هذا اليوم.</div>')
    colM='<div class="cd"><h2>المباريات<a href="matches.html">عرض الكل</a></h2><div class="zdy">%s</div>%s</div>'%(tabs,panes) if anym else ''
    # 4 championships (those with most matches)
    cnt={t['id']:db.execute("select count(*) from matches where tournament_id=? and status!='cancelled'",(t['id'],)).fetchone()[0] for t in T}
    top=[t for t in sorted(T,key=lambda t:-cnt[t['id']]) if cnt[t['id']]>0][:4]
    chc=''
    for t in top:
        f=CL.get(R,t['id'])
        if not f: continue
        chc+='<div class="tl2"><a href="%s">%s</a><span><a href="%s">عرض</a></span></div>'%(f,E(t['name_ar']),f)
    colC='<div class="cd"><h2>البطولات<a href="#champs">كل البطولات</a></h2>%s</div>'%chc if chc else ''
    # 2 standings (U14+ only, from recorded results)
    stc=''; n2=0
    for t in sorted(T,key=lambda t:-cnt[t['id']]):
        if t['max_age']<=13 or n2>=2: continue
        lst=standings(t['id'])[:6]
        if not lst: continue
        n2+=1
        stc+='<h3 class="zs">%s</h3><div class="tw"><table class="zt"><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فوز</th><th>خسارة</th><th>نقاط</th></tr>%s</table></div>'%(E(t['name_ar']),''.join('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>'%(i+1,_stl(t['id'],n),v[3],v[1] if False else v[3]-v[2],v[2],v[0]) for i,(n,v) in enumerate(lst)))
    _lu=datetime.date.today().strftime('%d/%m/%Y')
    colS='<div class="cd"><h2>الترتيب<a href="#standings">الترتيب الكامل</a></h2><p class="lu" style="font-size:13px;color:#555;margin:4px 0 10px">آخر تحديث: %s</p>%s%s</div>'%(_lu,stc,'' if verified else '<p class="zh-no" style="font-size:12px">محسوب من النتائج المسجلة في الموقع.</p>') if stc else ''
    cols=colM+colC+colS
    if cols: body=body.replace('</nav>','</nav>'+ZCSS+'<div class="zc">'+cols+'</div>'+ZJS,1)
    # clubs: teams of this zone with team pages
    cl={}; ALIAS={}
    for r in db.execute("select t.id tid,t.name_ar,c.name_ar cn,c.master_club_code mc,c.id cid from teams t join clubs c on c.id=t.club_id join tournament_teams tt on tt.team_id=t.id where tt.tournament_id in (%s) group by t.id"%ph,tids).fetchall():
        nn=NK(r['cn']); key=ALIAS.get(nn) or ALIAS.get(r['mc'] or '#') or nn
        ALIAS[nn]=key
        if r['mc']: ALIAS[r['mc']]=key
        nm=re.sub(r'\s*\(.*?\)\s*$','',r['cn']).strip() or r['cn']
        nm=' '.join(w for w in nm.split() if w not in ('أ','ب'))
        d=cl.setdefault(key,{'nm':nm,'tids':[]}); d['tids'].append(r['tid']) if r['tid'] not in d['tids'] else None
        if r['cn']<d['nm'] and not r['mc']: pass
    if rid==15:  # zone without tournaments yet: clubs assigned to the zone in the DB
        for r in db.execute("select id,name_ar,master_club_code mc from clubs where region_id=15").fetchall():
            nn=NK(r['name_ar']); d=cl.setdefault(nn,{'nm':r['name_ar'],'tids':[]})
            for t in db.execute("select id from teams where club_id=?",(r['id'],)):
                if t[0] not in d['tids']: d['tids'].append(t[0])
    cc=''
    for key,d in sorted(cl.items(),key=lambda kv:NN(kv[1]['nm'])):
        href=None
        for tid in sorted(d['tids']):
            sl=db.execute("select page_slug from team_page_link where team_id=? and lang='ar' limit 1",(tid,)).fetchone()
            if sl and sl[0] and os.path.exists(R+'/p/'+sl[0]): href=sl[0]; break
        cc+='<div class="zh-c"><a class="l" href="%s">%s</a><small>%d فريق</small></div>'%(href or 'clubs.html',E(d['nm']),len(d['tids']))
    body+=sect('clubs','الأندية المشاركة','<div class="zh-g">%s</div>'%cc if cc else '<div class="zh-no">لا توجد أندية.</div>','clubs.html')
    # courts
    seenv={}
    for v in db.execute("select id,name_ar,map_url from venues where region_id=? order by id",(rid,)):
        if 'لاحقا' in v['name_ar'] or 'لاحقاً' in v['name_ar']: continue
        k=NK(re.sub(r'\s*-\s*ملعب.*$','',v['name_ar']))
        ok=os.path.exists(R+'/p/v-%d.html'%v['id'])
        if k not in seenv or (ok and not seenv[k][2]): seenv[k]=(v['id'],re.sub(r'\s*-\s*ملعب.*$','',v['name_ar']),ok,v['map_url'] or (seenv.get(k) or (0,0,0,None))[3])
    items=[]
    for k,(vid,nm,ok,mu) in sorted(seenv.items(),key=lambda kv:kv[1][1]):
        items.append('<div class="zh-c"><a class="l" href="%s">%s</a>%s</div>'%(('v-%d.html'%vid) if ok else 'match-venues.html',E(nm),('<small><a href="%s" rel="noopener">📍 الخريطة</a></small>'%E(mu)) if mu else ''))
    vc=''.join(items[:12])
    if len(items)>12: vc+='</div><details><summary class="zh-c" style="cursor:pointer;font-weight:800">عرض كل الملاعب (%d)</summary><div class="zh-g">%s</div></details><div>'%(len(items),''.join(items[12:]))
    body+=sect('courts','الملاعب والأكاديميات','<div class="zh-g">%s</div>'%vc if vc else '<div class="zh-no">لا توجد ملاعب مسجلة للمنطقة بعد.</div>','match-venues.html')
    # community / stats / opps: only what the data supports
    nco=db.execute("select count(*) from coaches where region_id=?",(rid,)).fetchone()[0]
    if nco: body+=sect('community','المجتمع','<div class="zh-c"><a class="l" href="coaches.html">المدربون (%d)</a></div>'%nco)
    nm=db.execute("select count(*) from matches where tournament_id in (%s) and score_a is not null and status='finished'"%ph,tids).fetchone()[0]
    if nm or T: body+=sect('stats','الإحصائيات','<div class="zh-g"><div class="zh-c"><b>%d</b><small>مباراة منتهية</small></div><div class="zh-c"><b>%d</b><small>بطولة</small></div></div>'%(nm,len(T)))
    if rid==15 and T:
        body+=sect('rules','نظام البطولات','<div class="zh-c" style="line-height:1.9">دوري من دورين (ذهاب وإياب) بين فرق كل بطولة، وتطبق قوانين الاتحاد المصري لكرة السلة. الترتيب بعدد النقاط التي يحصل عليها كل فريق في الدورين، وعند التعادل في النقاط تقام مباراة فاصلة لتحديد المركز الأول. الفريق المنسحب هو من يعتذر عن مباراتين. صاحب المركز الأول يصعد إلى نهائيات بطولة الجمهورية.<small>المصدر: وثائق منطقة السويس والإسماعيلية الرسمية (الاتحاد المصري لكرة السلة) للموسم 2026/2027. الجداول المنشورة هنا هي المواعيد الرسمية، والنتائج تضاف بعد اعتمادها.</small></div>')
    # preserve links of the old hub page (no lost content): old internal links not already in the new page
    oldp='/tmp/central/old_hubs/'+fn; old=open(oldp,encoding='utf8').read() if os.path.exists(oldp) else ''
    mo=''; seen=set(re.findall(r'href="([^"#]+)"',body))
    srcs=[old]+[open(R+'/p/'+x,encoding='utf8').read() for x in EXTRA.get(rid,[]) if os.path.exists(R+'/p/'+x) and not x.startswith('..')]
    for x in EXTRA.get(rid,[]):
        if x not in seen: mo+='<div class="zh-c"><a class="l" href="%s">%s</a></div>'%(x,'الموقع الأصلي للإسكندرية' if x.startswith('..') else E({'cairo.html':'صفحة القاهرة القديمة','club-suez-select.html':'نادي منتخب السويس','t-suez-select.html':'منتخب السويس'}.get(x,x.replace('.html',''))))
    for src in srcs[:1]:
        a0=src.find('<div dir="rtl"'); e0=src.rfind('</ol></div>'); e0=e0 if e0>0 else src.find('</article>')
        for h,t in re.findall(r'<a [^>]*?href="([^"#:]+\.html)"[^>]*>([^<]{3,60})</a>',src[a0:e0] if a0>0 and e0>a0 else ''):
            if h in seen or h.startswith('news-') or h in('regions.html',fn): continue
            seen.add(h); mo+='<div class="zh-c"><a class="l" href="%s">%s</a></div>'%(h,E(t.strip()))
    if mo: body+=sect('more','صفحات أخرى في المنطقة','<div class="zh-g">%s</div>'%mo)
    # hide empty sections and their nav chips
    def _keep(m):
        t=m.group(0)
        return '' if 'zh-no' in t and not re.search(r'<a class="l"|<li>|<table|<div class="zh-c"',t) else t
    body=re.sub(r'<section class="zh-s".*?</section>',_keep,body,flags=re.S)
    ids=set(re.findall(r'<section class="zh-s" id="([^"]+)"',body))
    body=re.sub(r'<a href="#(\w+)">[^<]*</a>',lambda m:m.group(0) if m.group(1) in ids else '',body)
    if mo: body=body.replace('</nav>','<a href="#more">صفحات أخرى</a></nav>',1)
    body+='<p><a href="regions.html">← كل مناطق كرة السلة</a></p></div>'
    s=SHELL; a=s.find('<div dir="rtl" style="text-align:right">'); e=s.rfind('</ol></div>')+len('</ol></div>')
    assert a>0 and e>a
    out=s[:a]+body+s[e:]
    out=out.replace('z-kfs.html',fn).replace('منطقة كفرالشيخ لكرة السلة',NAME).replace('منطقة كفرالشيخ','منطقة '+zn).replace('كفرالشيخ',zn)
    out=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+E('%s: الأخبار والبطولات والمباريات والترتيب والأندية والملاعب، موسم 2026/2027.'%NAME),out,count=1)
    # the shell is cloned from z-kfs.html, so title/og/twitter/h1 carried «منطقة كفر الشيخ» (owner 22 Dec 2026)
    _t=E('منطقة '+zn+' | Egy Basketball')
    out=re.sub(r'<title>.*?</title>','<title>%s</title>'%_t,out,count=1)
    out=re.sub(r'(property="og:title" content=")[^"]*(")',lambda m:m.group(1)+_t+m.group(2),out,count=1)
    out=re.sub(r'(name="twitter:title" content=")[^"]*(")',lambda m:m.group(1)+_t+m.group(2),out,count=1)
    out=re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)",lambda m:m.group(1)+E('منطقة '+zn)+m.group(2),out,count=1)
    out=re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\n?','',out)
    open(R+'/p/'+fn,'w',encoding='utf8').write(out)
    print('zone home',fn,len(T),'champs',len(nw),'news',nm,'matches')

_rp=R+'/p/regions.html'
if os.path.exists(_rp) and 15 in only:
    _s=open(_rp,encoding='utf8').read()
    if 'z-suez-ismailia' not in _s:
        _s=_s.replace("<a href='z-portsaid.html'>بورسعيد</a>","<a href='z-portsaid.html'>بورسعيد</a><a href='z-suez-ismailia.html'>السويس والإسماعيلية</a>",1)
        _s=_s.replace('<h2><a class="tl" href="z-portsaid.html">','<h2><a class="tl" href="z-suez-ismailia.html">منطقة السويس والإسماعيلية</a></h2><h2><a class="tl" href="z-portsaid.html">',1)
        open(_rp,'w',encoding='utf8').write(_s)
