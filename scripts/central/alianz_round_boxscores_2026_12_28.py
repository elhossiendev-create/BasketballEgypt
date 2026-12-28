# -*- coding: utf-8 -*-
"""Alianz League round of 28 Dec 2026: player box scores, EF, MVP and the top four of each team.

Source: the FIBA LiveStats game page the federation platform links for each match
(http://www.fibalivestats.com/webcast/EBL/<game>/). That page publishes, per player: shirt number,
name, minutes, points, rebounds, assists, fouls and «Index» — the official efficiency figure, which is
the same committee formula the site uses for EF. It does not publish per-player steals or blocks, so
those stay empty rather than guessed.

Rows go into box_scores; the printed table gives, per match, the MVP (highest EF, points break a tie)
and the best four of each team by EF.

Usage: alianz_round_boxscores_2026_12_28.py [--apply]
"""
import io
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
BASE = 'http://www.fibalivestats.com/webcast/EBL/%s/'
GAMES = [(5204, '2967975'), (5184, '2967977'), (5206, '2967979'), (5205, '2967981'),
         (5250, '2968027'), (5251, '2968031'), (5252, '2968034')]
NAMES = {
    'Ahly Sporting Club': 'الأهلي', 'Damanhour Sporting Club': 'ألعاب دمنهور',
    'Zamalek Sporting Club': 'الزمالك', 'Horse Owners Sporting Club': 'أصحاب الجياد',
    'WE Sporting Club': 'المصرية الاتصالات', 'Heliopolis Sporting Club': 'هليوبوليس',
    'Gezira Sporting Club': 'الجزيرة', 'Olympic Sporting Club': 'الأوليمبي',
    'Itthad Sporting Club': 'الاتحاد السكندري', 'Army Sporting Club': 'طلائع الجيش',
    'Petrojet Sporting Club': 'بتروجيت', 'Canal Sporting Club': 'القناة',
    'Smouha Sporting Club': 'سموحة', 'Shooting Sporting Club': 'الصيد',
}
ROW = re.compile(r'^\| (\d+) \| \| (.+?) \| (\d+:\d\d) \| (-?\d+) \| (-?\d+) \| (-?\d+) \| (-?\d+) \| (-?\d+) \|')
HEAD = re.compile(r'!\[\]\(https://[^)]+\)\s*([A-Za-z][A-Za-z .]+?)\s*$')

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
teams = {r['name_ar']: r['id'] for r in db.execute('select id,name_ar from teams')}
report = []
for mid, gid in GAMES:
    import json as _json
    _f = '/tmp/g_%s.json' % gid
    txt = _json.load(io.open(_f, encoding='utf8'))[0].get('text') or ''
    lines = txt.split('\n')
    current = None
    per_team = {}
    for ln in lines:
        h = HEAD.match(ln.strip())
        if h and h.group(1).strip() in NAMES:
            current = NAMES[h.group(1).strip()]
            per_team.setdefault(current, [])
            continue
        m = ROW.match(ln.strip())
        if m and current:
            per_team[current].append(dict(jersey=m.group(1), name=m.group(2).strip(), mins=m.group(3),
                                          pts=int(m.group(4)), trb=int(m.group(5)), ast=int(m.group(6)),
                                          pf=int(m.group(7)), eff=int(m.group(8))))
    m = db.execute('select team_a_id,team_b_id,score_a,score_b from matches where id=?', (mid,)).fetchone()
    a_name = db.execute('select name_ar from teams where id=?', (m['team_a_id'],)).fetchone()[0]
    b_name = db.execute('select name_ar from teams where id=?', (m['team_b_id'],)).fetchone()[0]
    for tname, tid in ((a_name, m['team_a_id']), (b_name, m['team_b_id'])):
        rows = per_team.get(tname, [])
        if APPLY and rows:
            db.execute('delete from box_scores where match_id=? and team_id=?', (mid, tid))
            for i, p in enumerate(rows, 1):
                db.execute('insert into box_scores(match_id,team_id,row_type,sort_order,jersey,name_en,minutes,'
                           'pts,trb,ast,pf,eff) values(?,?,?,?,?,?,?,?,?,?,?,?)',
                           (mid, tid, 'player', i, p['jersey'], p['name'], p['mins'], p['pts'], p['trb'],
                            p['ast'], p['pf'], p['eff']))
        report.append((mid, tname, rows))
if APPLY:
    db.commit()

for mid, tname, rows in report:
    if not rows:
        print('m-%d %s: NO BOX SCORE' % (mid, tname))
        continue
    best = sorted(rows, key=lambda p: (-p['eff'], -p['pts']))[:4]
    print('m-%d %s — top4:' % (mid, tname))
    for p in best:
        print('   #%s %s | EF %d | %d/%d/%d | %s | fouls %d'
              % (p['jersey'], p['name'], p['eff'], p['pts'], p['trb'], p['ast'], p['mins'], p['pf']))
    mv = best[0]
    print('   MVP: %s (%s) EF %d' % (mv['name'], tname, mv['eff']))
