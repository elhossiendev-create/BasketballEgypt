# -*- coding: utf-8 -*-
# Published clubs directory: renders /tmp/gm/p/clubs.html from the DB (owner approved 2026-12-01). Hooked in daily.sh (replaces clubs_zones.py). Usage: clubs_dir.py [ROOT]
import sys
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
import sqlite3,re,html,collections,en_names
E_=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
RN={r[0]:r[1] for r in db.execute("select id,name_ar from regions")}
def NK(x):
    x=en_names.N(x); x=re.sub(r'\(.*?\)','',x); x=re.sub(r'\b(ا|ب|1|2)$','',x.strip()); x=re.sub(r'\bال','',x); return re.sub(r'\s+',' ',x).strip()
NAT={r[0] for r in db.execute("""select distinct cl.id from clubs cl join teams t on t.club_id=cl.id
      join tournament_teams tt on tt.team_id=t.id join tournaments tn on tn.id=tt.tournament_id
      where cl.region_id is null and tn.region_id=16""")}
clubs=db.execute("select * from clubs").fetchall()
G=collections.OrderedDict()
for c in clubs:
    k=c['master_club_code'] or NK(c['name_ar'])
    g=G.setdefault(k,{'name':c['name_ar'],'ids':[],'reg':collections.Counter()})
    g['ids'].append(c['id']); 
    if c['region_id']: g['reg'][c['region_id']]+=1
    if len(c['name_ar'])<len(g['name']) and '(' not in c['name_ar']: g['name']=c['name_ar']
for g in G.values():
    g['name']=re.sub(r'\s*\(.*?\)','',g['name']).strip()
    g['zone']=g['reg'].most_common(1)[0][0] if g['reg'] else None
    q=db.execute("select count(distinct t.id) from teams t where t.club_id in (%s)"%','.join('?'*len(g['ids'])),g['ids']).fetchone()[0]
    g['teams']=q
    rows=db.execute("""select distinct tn.name_ar tname,a.code,a.max_age from teams t join tournament_teams tt on tt.team_id=t.id join tournaments tn on tn.id=tt.tournament_id join age_groups a on a.id=tn.age_group_id
      where t.club_id in (%s) and tn.season_id=1"""%','.join('?'*len(g['ids'])),g['ids']).fetchall()
    g['ty']=set(); g['sex']=set(); g['nat']=bool(db.execute("select 1 from teams t join tournament_teams tt on tt.team_id=t.id join tournaments tn on tn.id=tt.tournament_id where t.club_id in (%s) and tn.region_id=8 limit 1"%','.join('?'*len(g['ids'])),g['ids']).fetchone())
    for r in rows:
        n=r['tname']
        if 'الممتاز ب' in n: g['ty'].add('الممتاز ب')
        elif 'الممتاز' in n: g['ty'].add('الممتاز')
        if 'الدرجة الأولى' in n: g['ty'].add('الدرجة الأولى')
        if r['max_age']<99: g['ty'].add('مراحل سنية')
        g['sex'].add('بنات' if ('girls' in r['code'] or 'women' in r['code']) else 'بنين')
for g in G.values():
    q=','.join('?'*len(g['ids']))
    import json as _j
    try: _SM={int(k):v for k,v in _j.load(open('/tmp/central/club_slug_map.json')).items()}
    except Exception: _SM={}
    g['href']=''
    for cid in g['ids']:
        if cid in _SM: g['href']=_SM[cid]; break
    if not g['href']:
        for cid in g['ids']:
            if 'club-c%d.html'%cid in set(__import__('os').listdir(ROOT+'/p')): g['href']='club-c%d.html'%cid; break
L=[g for g in G.values() if not (set(g['ids']) & NAT)]
NATS=sorted([g for g in G.values() if set(g['ids']) & NAT],key=lambda g:g['name'])
L=sorted(L,key=lambda g:g['name'])
nteam=db.execute("select count(*) from teams").fetchone()[0]
zones=collections.Counter(g['zone'] for g in L if g['zone'] and g['zone'] not in (8,13))
nz=len([z for z in zones])
def letter(n):
    n=re.sub(r'^(ال|أ|إ|ا)',lambda m:'ا' if m.group(1) in('أ','إ','ا') else '',n) if False else n
    n=n.replace('ال','',1) if n.startswith('ال') else n
    ch=n[:1]; return 'ا' if ch in 'أإآ' else ch
