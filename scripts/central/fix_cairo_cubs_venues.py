# -*- coding: utf-8 -*-
"""Correct venue_id on the 11/12/2026 Cairo cubs rows to the venue named on the poster.
Two mappings were wrong in the first pass: 'الزهور (التجمع)' (venue 22) was stored as الزهور (24),
and 'وادي دجلة المعادي' (21) as دجلة المعادي (32).
Usage: fix_cairo_cubs_venues.py [--dry]
"""
import json, os, sqlite3, sys
DB='/tmp/central/multi_v3.db'; D=os.path.dirname(os.path.abspath(__file__))+'/cairo_schedules'
VEN={'الشمس':17,'مصر للبترول':16,'هليوبوليس':13,'وادي دجلة المعادي':21,'دجلة المعادي':32,
     'التجمع هايتس':40,'بتروسبورت':6,'القاهرة':11,'الغابة':33,'م.ش التجمع الأول':75,
     'الزهور':24,'الزهور (التجمع)':22,'الجزيرة':7,'الجزيره':7,'المعادي':18,'بلاتينيوم':31,
     'زد':146,'وادي دجلة النخيل':14,'الطيران':9,'جرين هيلز':8}
TID={'u11-girls':17,'u12-boys':18,'u12-girls':19,'u13-boys':20,'u13-girls':21,'u11-boys':116,'u8-u9-festival':117}
dry='--dry' in sys.argv
c=sqlite3.connect(DB); n=0; bad=[]
for key,tid in TID.items():
    d=json.load(open(os.path.join(D,key+'.json'),encoding='utf-8'))
    fest = key=='u8-u9-festival'
    for r in d['rows']:
        court=None
        if fest: no,venue=r[0],d['venues'][0]
        elif len(r)==6 and str(r[2]).isdigit(): no,venue,court=r[0],r[5],r[2]
        elif len(r)==6 and str(r[5]).isdigit(): no,venue,court=r[0],r[4],r[5]
        else: no,venue=r[0],r[4]
        vid=VEN.get(venue)
        if vid is None: bad.append((key,no,venue)); continue
        if dry: continue
        n+=c.execute("update matches set venue_id=? where tournament_id=? and match_date='2026-12-11' and match_no=?",(vid,tid,no)).rowcount
        if court:
            c.execute("update matches set court=? where tournament_id=? and match_date='2026-12-11' and match_no=?",('ملعب %s'%court,tid,no))
if not dry: c.commit()
print('venues updated',n,'unknown',bad)
for r in c.execute("""select t.name_ar,v.name_ar,count(*) from matches m join tournaments t on t.id=m.tournament_id
 left join venues v on v.id=m.venue_id where m.match_date='2026-12-11' and m.tournament_id in (17,18,19,20,21,116,117)
 group by 1,2 order by 1,3 desc"""): print(r)
