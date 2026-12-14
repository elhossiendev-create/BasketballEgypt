# -*- coding: utf-8 -*-
"""Match the Dakahlia/Damietta committee sheet to the DB and write a run report.

Report answers, per sheet row: did it match a DB match, and if not why
(team name not in DB / date not in DB / score missing in sheet).
Never guesses: an unmatched name is reported, not created.

Usage: dk_sync_report.py CSV [--db PATH] [--apply] [--out report.json]
"""
import csv, json, os, sqlite3, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from team_name_norm import norm, keys

CSV = sys.argv[1]
DB = '/tmp/central/multi_v3.db'
OUT = '/tmp/dk_sync_report.json'
APPLY = '--apply' in sys.argv
for i, a in enumerate(sys.argv):
    if a == '--db':
        DB = sys.argv[i + 1]
    if a == '--out':
        OUT = sys.argv[i + 1]

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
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

rows = list(csv.reader(open(CSV, encoding='utf8')))
rep = {'sheet_rows': 0, 'matched': 0, 'applied': 0, 'failed': [], 'updated': []}
for r in rows[1:]:
    if len(r) < 9:
        continue
    date = (r[2] or '').strip()[:10]
    a, b = (r[3] or '').strip(), (r[4] or '').strip()
    sa, sb = (r[7] or '').strip(), (r[8] or '').strip()
    if not date or not a or not b:
        continue
    rep['sheet_rows'] += 1
    ia, ea = find_team(a)
    ib, eb = find_team(b)
    if not ia or not ib:
        rep['failed'].append({'date': date, 'a': a, 'b': b,
                              'reason': 'team name not in DB',
                              'missing': [n for n, i, e in ((a, ia, ea), (b, ib, eb)) if not i]})
        continue
    m = db.execute("""select id, score_a, score_b, status from matches
                      where match_date=? and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                   (date, ia, ib, ib, ia)).fetchone()
    if not m:
        rep['failed'].append({'date': date, 'a': a, 'b': b, 'reason': 'no DB match on that date'})
        continue
    if not sa.isdigit() or not sb.isdigit():
        rep['failed'].append({'date': date, 'a': a, 'b': b, 'reason': 'score missing in sheet'})
        continue
    rep['matched'] += 1
    # orient the sheet score to the DB's team order
    x, y = int(sa), int(sb)
    if m['team_a_id'] if 'team_a_id' in m.keys() else False:
        pass
    swap = db.execute('select team_a_id from matches where id=?', (m['id'],)).fetchone()[0] != ia
    if swap:
        x, y = y, x
    if m['score_a'] == x and m['score_b'] == y and m['status'] == 'finished':
        continue
    if APPLY:
        db.execute("update matches set score_a=?, score_b=?, status='finished' where id=?", (x, y, m['id']))
        rep['applied'] += 1
        rep['updated'].append({'match': 'm-%d' % m['id'], 'score': '%d-%d' % (x, y)})
if APPLY:
    db.commit()
json.dump(rep, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in rep.items()}, ensure_ascii=False))
print('report ->', OUT)