def card(g):
    z=RN.get(g['zone'],'غير محدد') if g['zone'] and g['zone']!=8 else 'غير محدد'
    return '<a class="cc"%s data-z="%s" data-t="%s" data-s="%s" data-l="%s" data-n="%s"><b>%s</b><small>%s</small><small>%d فريق</small></a>'%((' href="%s"'%g['href']) if g['href'] else '',g['zone'] or 0,'|'.join(sorted(g['ty'])),'|'.join(sorted(g['sex'])),letter(g['name']),E_(g['name']),E_(g['name']),E_(z),g['teams'])
CSS='''<style>.cp{max-width:1100px;margin:0 auto;font-family:inherit;direction:rtl;text-align:right}.cp *{box-sizing:border-box}.cp .hero{background:linear-gradient(135deg,#1B2A41,#2d4466);color:#fff;border-radius:16px;padding:24px 18px;text-align:center}.cp .hero h1{margin:0 0 6px;font-size:28px;color:#fff}.cp .hero p{margin:0 0 14px;color:#FFE3D1}.cp .sb{width:100%;max-width:520px;padding:12px 14px;border-radius:12px;border:0;font-size:16px;font-family:inherit}.cp .st{display:flex;gap:10px;justify-content:center;margin-top:14px}.cp .st div{background:rgba(255,255,255,.12);border-radius:12px;padding:8px 18px;min-width:92px}.cp .st b{display:block;font-size:24px}.cp h2{font-size:20px;color:#1B2A41;border-bottom:2px solid #E8590C;padding-bottom:4px;margin:20px 0 10px}.cp .zg,.cp .cg{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px}.cp .zc,.cp .cc{display:block;border:1px solid #f2d9bf;background:#FFF4E8;border-radius:12px;padding:10px;text-decoration:none;color:#1B2A41!important;line-height:1.5}.cp .zc b,.cp .cc b{display:block;font-size:15px}.cp small{display:block;color:#666;font-size:12px}.cp .lt{display:flex;flex-wrap:wrap;gap:6px}.cp .lt button,.cp .ft button,.cp select{border:1px solid #E8590C;background:#fff;color:#1B2A41;border-radius:16px;padding:5px 12px;font-family:inherit;font-weight:700;cursor:pointer}.cp .lt button.on,.cp .ft button.on{background:#E8590C;color:#fff}.cp .ft{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.cp .cc.h{display:none}.cp .mt{background:#FFF4E8;border-radius:10px;padding:8px 12px;margin:10px 0;font-size:13px;color:#555}</style>'''
JS='''<script>(function(){var f={z:'',t:'',s:'',l:'',q:''};function norm(x){return x.replace(/[أإآ]/g,'ا').replace(/ة/g,'ه')}function run(){var n=0;document.querySelectorAll('.cp .cc').forEach(function(c){var ok=(!f.z||c.dataset.z===f.z)&&(!f.t||(c.dataset.t||'').split('|').indexOf(f.t)>-1)&&(!f.s||(c.dataset.s||'').split('|').indexOf(f.s)>-1)&&(!f.l||c.dataset.l===f.l)&&(!f.q||norm(c.dataset.n).indexOf(norm(f.q))>-1);c.classList.toggle('h',!ok);if(ok)n++});document.getElementById('cnt').textContent=n}
document.querySelectorAll('.cp [data-f]').forEach(function(e){e.addEventListener(e.tagName==='SELECT'?'change':'click',function(){var k=e.dataset.f,v=e.tagName==='SELECT'?e.value:(e.classList.contains('on')?'':e.dataset.v);if(e.tagName!=='SELECT'){document.querySelectorAll('.cp [data-f="'+k+'"]').forEach(function(x){x.classList.remove('on')});if(v)e.classList.add('on')}f[k]=v;run()})});
document.querySelectorAll('.cp [data-zc]').forEach(function(a){a.addEventListener('click',function(){f.z=a.dataset.zc;var sel=document.querySelector('.cp select[data-f=z]');if(sel)sel.value=f.z;run()})});
document.getElementById('sb').addEventListener('input',function(){f.q=this.value.trim();run()})})()</script>'''
nat=[g for g in L if g['nat']]
zonecards=''.join('<a class="zc" href="#all" data-zc="%d"><b>%s</b><small>%d نادي</small></a>'%(z,E_(RN[z]),n) for z,n in sorted(zones.items(),key=lambda x:-x[1]) if z in RN)
letters=sorted({letter(g['name']) for g in L})
body='<div class="cp">'+CSS+'<div class="hero"><h1>دليل أندية كرة السلة المصرية</h1><p>اكتشف الأندية والفرق والبطولات في جميع أنحاء مصر</p><input id="sb" class="sb" type="search" placeholder="ابحث عن نادي..."><div class="st"><div><b>%d</b>الأندية</div><div><b>%d</b>الفرق</div><div><b>%d</b>المناطق</div></div></div>'%(len(L),nteam,nz)
body+=''.join('<span id="cz-%d"></span>'%i for i in range(5))+'<h2>الأندية حسب المنطقة</h2><div class="zg">%s</div>'%zonecards
if nat: body+='<span id="cz-5"></span><h2>أندية الدوريات الوطنية</h2><div class="cg">%s</div>'%''.join(card(g) for g in nat)
nr=[g for g in L if not g['zone']]
if nr: body+='<h2 id="nozone">من غير منطقة</h2><p class="mt">أندية عندنا باسمها وفرقها بس من غير منطقة مسجلة لحد الآن، وبنضيف منطقتها أول ما نتأكد منها.</p><div class="cg">%s</div>'%''.join(card(g) for g in nr)
if NATS: body+='<h2 id="nats">منتخبات</h2><p class="mt">منتخبات وطنية مشاركة في البطولات الدولية، مش أندية.</p><div class="cg">%s</div>'%''.join(
    '<a class="cc" href="club-c%d.html"><b>%s</b><small>منتخب وطني</small></a>'%(g['ids'][0],E_('منتخب '+g['name'])) for g in NATS)
