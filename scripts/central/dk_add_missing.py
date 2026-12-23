#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add the Dakahlia/Damietta sheet rows that had no DB match on their date.

Source: committee sheet «جدول الايام» (spreadsheet 1cXr_vi6TtXeEBYHX1Q6vPLkJIef0yXk70t-2yJofD2g),
passed in as a CSV of A:O. Only the rows named on the command line are considered, and a
row is added only when both teams resolve to exactly one team inside its tournament.

Placement: tournament from the sheet's age + gender column, the tournament's latest
round-robin stage (the stage whose matches carry a group), that group, and round_no from
the neighbouring match day (same date, else last day before + 1).
Nothing is guessed: an unresolved team, venue or score leaves the row out and reports it.

Usage: dk_add_missing.py CSV ROW [ROW ...] [--apply] [--out report.json]
       ROW is the sheet row number as the sync report prints it (rowNNN).
"""
import csv, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from team_name_norm import keys

CSV = sys.argv[1]
DB = '/tmp/central/multi_v3.db'
OUT = '/tmp/dk_add_missing.json'
APPLY = '--apply' in sys.argv
FIXTURES = '--fixtures' in sys.argv   # allow rows with no score: inserted as scheduled fixtures (no result)
ROWS = []
for a in sys.argv[2:]:
    if a.startswith('--'):
        continue
    m = re.match(r'row?(\d+)$', a)
    if m:
        ROWS.append(int(m.group(1)))
for i, a in enumerate(sys.argv):
    if a == '--out':
        OUT = sys.argv[i + 1]

TOUR = {('14', 'بنين'): 91, ('14', 'بنات'): 92, ('16', 'بنين'): 93, ('16', 'بنات'): 94,
        ('18', 'بنين'): 95, ('18', 'بنات'): 96, ('20', 'بنين'): 97,
        ('20', 'بنات'): 98, ('20', 'إناث'): 98}


def parse_time(s):
    s = (s or '').strip().lower().replace('٫', ':').replace('.', ':')
    m = re.match(r'(\d{1,2})[:]?(\d{2})?\s*(am|pm)?', s)
    if not m:
        return None
    h = int(m.group(1)); mi = int(m.group(2) or 0); ap = m.group(3)
    if ap == 'pm' and h < 12:
        h += 12
    if ap == 'am' and h == 12:
        h = 0
    return '%02d:%02d' % (h, mi)


db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
rows = list(csv.reader(open(CSV, encoding='utf-8')))

# team names -> ids, per tournament (only teams that already play in that tournament)
tour_teams = {}
for r in db.execute('select tournament_id, team_a_id a, team_b_id b from matches'):
    s = tour_teams.setdefault(r['tournament_id'], set())
    if r['a']:
        s.add(r['a'])
    if r['b']:
        s.add(r['b'])
tname = {r['id']: r['name_ar'] for r in db.execute('select id, name_ar from teams')}
keys_of = {}
for tid, nm in tname.items():
    for k in keys(nm):
        keys_of.setdefault(k, set()).add(tid)

venues = {}
for r in db.execute('select id, name_ar from venues'):
    for k in keys(r['name_ar']):
        venues.setdefault(k, set()).add(r['id'])


def resolve(name, tour, group=None):
    cand = set()
    for k in keys(name):
        cand |= keys_of.get(k, set())
    if group:
        gt = {r['team_id'] for r in db.execute('select team_id from standings where group_id=?', (group,))}
        inside = sorted(cand & gt)
        if inside:
            return inside
    return sorted(cand & tour_teams.get(tour, set()))


VNORM = {r['id']: keys(r['name_ar']) for r in []}


def _norm(t):
    t = t.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
    return [w for w in ''.join(ch if ch.isalnum() or ch == ' ' else ' ' for ch in t).split() if w]


def venue_id(name):
    if not name:
        return None
    cand = set()
    for k in keys(name):
        cand |= venues.get(k, set())
    if len(cand) == 1:
        return sorted(cand)[0]
    if cand:
        return None
    qt = _norm(name)
    hits = []
    for r in db.execute('select id, name_ar from venues'):
        vt = _norm(r['name_ar'])
        if qt and all(any(q in v for v in vt) for q in qt):
            hits.append(r['id'])
    return hits[0] if len(hits) == 1 else None


def stage_group(tour):
    """latest round-robin stage (matches carry a group) + that group"""
    r = db.execute("""select stage_id, group_id, max(match_date) d from matches
                      where tournament_id=? and group_id is not null
                      group by stage_id, group_id order by d desc limit 1""", (tour,)).fetchone()
    return (r['stage_id'], r['group_id']) if r else (None, None)


def round_no(group, d):
    r = db.execute('select round_no from matches where group_id=? and match_date=? limit 1', (group, d)).fetchone()
    if r and r['round_no'] is not None:
        return r['round_no']
    r = db.execute('select max(round_no) m from matches where group_id=? and match_date<?', (group, d)).fetchone()
    return (r['m'] or 0) + 1


report = {'added': [], 'skipped': []}
seen = set()
for n in ROWS:
    r = rows[n - 1]
    date, ta, tb, tme, field, sa, sb = r[2].strip(), r[3].strip(), r[4].strip(), r[5].strip(), r[6].strip(), r[7].strip(), r[8].strip()
    age, cat = r[13].strip(), r[14].strip()
    tour = TOUR.get((age, cat))
    item = {'row': 'row%d' % n, 'date': date, 'a': ta, 'b': tb, 'score': '%s-%s' % (sa, sb)}
    if not tour:
        report['skipped'].append(dict(item, reason='no tournament for age/gender %s/%s' % (age, cat)))
        continue
    if (not sa or not sb) and not FIXTURES:
        report['skipped'].append(dict(item, reason='score missing in sheet'))
        continue
    st0, grp0 = stage_group(tour)
    ida, idb = resolve(ta, tour, grp0), resolve(tb, tour, grp0)
    if len(ida) != 1 or len(idb) != 1:
        report['skipped'].append(dict(item, reason='team not unique in tournament',
                                      a_candidates=ida, b_candidates=idb, tournament=tour))
        continue
    scheduled = not (sa and sb)
    key = (tour, date, ida[0], idb[0], sa, sb)
    if key in seen:
        report['skipped'].append(dict(item, reason='duplicate sheet row in this batch'))
        continue
    seen.add(key)
    dup = db.execute("""select id from matches where tournament_id=? and match_date=?
                        and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                     (tour, date, ida[0], idb[0], idb[0], ida[0])).fetchone()
    if dup:
        report['skipped'].append(dict(item, reason='match already in DB', db_id=dup['id']))
        continue
    st, grp = st0, grp0
    vid = venue_id(field)
    walk = 1 if {sa, sb} == {'0', '20'} else 0
    rec = dict(item, tournament=tour, stage=st, group=grp, venue=vid, field=field,
               time=parse_time(tme), round_no=round_no(grp, date), scheduled=scheduled,
               team_a=ida[0], team_b=idb[0],
               score_a=None if scheduled else int(sa), score_b=None if scheduled else int(sb),
               walkover=walk, names=[tname[ida[0]], tname[idb[0]]])
    report['added'].append(rec)
    if APPLY:
        cur = db.execute("""insert into matches (tournament_id, stage_id, group_id, match_date, match_time,
                            venue_id, team_a_id, team_b_id, score_a, score_b, status, is_walkover,
                            result_missing, version, round_no, sheet_verified, notes)
                            values (?,?,?,?,?,?,?,?,?,?, ?, ?, 0, 1, ?, 1, ?)""",
                         (tour, st, grp, date, rec['time'], vid, ida[0], idb[0],
                          rec['score_a'], rec['score_b'], 'scheduled' if scheduled else 'finished',
                          walk, rec['round_no'], 'شيت لجنة منطقة الدقهلية ودمياط %s' % item['row']))
        rec['new_id'] = cur.lastrowid
if APPLY:
    db.commit()

print(json.dumps({'rows': len(ROWS), 'added': len(report['added']), 'skipped': len(report['skipped']),
                  'apply': APPLY}, ensure_ascii=False))
for a in report['added']:
    print(' ADD', a['date'], a['time'], a['names'][0], a['score_a'], '-', a['score_b'], a['names'][1],
          '| t%s s%s g%s venue%s round%s%s' % (a['tournament'], a['stage'], a['group'], a['venue'],
                                              a['round_no'], ' WALKOVER' if a['walkover'] else ''),
          '| id', a.get('new_id', ''))
for s in report['skipped']:
    print(' SKIP', s['row'], s['date'], s['a'], '×', s['b'], '|', s['reason'],
          s.get('a_candidates', ''), s.get('b_candidates', ''), s.get('db_id', ''))
json.dump(report, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('report', OUT)
