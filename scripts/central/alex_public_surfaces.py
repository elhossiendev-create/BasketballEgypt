# -*- coding: utf-8 -*-
"""Put Alexandria on the same public surfaces as every other region: a results section on
p/results.html and a standings section on p/standings.html (both from the DB, nothing recomputed),
plus the links to them on p/z-alexandria.html. Marker blocks, idempotent. Usage: alex_public_surfaces.py ROOT"""
import sqlite3, sys, re, html, importlib.util
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
E=html.escape
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
TL=ld('team_link'); CL=ld('comp_link')
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
TH='border:1px solid #bbb;padding:4px;background:#eee'; TD='border:1px solid #bbb;padding:4px'
def tlink(tid,tmid,name):
    sl=TL.get(ROOT,tid,tmid)
    return '<a class="tl" href="%s">%s</a>'%(sl,E(name)) if sl else E(name)
def sc(a,b): return '<span dir="rtl" style="unicode-bidi:isolate">\u2066%d - %d\u2069</span>'%(a,b)
comps=db.execute("""select t.id,t.name_ar,a.max_age,a.gender from tournaments t join age_groups a on a.id=t.age_group_id
                    where t.region_id=3 and t.status='active' order by a.max_age, a.gender desc, t.id""").fetchall()
# ---- results block
out=['<!--ALXPUB-R--><h2 id="d-alexandria" style="color:#1B2A41;margin:22px 0 6px">الإسكندرية: النتائج</h2>',
     '<p style="font-size:14px;color:#555">نتائج مسابقات منطقة الإسكندرية موسم 2026/2027، من قاعدة بيانات الموقع. '
     'كل مسابقة ليها صفحة كاملة بالنتايج والمواعيد. <a href="z-alexandria.html">صفحة المنطقة</a> · '
     '<a href="standings.html#d-alexandria">جداول ترتيب الإسكندرية</a></p>']
for t in comps:
    ms=db.execute("""select m.id,m.match_date,m.score_a,m.score_b,ta.name_ar na,m.team_a_id ia,tb.name_ar nb,m.team_b_id ib
                     from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                     where m.tournament_id=? and m.status='finished' and m.score_a is not null and m.score_b is not null
                     order by m.match_date desc, m.match_time desc, m.id desc limit 8""",(t['id'],)).fetchall()
    if not ms: continue
    fn=CL.get(ROOT,t['id'])
    title=E(t['name_ar'])+(' — <a href="%s">صفحة المسابقة</a>'%fn if fn else '')
    out.append('<h3 style="color:#1B2A41;margin:16px 0 6px">%s</h3>'%title)
    out.append('<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'
               +''.join('<th style="%s">%s</th>'%(TH,h) for h in ('التاريخ','الفريق الأول','النتيجة','الفريق الثاني'))+'</tr></thead><tbody>')
    for m in ms:
        out.append('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td><td style="%s">%s</td></tr>'
                   %(TD,E(m['match_date'] or ''),TD,tlink(t['id'],m['ia'],m['na']),TD,sc(m['score_a'],m['score_b']),TD,tlink(t['id'],m['ib'],m['nb'])))
    out.append('</tbody></table></div>')
out.append('<!--/ALXPUB-R-->')
RES=''.join(out)
# ---- standings block
out=['<!--ALXPUB-S--><h2 id="d-alexandria" style="color:#1B2A41;margin:22px 0 6px">الإسكندرية: الترتيب</h2>',
     '<p style="font-size:14px;color:#555">جداول المرحلة الحالية لكل مسابقة في منطقة الإسكندرية، كما هي محسوبة من نتائج الموقع: فوز 2 نقطة، خسارة 1. '
     '<a href="z-alexandria.html">صفحة المنطقة</a> · <a href="results.html#d-alexandria">نتايج الإسكندرية</a></p>']
for t in comps:
    st=db.execute("""select s.id,s.name_ar from stages s where s.tournament_id=? and s.has_standings=1
                     and exists(select 1 from groups g join standings x on x.group_id=g.id where g.stage_id=s.id)
                     order by (select max(m.match_date) from matches m where m.stage_id=s.id) desc, s.ordinal desc limit 1""",(t['id'],)).fetchone()
    if not st: continue
    groups=db.execute("select id,name_ar from groups where stage_id=? order by ordinal,id",(st['id'],)).fetchall()
    fn=CL.get(ROOT,t['id'])
    out.append('<h3 style="color:#1B2A41;margin:16px 0 6px">%s — %s%s</h3>'%(E(t['name_ar']),E(st['name_ar']),
               (' — <a href="%s">صفحة المسابقة</a>'%fn) if fn else ''))
    for g in groups:
        rows=db.execute("""select st.rank,tm.name_ar,tm.id tid,st.played,st.wins,st.losses,st.pts from standings st
                           join teams tm on tm.id=st.team_id where st.group_id=? order by st.rank""",(g['id'],)).fetchall()
        if not rows: continue
        if len(groups)>1: out.append('<h4 style="margin:10px 0 4px;color:#555">%s</h4>'%E(g['name_ar']))
        out.append('<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'
                   +''.join('<th style="%s">%s</th>'%(TH,h) for h in ('#','الفريق','لعب','فوز','خسارة','النقاط'))+'</tr></thead><tbody>')
        for r in rows:
            out.append('<tr>'+''.join('<td style="%s">%s</td>'%(TD,v) for v in
                       (r['rank'],tlink(t['id'],r['tid'],r['name_ar']),r['played'],r['wins'],r['losses'],r['pts']))+'</tr>')
        out.append('</tbody></table></div>')
out.append('<!--/ALXPUB-S-->')
STA=''.join(out)
def put(path,marker,block):
    s=open(path,encoding='utf-8').read()
    if '<!--%s-->'%marker in s:
        s2=re.sub(r'<!--%s-->.*?<!--/%s-->'%(marker,marker), lambda m: block, s, flags=re.S); state='updated'
    elif '<!--SHR-->' in s:
        s2=s.replace('<!--SHR-->', block+'<!--SHR-->',1); state='inserted'
    else:
        raise SystemExit('no anchor in '+path)
    if s2!=s: open(path,'w',encoding='utf-8').write(s2)
    print(path,state)
put(ROOT+'/p/results.html','ALXPUB-R',RES)
put(ROOT+'/p/standings.html','ALXPUB-S',STA)
# ---- links on the region page
p=ROOT+'/p/z-alexandria.html'; s=open(p,encoding='utf-8').read()
NAV=('<p style="font-size:15px;margin:8px 0 12px"><a href="results.html#d-alexandria" style="color:#E8590C;font-weight:700">'
     'كل نتايج الإسكندرية ←</a> · <a href="standings.html#d-alexandria" style="color:#E8590C;font-weight:700">جداول الترتيب ←</a></p>')
if '<!--ALXNAV-->' in s:
    s=re.sub(r'<!--ALXNAV-->.*?<!--/ALXNAV-->', lambda m:'<!--ALXNAV-->'+NAV+'<!--/ALXNAV-->', s, flags=re.S)
else:
    m=re.search(r'<h2>',s)
    assert m, 'no h2 anchor in z-alexandria'
    s=s[:m.start()]+'<!--ALXNAV-->'+NAV+'<!--/ALXNAV-->'+s[m.start():]
open(p,'w',encoding='utf-8').write(s)
print('z-alexandria links ok')
