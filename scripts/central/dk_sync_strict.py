# -*- coding: utf-8 -*-
"""Strict Dakahlia/Damietta sheet sync: applies only rows whose tournament (age+gender),
date and both teams point to exactly one DB match, and where every sheet row for that
match agrees on the score. Everything else is reported, never guessed.

Usage: dk_sync_strict.py CSV [--db PATH] [--apply] [--out report.json]
"""
import csv, json, os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from team_name_norm import keys

CSV = sys.argv[1]
DB = '/tmp/central/multi_v3.db'; OUT = '/tmp/dk_sync_strict.json'; APPLY = '--apply' in sys.argv
for i, a in enumerate(sys.argv):
    if a == '--db': DB = sys.argv[i + 1]
    if a == '--out': OUT = sys.argv[i + 1]

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
teams = {}
for r in db.execute('select id, name_ar from teams'):
    for k in keys(r['name_ar']):
        teams.setdefault(k, set()).add(r['id'])

def find_team(name):
    for k in keys(name):
        ids = teams.get(k)
        if ids:
            return (list(ids)[0], True) if len(ids) == 1 else (None, 'ambiguous')
    return (None, False)

# tournament map for the Dakahlia/Damietta age groups: (age_digits, gender) -> tournament id
T = {}
for r in db.execute("""select t.id, a.name_ar from tournaments t join age_groups a on a.id=t.age_group_id
                       where t.name_ar like '%دقهلية%'"""):
    nm = r['name_ar']
    digits = ''.join(ch for ch in nm.split('سنة')[0] if ch.isdigit())
    gender = 'بنات' if ('ناشئات' in nm or 'شابات' in nm or 'إناث' in nm) else 'بنين'
    if digits:
        T[(digits, gender)] = r['id']

rows = list(csv.reader(open(CSV, encoding='utf8')))
rep = {'sheet_rows': 0, 'skipped': {}, 'applied': [], 'conflicts': [], 'unchanged': 0}
buckets = {}   # match id -> list of (x, y, sheet_ref)
skips = []
for n, r in enumerate(rows[1:], start=2):
    if len(r) < 15:
        continue
    date = (r[2] or '').strip()[:10]
    a, b = (r[3] or '').strip(), (r[4] or '').strip()
    sa, sb = (r[7] or '').strip(), (r[8] or '').strip()
    stage = (r[13] or '').strip(); cat = (r[14] or '').strip()
    if not (date and a and b):
        continue
    rep['sheet_rows'] += 1
    ref = 'row%d' % n
    if not sa.isdigit() or not sb.isdigit():
        skips.append((ref, 'score missing in sheet')); continue
    tid = T.get((stage, cat))
    if not tid:
        skips.append((ref, 'stage/category not mappable')); continue
    ia, _ = find_team(a); ib, _ = find_team(b)
    if not ia or not ib:
        skips.append((ref, 'team name not in DB')); continue
    cand = db.execute("""select id, team_a_id, score_a, score_b, status from matches
                         where tournament_id=? and match_date=?
                           and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                      (tid, date, ia, ib, ib, ia)).fetchall()
    if len(cand) != 1:
        skips.append((ref, 'no DB match' if not cand else 'multiple DB matches')); continue
    m = cand[0]
    x, y = int(sa), int(sb)
    if m['team_a_id'] != ia:
        x, y = y, x
    buckets.setdefault(m['id'], []).append((x, y, ref, m['score_a'], m['score_b'], m['status']))

for mid, lst in buckets.items():
    scores = {(x, y) for x, y, *_ in lst}
    if len(scores) > 1:
        rep['conflicts'].append({'match': 'm-%d' % mid, 'rows': [l[2] for l in lst],
                                 'scores': sorted('%d-%d' % s for s in scores)})
        continue
    x, y, ref, oa, ob, st = lst[0]
    if oa == x and ob == y and st == 'finished':
        rep['unchanged'] += 1; continue
    rep['applied'].append({'match': 'm-%d' % mid, 'old': ('%s-%s' % (oa, ob)) if oa is not None else None,
                           'new': '%d-%d' % (x, y), 'sheet_row': ref, 'status_before': st})
    if APPLY:
        db.execute("update matches set score_a=?, score_b=?, status='finished' where id=?", (x, y, mid))
if APPLY:
    db.commit()
rep['skipped'] = {}
for _, reason in skips:
    rep['skipped'][reason] = rep['skipped'].get(reason, 0) + 1
rep['skipped_rows'] = skips[:400]
json.dump(rep, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({'sheet_rows': rep['sheet_rows'], 'applied': len(rep['applied']),
                  'unchanged': rep['unchanged'], 'conflicts': len(rep['conflicts']),
                  'skipped': rep['skipped']}, ensure_ascii=False))
