# -*- coding: utf-8 -*-
"""National-team pages: build the six pages from the club generator, then name them as national teams.
Usage: national_teams.py ROOT"""
import os
import re
import sqlite3
import subprocess
import sys
import html

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
db = sqlite3.connect('/tmp/central/multi_v3.db')
NAT = [r[0] for r in db.execute("""select distinct cl.id from clubs cl join teams t on t.club_id=cl.id
      join tournament_teams tt on tt.team_id=t.id join tournaments tn on tn.id=tt.tournament_id
      where cl.region_id is null and tn.region_id=16 order by cl.id""")]
names = {r[0]: r[1] for r in db.execute('select id,name_ar from clubs')}
need = [i for i in NAT if not os.path.exists(ROOT + '/p/club-c%d.html' % i)]
if need:
    subprocess.run([sys.executable, ROOT + '/scripts/central/club_pages_all.py', ROOT,
                    '--ids', ','.join(map(str, need))], check=False, capture_output=True)
E = html.escape
for cid in NAT:
    f = ROOT + '/p/club-c%d.html' % cid
    s = open(f, encoding='utf8').read()
    nm = 'منتخب ' + names[cid]
    s = re.sub(r'(<title>)[^<]*(</title>)',
               lambda m: m.group(1) + E(nm + ' لكرة السلة: مباريات ونتائج | Egy Basketball') + m.group(2), s, count=1)
    s = re.sub(r"(<h1[^>]*>)(.*?)(</h1>)", lambda m: m.group(1) + E(nm) + m.group(3), s, count=1, flags=re.S)
    s = re.sub(r'(name="description" content=")[^"]*',
               lambda m: m.group(1) + E('مباريات ونتائج %s في البطولات الدولية، من قاعدة بيانات الموقع.' % nm), s, count=1)
    open(f, 'w', encoding='utf8').write(s)
    print('national page', cid, nm)
