# -*- coding: utf-8 -*-
"""p/regions.html: link the four region hubs it left out (القاهرة، الإسكندرية، أسيوط، قنا والأقصر
والبحر الأحمر) and add the missing Cairo and Alexandria sections. Idempotent. Usage: regions_page_links.py ROOT"""
import sqlite3, sys, re, html, importlib.util
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
E=html.escape
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
CL=ld('comp_link')
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
p=ROOT+'/p/regions.html'; s=open(p,encoding='utf-8').read(); o=s
# 1) the two sections that exist but do not link their own hub page
s=s.replace('<h2>منطقة أسيوط</h2>','<h2><a class="tl" href="z-assiut.html">منطقة أسيوط لكرة السلة</a></h2>')
s=s.replace('<h2>منطقة قنا والأقصر والبحر الأحمر</h2>','<h2><a class="tl" href="z-qlr.html">منطقة قنا والأقصر والبحر الأحمر لكرة السلة</a></h2>')
def section(rid, zone_name, hub):
    rows=db.execute("""select t.id,t.name_ar,a.max_age,a.gender from tournaments t join age_groups a on a.id=t.age_group_id
                       where t.region_id=? and t.status='active' order by a.max_age,a.gender desc""",(rid,)).fetchall()
    links=[]
    for t in rows:
        f=CL.get(ROOT,t['id'])
        if f: links.append('<a class="tl" href="%s">%s</a>'%(f,E(t['name_ar'])))
    return '<h2><a class="tl" href="%s">منطقة %s لكرة السلة</a></h2><p>%s</p>'%(hub,E(zone_name),' | '.join(links))
for tag,rid,name,hub in (('CAIRO',2,'القاهرة','z-cairo.html'),('ALEX',3,'الإسكندرية','z-alexandria.html')):
    if '<!--%s-->'%tag in s: continue
    block='<!--%s-->'%tag+section(rid,name,hub)+'<!--/%s-->'%tag
    if '<!--KFS-->' in s: s=s.replace('<!--KFS-->', block+'<!--KFS-->',1)
    else: s=s.replace('</div>', block+'</div>',1)
if s!=o:
    open(p,'w',encoding='utf-8').write(s); print('regions.html updated')
else:
    print('regions.html unchanged')
