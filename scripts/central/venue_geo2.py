# -*- coding: utf-8 -*-
"""Store coordinates from /tmp/geo_out (Google Maps short links resolved in a browser, free) into venue_places and set loc_status. Idempotent."""
import sqlite3,os,re,sys
sys.path.insert(0,'/tmp/central')
from venue_geo import toks
c=sqlite3.connect('/tmp/central/multi_v3.db')
rows=c.execute("select id,name_ar,area,gov,map_url,gmaps_name,lat from venue_places where map_url!='' and map_url is not null").fetchall()
st={'verified':0,'needs_check':0,'no_coords':0}
for i,n,area,gov,u,gn,lat in rows:
    co=None
    f='/tmp/geo_out/%d.tsv'%i
    if os.path.exists(f):
        m=re.search(r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)',open(f).read())
        if m: co=(float(m.group(1)),float(m.group(2)))
    if not co and lat is not None:
        r=c.execute("select lat,lon from venue_places where id=?",(i,)).fetchone();co=(r[0],r[1])
    if not co:
        m=re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)',u or '') or re.search(r'[?&](?:q|query)=(-?\d+\.\d+),(-?\d+\.\d+)',u or '')
        if m: co=(float(m.group(1)),float(m.group(2)))
    if not co or not (21<co[0]<32 and 24<co[1]<37):
        c.execute("update venue_places set loc_status='needs_check',loc_checked=date('now') where id=?",(i,));st['no_coords']+=1;continue
    ok=bool(gn) and bool((toks(n)|toks(area or ''))&toks(gn))
    s='verified' if ok else 'needs_check'
    c.execute("update venue_places set lat=?,lon=?,loc_status=?,loc_checked=date('now') where id=?",(co[0],co[1],s,i));st[s]+=1
c.commit();print(st)
for r in c.execute("select id,name_ar,area,substr(gmaps_name,1,60),lat,lon from venue_places where loc_status='needs_check'"):print(r)
