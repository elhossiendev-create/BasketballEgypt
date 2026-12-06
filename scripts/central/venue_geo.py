# -*- coding: utf-8 -*-
"""Resolve the Google Maps links already stored in venue_places (free: follow the redirect, read name + coordinates). Idempotent."""
import sqlite3,subprocess,re,urllib.parse,sys
c=sqlite3.connect('/tmp/central/multi_v3.db')
for col in('lat real','lon real','gmaps_name text','loc_status text','loc_checked text'):
    try:c.execute('alter table venue_places add column '+col)
    except Exception:pass
def nz(s):
    s=re.sub(r'[ًٌٍَُِّْ]','',s or '');s=s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ة','ه').replace('ى','ي').replace('ه ','ه ')
    return re.sub(r'[^\w ]',' ',s)
STOP={'نادي','مركز','شباب','صاله','استاد','ملعب','كلوب','الرياضي','الاولمبي','club','sporting'}
def toks(s):return {w.rstrip('ه').lstrip('ال') for w in nz(s).split() if w not in STOP and len(w)>2}
rows=c.execute("select id,name_ar,area,gov,map_url from venue_places where map_url!='' and map_url is not null and (lat is null or loc_status is null)").fetchall()
for i,n,area,gov,u in rows:
    try:
        o=subprocess.run(['curl','-sIL','-m','25',u],capture_output=True,text=True).stdout
        locs=[l.split(':',1)[1].strip() for l in o.split('\n') if l.lower().startswith('location:')]
        fin=urllib.parse.unquote(locs[-1]) if locs else urllib.parse.unquote(u)
    except Exception as e: fin=u
    m=re.search(r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)',fin) or re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)',fin) or re.search(r'[?&]q=(-?\d+\.\d+),(-?\d+\.\d+)',fin)
    pn=re.search(r'/maps/place/([^/@]+)',fin);pn=pn.group(1).replace('+',' ') if pn else None
    lat=lon=None;st='needs_check'
    if m:
        lat,lon=float(m.group(1)),float(m.group(2))
        if 21<lat<32 and 24<lon<37:
            if pn and (toks(n)&toks(pn) or toks(area or '')&toks(pn)): st='verified'
            elif not pn: st='needs_check'
        else: lat=lon=None
    c.execute("update venue_places set lat=?,lon=?,gmaps_name=?,loc_status=?,loc_checked=date('now') where id=?",(lat,lon,pn,st,i))
c.commit()
print(c.execute("select loc_status,count(*) from venue_places group by 1").fetchall())
