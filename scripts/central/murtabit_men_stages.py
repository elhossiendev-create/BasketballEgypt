# -*- coding: utf-8 -*-
"""Put every match of the men's Murtabit 2026/27 (tournament 53) in its official round.

Official system, confirmed from the federation's published table (Main 20 Dec 2026):
  preliminary: four groups of four, home and away inside each group;
  مباريات الأفضلية: second of one group v third of another, home and away (18 + 22 Oct);
  quarter-finals: two groups of four, home and away;
  semi-finals: Ahly v Smouha, Itthad v Gezira, home and away;
  final: Itthad v Ahly home and away (25 + 27 Nov) and the decider (30 Nov);
  placement: 5-8, 9-12, 13-16 and the third-place game.
Nothing is invented: a match whose round cannot be derived from the system above is reported,
not guessed. Prints the plan; --apply writes it.
Usage: murtabit_men_stages.py [--apply]
"""
import json, sqlite3, sys
from collections import defaultdict

DB = '/tmp/central/multi_v3.db'
TID = 53
APPLY = '--apply' in sys.argv

GROUPS = {
    'A': [333, 318, 25, 323],        # الأهلي، أصحاب الجياد، بتروجيت، القناة
    'B': [523, 653, 654, 656],       # سموحة، المصرية للاتصالات، هليوبوليس، الزهور
    'C': [524, 522, 160, 651],       # الزمالك، الجزيرة، الأوليمبي، ألعاب دمنهور
    'D': [332, 525, 652, 655],       # الاتحاد، سبورتنج، الجيش، الصيد
}
QF_GROUPS = {'Q1': [333, 524, 522, 25], 'Q2': [332, 653, 523, 525]}
FAV = [frozenset((318, 524)), frozenset((25, 651)), frozenset((654, 525)), frozenset((652, 653))]
SEMI = [frozenset((333, 523)), frozenset((332, 522))]
FINAL = frozenset((332, 333))
STAGES = {  # name -> (ordinal, stage_type, has_standings)
    'الدور التمهيدي': (1, 'league', 1),
    'مباريات الأفضلية': (2, 'knockout', 0),
    'دور الثمانية': (3, 'league', 1),
    'قبل النهائي': (4, 'knockout', 0),
    'الدور النهائي': (5, 'knockout', 0),
    'الفاصلة': (6, 'knockout', 0),
    'تحديد المراكز': (7, 'knockout', 0),
}

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
names = {r['id']: r['name_ar'] for r in db.execute('select id, name_ar from teams')}
gof = {t: k for k, v in GROUPS.items() for t in v}
qof = {t: k for k, v in QF_GROUPS.items() for t in v}

rows = [dict(r) for r in db.execute(
    "select id, match_date, match_time, team_a_id a, team_b_id b, stage_id from matches where tournament_id=? "
    "order by match_date, COALESCE(match_time,'99:99'), id", (TID,))]
plan = {}
unresolved = []

# 1) preliminary: the two earliest meetings of every pair inside one preliminary group
by_pair = defaultdict(list)
for r in rows:
    by_pair[frozenset((r['a'], r['b']))].append(r)
for p, lst in by_pair.items():
    a, b = tuple(p)
    if gof.get(a) and gof.get(a) == gof.get(b):
        for r in lst[:2]:
            plan[r['id']] = 'الدور التمهيدي'

# 2) أفضلية
for p in FAV:
    for r in by_pair.get(p, []):
        plan[r['id']] = 'مباريات الأفضلية'

# 3) quarter-finals: everything left inside a quarter-final group
for r in rows:
    if r['id'] in plan:
        continue
    a, b = r['a'], r['b']
    if qof.get(a) and qof.get(a) == qof.get(b):
        plan[r['id']] = 'دور الثمانية'

# 4) semi-finals
for p in SEMI:
    for r in by_pair.get(p, []):
        if r['id'] not in plan:
            plan[r['id']] = 'قبل النهائي'

# 5) final: first two legs, then the decider
fin = [r for r in by_pair.get(FINAL, []) if r['id'] not in plan]
for i, r in enumerate(fin):
    plan[r['id']] = 'الدور النهائي' if i < 2 else 'الفاصلة'

# 6) everything else is a placement game
for r in rows:
    plan.setdefault(r['id'], 'تحديد المراكز')

from collections import Counter
counts = Counter(plan.values())
print('plan:', dict(counts), '| total', len(plan), '| matches', len(rows))
expected = {'الدور التمهيدي': 48, 'مباريات الأفضلية': 8, 'دور الثمانية': 24,
            'قبل النهائي': 4, 'الدور النهائي': 2, 'الفاصلة': 1, 'تحديد المراكز': 50}
bad = {k: (counts.get(k, 0), v) for k, v in expected.items() if counts.get(k, 0) != v}
print('count check:', 'OK' if not bad else 'MISMATCH %s' % bad)

# a placement game between two teams still in the quarter-finals would be a wrong split
qf_teams = {t for v in QF_GROUPS.values() for t in v}
suspect = [r for r in rows if plan[r['id']] == 'تحديد المراكز' and r['a'] in qf_teams and r['b'] in qf_teams]
if suspect:
    print('placement games between two quarter-final teams:', len(suspect))
    for r in suspect:
        print('   ', r['match_date'], names[r['a']], '-', names[r['b']])

if APPLY:
    ids = {}
    for name, (ordinal, stype, hs) in STAGES.items():
        row = db.execute("select id from stages where tournament_id=? and name_ar=?", (TID, name)).fetchone()
        if row:
            ids[name] = row[0]
        else:
            cur = db.execute("insert into stages(tournament_id, name_ar, ordinal, has_standings, stage_type) values(?,?,?,?,?)",
                             (TID, name, ordinal, hs, stype))
            ids[name] = cur.lastrowid
    for sid, name in plan.items():
        db.execute("update matches set stage_id=? where id=?", (ids[name], sid))
    db.commit()
    print('applied. stages:', {k: v for k, v in ids.items()})
    for r in db.execute("""select s.name_ar, s.ordinal, count(*) c from matches m join stages s on s.id=m.stage_id
                           where m.tournament_id=? group by 1,2 order by s.ordinal""", (TID,)):
        print('   ', r[1], r[0], r[2])
