# -*- coding: utf-8 -*-
"""Zone hub pages for Gharbia, Assiut, Qena/Luxor/Red Sea: built from the central DB.
Clones the z-kfs shell exactly like gen_dakahlia.py. Idempotent. Run: gen_zone_hubs.py ROOT"""
import sqlite3,sys,re,html,datetime,importlib.util,os
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
MC=ld('match_card'); MC.load_coaches(); MC.load_stages()
CL=ld('comp_link')
TL=ld('team_link')
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db')
import glob as _g, os as _o2
CLUBPG={}
for _f in _g.glob(R+'/p/club-*.html'):
    try: _s=_o2.path.basename(_f); _t=open(_f,encoding='utf8').read()
    except Exception: continue
    _m=re.search(r'<h1[^>]*>(.*?)</h1>',_t,re.S)
    if _m:
        _nm=re.sub(r'<[^>]+>','',_m.group(1)).strip()
        if _nm: CLUBPG.setdefault(_nm,_s)
today=datetime.date.today().isoformat()
ZONES=[
    (9,'الغربية','z-gharbia.html','GH'),
    (11,'أسيوط','z-assiut.html','ASY'),
    (12,'قنا والأقصر والبحر الأحمر','z-qlr.html','QLR'),
]
shell=open(R+'/p/z-kfs.html',encoding='utf8').read()
a=shell.find('<div dir="rtl" style="text-align:right">'); e=shell.rfind('</ol></div>')+len('</ol></div>')
assert a>0 and e>a
for rid,zn,fn_out,marker in ZONES:
    NAME='منطقة %s لكرة السلة'%zn
    T=db.execute("""select t.id,a.code,a.name_ar from tournaments t join age_groups g on g.id=t.age_group_id
      join age_groups a on a.id=t.age_group_id where t.region_id=? and t.season_id=1 and t.status='active'
      order by a.max_age,a.gender desc""",(rid,)).fetchall()
    body='<div dir="rtl" style="text-align:right"><h2 class="pt">%s</h2>'%E(NAME)
    body+='<p>صفحة منطقة %s في كرة السلة: المسابقات والمباريات القادمة والأندية والملاعب، موسم 2026/2027. تتحدث الصفحة تلقائياً من قاعدة بيانات الموقع.</p>'%E(zn)
    chips=[]
    for tid,code,n in T:
        f=CL.get(R,tid)
        chips.append('<a class="chip" href="%s">%s</a>'%(f,E(n)) if f else '<span class="chip">%s</span>'%E(n))
    body+='<h3>المسابقات</h3><p>'+''.join(chips)+'</p>'
    body+='<p style="font-size:13px;color:#555">مباريات الفئات تحت 13 سنة وأصغر تُنشر مواعيد فقط، بدون نتائج أو ترتيب.</p>'
    rows=db.execute("""select m.id,m.tournament_id,m.stage_id,m.match_date,m.match_time,ta.name_ar,tb.name_ar,v.name_ar,m.status
      ,m.team_a_id,m.team_b_id
      from matches m join tournaments t on t.id=m.tournament_id left join teams ta on ta.id=m.team_a_id
      left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
      where t.region_id=? and m.status='scheduled' and m.match_date>=? order by m.match_date,m.match_time,m.id limit 12""",(rid,today)).fetchall()
    body+='<h3>المباريات القادمة</h3>'+MC.CSS
    if rows:
        for mid,tid,sid,d,tm,ta_,tb_,v,st,ia,ib in rows:
            body+=MC.card(MC.label_for(tid,sid),d,tm,ta_ or 'غير محدد',TL.get(R,tid,ia),tb_ or 'غير محدد',TL.get(R,tid,ib),v or None,None,False,pref='',href=None,score=None,mid=None,tids=None)
    else: body+='<p>لا توجد مباريات قادمة مجدولة حالياً.</p>'
    cl=db.execute("""select distinct c.name_ar from clubs c join teams t on t.club_id=c.id
      join tournament_teams tt on tt.team_id=t.id join tournaments tr on tr.id=tt.tournament_id
      where tr.region_id=? order by 1""",(rid,)).fetchall()
    if cl: body+='<h3>الأندية المشاركة</h3><ul>'+''.join(('<li><a href=%s>%s</a></li>'%(CLUBPG[x[0]],E(x[0]))) if x[0] in CLUBPG else ('<li>%s</li>'%E(x[0])) for x in cl)+'</ul>'
    vn=db.execute("select name_ar from venues where region_id=? order by name_ar",(rid,)).fetchall()
    if vn: body+='<h3>الملاعب</h3><ul>'+''.join('<li>%s</li>'%E(x[0]) for x in vn)+'</ul>'
    body+='<p><a href="regions.html">← كل مناطق كرة السلة</a></p></div>'
    out=shell[:a]+body+shell[e:]
    out=out.replace('z-kfs.html',fn_out).replace('منطقة كفرالشيخ لكرة السلة',NAME).replace('منطقة كفرالشيخ',NAME).replace('كفرالشيخ',zn)
    out=re.sub(r'(name="description" content=")[^"]*',
        lambda m:m.group(1)+E('منطقة %s لكرة السلة: المسابقات والمباريات القادمة والأندية والملاعب، موسم 2026/2027.'%zn),out,count=1)
    out=re.sub(r'<link rel="alternate" hreflang="en"[^>]*>\n?','',out)
    open(R+'/p/'+fn_out,'w',encoding='utf8').write(out)
    # regions.html: link the zone heading to the hub (idempotent)
    rp=R+'/p/regions.html'; r=open(rp,encoding='utf8').read()
    if marker=='GH':
        r=re.sub(r'<!--GH-->.*?<!--/GH-->','',r,flags=re.S)
        blk='<!--GH--><h2><a class="tl" href="%s">%s</a></h2><p>%s</p><!--/GH-->'%(fn_out,E('منطقة '+zn),
            ' | '.join('<a class="tl" href="%s">%s</a>'%(CL.get(R,tid),E(n)) for tid,_,n in T if CL.get(R,tid)))
        k=r.find('<!--/DK-->'); assert k>0
        r=r[:k+len('<!--/DK-->')]+blk+r[k+len('<!--/DK-->'):]
    else:
        old='<!--%s--><h2>منطقة %s</h2>'%(marker,zn)
        new='<!--%s--><h2><a class="tl" href="%s">منطقة %s</a></h2>'%(marker,fn_out,zn)
        if old in r: r=r.replace(old,new)
    open(rp,'w',encoding='utf8').write(r)
    print('hub ok:',fn_out,len(rows),'upcoming')