body+='<h2 id="all">كل الأندية (<span id="cnt">%d</span>)</h2><div class="ft"><select data-f="z"><option value="">كل المناطق</option>%s</select><select data-f="t"><option value="">كل أنواع المشاركة</option>%s</select><button data-f="s" data-v="بنين">بنين</button><button data-f="s" data-v="بنات">بنات</button></div>'%(len(L),''.join('<option value="%d">%s</option>'%(z,E_(RN[z])) for z in sorted(zones) if z in RN),''.join('<option>%s</option>'%t for t in ('الممتاز','الممتاز ب','الدرجة الأولى','مراحل سنية')))
body+='<div class="lt" style="margin:10px 0">%s</div><div class="cg">%s</div>'%(''.join('<button data-f="l" data-v="%s">%s</button>'%(l,l) for l in letters),''.join(card(g) for g in L))
body+='<p class="mt">الأرقام من قاعدة بيانات الموقع وتتحدث تلقائياً، ولا توجد شعارات لأن الشعارات غير مسجلة. الضغط على النادي يفتح صفحة النادي.</p></div>'+JS
s=open('/tmp/central/z_shell.html',encoding='utf8').read()
a=s.find('<div dir="rtl" style="text-align:right">'); e=s.rfind('</ol></div>')+len('</ol></div>')
out=s[:a]+body+s[e:]
out=re.sub(r'<title>[^<]*','<title>دليل أندية كرة السلة المصرية | Egy Basketball',out,count=1)
out=re.sub(r'<link rel="alternate" hreflang="(ar-EG|x-default)" href="[^"]*">',lambda m:'<link rel="alternate" hreflang="%s" href="https://egybasketball.com/p/clubs.html">'%m.group(1),out)
if 'hreflang="en"' not in out: out=out.replace('</head>','<link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/en-clubs.html">\n</head>',1)
out=re.sub(r'<link[^>]*rel="canonical"[^>]*>','<link rel="canonical" href="https://egybasketball.com/p/clubs.html">',out,count=1)
DESC='دليل أندية كرة السلة المصرية: كل الأندية والفرق والمناطق والبطولات في مصر، مع صفحة لكل نادي فيها فرقه ونتائجه وملاعبه.'
out=re.sub(r'<meta[^>]*name="description"[^>]*>','<meta name="description" content="%s">'%DESC,out,count=1)
if 'name="description"' not in out: out=out.replace('</head>','<meta name="description" content="%s">\n</head>'%DESC,1)
out=re.sub(r'<meta[^>]*property="og:description"[^>]*>','<meta property="og:description" content="%s">'%DESC,out,count=1)
out=re.sub(r'<meta[^>]*name="twitter:description"[^>]*>','<meta name="twitter:description" content="%s">'%DESC,out,count=1)
out=re.sub(r'<meta[^>]*property="og:title"[^>]*>','<meta property="og:title" content="دليل أندية كرة السلة المصرية | Egy Basketball">',out,count=1)
out=re.sub(r'<meta[^>]*name="twitter:title"[^>]*>','<meta name="twitter:title" content="دليل أندية كرة السلة المصرية">',out,count=1)
open(ROOT+'/p/clubs.html','w',encoding='utf8').write(out)
print(len(L),nteam,nz,len(nat),len(letters))
