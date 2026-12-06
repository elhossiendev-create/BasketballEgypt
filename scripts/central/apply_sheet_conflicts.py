# -*- coding: utf-8 -*-
"""Apply the committee-sheet scores to the matches that sheet_entry reported as REAL-CONFLICT.

User decision: the sheet is the official source (1/12/2026). Old DB values are written to
/tmp/central/sheet_conflicts_applied_<date>.json so the change is reversible.

Usage: apply_sheet_conflicts.py [--dry]
"""
import ast, json, re, sqlite3, datetime, sys, shutil

DRY = '--dry' in sys.argv
LOG = '/tmp/sheet_out.txt'


def norm(s):
    if not s:
        return None
    s = re.sub(r'^(نادى|نادي)\s+', '', s.strip())
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s)


ALIAS = {'الموهوبين': 'موهوبين الدقهليه'}


def key_of(n):
    n = norm(n)
    return ALIAS.get(n, n)


rows = []
for line in open(LOG, encoding='utf8'):
    line = line.strip()
    if 'REAL-CONFLICT' not in line:
        continue
    i = line.find('(')
    t = ast.literal_eval(line[i:])
    # ('REAL-CONFLICT', tid, date, teamA, sA, sB, teamB, 'DB has ...')
    rows.append(t)
print('conflicts parsed:', len(rows))

db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
log = []
applied = 0
for _, tid, d, tA, sA, sB, tB, dbdesc in rows:
    ka, kb = key_of(tA), key_of(tB)
    cand = db.execute("""select m.id,m.match_date,m.score_a,m.score_b,m.is_walkover,ta.name_ar na,tb.name_ar nb
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where m.tournament_id=? and m.match_date=? and m.status='finished'""", (tid, d)).fetchall()
    hit = [m for m in cand if {key_of(m['na']), key_of(m['nb'])} == {ka, kb}]
    if len(hit) != 1:
        print('  SKIP (matched %d): %s %s %s-%s %s' % (len(hit), d, tA, sA, sB, tB))
        continue
    m = hit[0]
    if m['is_walkover']:
        print('  SKIP walkover (انسحاب رسمي): m%d %s %s %s-%s %s' % (m['id'], d, m['na'], m['score_a'], m['score_b'], m['nb']))
        continue
    fa, fb = (sA, sB) if key_of(m['na']) == ka else (sB, sA)
    if (m['score_a'], m['score_b']) == (fa, fb):
        continue
    log.append({'match_id': m['id'], 'tournament': tid, 'date': d, 'team_a': m['na'], 'team_b': m['nb'],
                'old': [m['score_a'], m['score_b']], 'new': [fa, fb], 'sheet_desc': dbdesc})
    if not DRY:
        db.execute("update matches set score_a=?, score_b=? where id=?", (fa, fb, m['id']))
    applied += 1
    print('  m%d %s: %s %s-%s %s -> %d-%d' % (m['id'], d, m['na'], m['score_a'], m['score_b'], m['nb'], fa, fb))

if not DRY:
    db.commit()
    out = '/tmp/central/sheet_conflicts_applied_%s.json' % datetime.date.today().isoformat()
    old = []
    try:
        old = json.load(open(out, encoding='utf8'))
    except Exception:
        pass
    json.dump(old + log, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('log:', out)
print('applied', applied, '(dry)' if DRY else '')
