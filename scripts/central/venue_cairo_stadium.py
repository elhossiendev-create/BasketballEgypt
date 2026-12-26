# -*- coding: utf-8 -*-
"""صالة/ملعب «ستاد القاهرة الدولي» + ربط ماتشات نهائي دوري السوبر ١٦ ناشئات بيها.

المالك عبر Main (٢٦ ديسمبر ٢٠٢٦): البوستر بيقول الملعب «ستاد القاهرة الدولي» من غير صالة،
فيتعمل سجل عام للاستاد (مش صالة محددة) لحد ما الصالة تتحدد، وتتربط بيه الماتشات الستة.
نفس خريطة صالات الاستاد (130/153) لأنها نفس المكان.

Usage: venue_cairo_stadium.py [--db PATH] [--apply]
"""
import sqlite3
import sys

DB = sys.argv[sys.argv.index('--db') + 1] if '--db' in sys.argv else '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
NAME_AR, NAME_EN = 'ستاد القاهرة الدولي', 'Cairo International Stadium'
REGION, MAP = 2, 'https://maps.app.goo.gl/zP3nriBrFiq4H6tg9'
STAGE = 328

con = sqlite3.connect(DB)
c = con.cursor()
row = c.execute('SELECT id FROM venues WHERE name_ar=?', (NAME_AR,)).fetchone()
if row:
    vid = row[0]
    print('venue exists', vid)
elif APPLY:
    c.execute('INSERT INTO venues(name_ar,region_id,map_url,name_en) VALUES(?,?,?,?)',
              (NAME_AR, REGION, MAP, NAME_EN))
    vid = c.lastrowid
    print('venue created', vid)
else:
    vid = None
    print('would create venue')

if APPLY and vid:
    n = c.execute('SELECT COUNT(*) FROM matches WHERE stage_id=? AND venue_id IS NULL', (STAGE,)).fetchone()[0]
    c.execute('UPDATE matches SET venue_id=? WHERE stage_id=? AND venue_id IS NULL', (vid, STAGE))
    con.commit()
    print('matches linked:', n)
print('done' + ('' if APPLY else ' (dry)'))
