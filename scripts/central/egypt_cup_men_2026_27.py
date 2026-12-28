# -*- coding: utf-8 -*-
"""Egypt Cup — men (2026/27): the round of 8 from the federation's official bracket sheet.

Sheet the owner sent (28 Dec 2026): «بطولة كاس مصر سيدات… ٢٠٢٦/٢٠٢٧», «دور الـ٨», الأحد ٢٠٢٧/٠١/٠٣,
all four matches ٦:٠٠ م, venues as printed (the home club's hall):
  ٩  م دمنهور × سموحة        — ملعب دمنهور
  ١٠ الزمالك × الجزيرة        — الترسانة
  ١١ هليوبوليس × الاتحاد      — هليوبوليس
  ١٢ الأهلي × مصر للتأمين     — الأهلي
The sheet leaves «قبل النهائي» and «النهائي» as «يحدد فيما بعد», so no match is written for them.

The men's Egypt Cup did not exist in the database, so the tournament and its round-of-8 stage are
created here — the owner asked for this round on the site.

مصر للتأمين has no men's team row in the database (only youth rows), and a new team needs the owner's
word, so match ١٢ is held back until he says so.

Idempotent: keyed by (tournament, stage, date, the two teams).

Usage: egypt_cup_men_2026_27.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
SEASON, REGION, AGE, RULE = 1, 8, 14, 1     # 2026/27 · الدوريات الوطنية (كبار) · رجال
NAME_AR, NAME_EN = 'كأس مصر رجال', 'Egypt Cup — Men'
STAGE = 'دور الـ٨'
DATE, TIME = '2027-01-03', '18:00'
NOTE = ('من جدول الاتحاد المصري الرسمي لكأس مصر رجال ٢٦/٢٧ (دور الـ٨، الأحد ٣/١/٢٠٢٧، ٦:٠٠ م) — '
        'أرسله المالك ٢٨ ديسمبر ٢٠٢٦. الملعب مكتوب باسم النادي صاحب الأرض.')

TEAMS = {'دمنهور': 237, 'سموحة': 158, 'الزمالك': 524, 'الجزيرة': 522,
         'هليوبوليس': 11, 'الاتحاد': 332, 'الأهلي': 333}
VENUES = {'دمنهور': 180, 'الترسانة': 80, 'هليوبوليس': 183, 'الأهلي': 182}
MATCHES = [('دمنهور', 'سموحة', 'دمنهور'), ('الزمالك', 'الجزيرة', 'الترسانة'),
           ('هليوبوليس', 'الاتحاد', 'هليوبوليس')]   # match ١٢ needs a men's مصر للتأمين row

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
t = db.execute('select id from tournaments where name_ar=? and season_id=?', (NAME_AR, SEASON)).fetchone()
if t:
    tid = t['id']
    print('tournament exists: %d' % tid)
else:
    print('creating tournament %s' % NAME_AR)
    if not APPLY:
        tid = None
    else:
        tid = db.execute('insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,name_en,'
                         'starts_on,status) values(?,?,?,?,?,?,?,?)',
                         (SEASON, REGION, AGE, RULE, NAME_AR, NAME_EN, DATE, 'active')).lastrowid

if tid:
    st = db.execute('select id from stages where tournament_id=? and name_ar=?', (tid, STAGE)).fetchone()
    if st:
        sid = st['id']
    else:
        sid = db.execute('insert into stages(tournament_id,name_ar,ordinal,has_standings) values(?,?,1,0)',
                         (tid, STAGE)).lastrowid
        print('stage %d %s' % (sid, STAGE))
    for home, away, ven in MATCHES:
        a, b, v = TEAMS[home], TEAMS[away], VENUES[ven]
        row = db.execute('select id from matches where tournament_id=? and stage_id=? and match_date=? and '
                         '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                         (tid, sid, DATE, a, b, b, a)).fetchone()
        if row:
            print('m-%d exists' % row['id'])
            continue
        if not APPLY:
            print('would add %s × %s @%s' % (home, away, ven))
            continue
        mid = db.execute('insert into matches(tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,'
                         'venue_id,status,notes) values(?,?,?,?,?,?,?,?,?)',
                         (tid, sid, DATE, TIME, a, b, v, 'scheduled', NOTE)).lastrowid
        print('m-%d added %s × %s' % (mid, home, away))
    if APPLY:
        db.commit()
print('applied' if APPLY else 'dry-run (pass --apply to write)')
