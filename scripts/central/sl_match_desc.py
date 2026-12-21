# -*- coding: utf-8 -*-
"""Super League match pages: a clean description once the tip-off time is known.

The per-match page builder writes the description from the database and cuts it short, so a
fixture whose time arrived later reads «مكان...». This rewrites the description (and the share
description) of the matches listed here from the database: date, both clubs, competition, hall
and time. Nothing else on the page is touched.

Idempotent: the sentence is rebuilt from the database on every run.

Usage: sl_match_desc.py [ROOT]
"""
import html
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
MATCHES = [5198, 5199, 5200, 5241, 5242, 5243, 5244]

DAYS = {0: 'الاثنين', 1: 'الثلاثاء', 2: 'الأربعاء', 3: 'الخميس', 4: 'الجمعة', 5: 'السبت', 6: 'الأحد'}
MONTHS = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو',
          7: 'يوليو', 8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
E = lambda s: html.escape(str(s), quote=True)

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
changed = 0
for mid in MATCHES:
    r = db.execute("""select m.match_date, m.match_time, ta.name_ar a, tb.name_ar b, v.name_ar venue
                      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                      left join venues v on v.id=m.venue_id where m.id=?""", (mid,)).fetchone()
    if not r:
        print('  missing match', mid)
        continue
    import datetime
    d = datetime.date.fromisoformat(r['match_date'])
    when = '%s %d %s %d' % (DAYS[d.weekday()], d.day, MONTHS[d.month], d.year)
    bits = ['موعد مباراة %s و%s يوم %s في دوري السوبر رجال 2026/2027' % (r['a'], r['b'], when)]
    if r['venue']:
        bits.append('الصالة: %s' % r['venue'])
    if r['match_time']:
        h, mnt = r['match_time'].split(':')
        hh = int(h)
        bits.append('الوقت: %d:%s %s' % (hh % 12 or 12, mnt, 'م' if hh >= 12 else 'ص'))
    desc = '، '.join(bits) + '.'
    p = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
    if not os.path.exists(p):
        print('  missing page', p)
        continue
    s = io.open(p, encoding='utf8').read()
    new = re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*(")',
                 lambda m: m.group(1) + E(desc) + m.group(2), s, count=1)
    new = re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):description["\'][^>]*content=["\'])[^"\']*',
                 lambda m: m.group(1) + E(desc), new)
    new = re.sub(r'(<meta[^>]*content=["\'])[^"\']*(["\']\s*(?:property|name)=["\'](?:og|twitter):description["\'])',
                 lambda m: m.group(1) + E(desc) + m.group(2), new)
    if new != s:
        io.open(p, 'w', encoding='utf8').write(new)
        changed += 1
    print('  m-%d %s' % (mid, desc))

print('descriptions rewritten: %d' % changed)
