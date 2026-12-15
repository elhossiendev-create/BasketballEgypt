# -*- coding: utf-8 -*-
"""Strict Dakahlia/Damietta sheet sync v2.

Matching key = tournament (age+gender) + date + both teams, where a team name is
resolved *inside that tournament* after normalisation (نادى/نادي, م ش, hamza, ى/ي, ة/ه,
spaces, أ/ب/ج/د branch suffix kept). If a name still points at more than one team in
the tournament, the DB match itself disambiguates; if it still does not, the row is
rejected. No row is ever guessed.

Usage: dk_sync_strict2.py CSV [--db PATH] [--apply] [--out report.json]
"""
import csv, json, os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from team_name_norm import keys

CSV = sys.argv[1]
DB = '/tmp/central/multi_v3.db'; OUT = '/tmp/dk_sync_strict2.json'; APPLY = '--apply' in sys.argv
for i, a in enumerate(sys.argv):
    if a == '--db': DB = sys.argv[i + 1]
    if a == '--out': OUT = sys.argv[i + 1]

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

teams = {}                      # norm key -> set(team id)
tname = {}                      # team id -> name
for r in db.execute('select id, name_ar from teams'):
    tname[r['id']] = r['name_ar']
    for k in keys(r['name_ar']):
        teams.setdefault(k, set()).add(r['id'])

tour_of = {}                    # team id -> set(tournament id)
for r in db.execute('select tournament_id, team_a_id, team_b_id from matches'):
    for t in (r['team_a_id'], r['team_b_id']):
        if t: tour_of.setdefault(t, set()).add(r['tournament_id'])

def candidates(name):
    out = set()
    for k in keys(name):
        out |= teams.get(k, set())
    return out

# (age, gender) -> tournament id, Dakahlia/Damietta only
T = {}
for r in db.execute("""select t.id, a.name_ar from tournaments t join age_groups a on a.id=t.age_group_id
                       where t.name_ar like '%دقهلية%'"""):
    nm = r['name_ar']
    if 'رجال' in nm:                      # men's first division (Dakahlia/Damietta)
        T[('رجال', 'مجمعة')] = r['id']
        continue
    digits = ''.join(ch for ch in nm.split('سنة')[0] if ch.isdigit())
    gender = 'بنات' if ('ناشئات' in nm or 'شابات' in nm or 'إناث' in nm) else 'بنين'
    if digits:
        T[(digits, gender)] = r['id']

rows = list(csv.reader(open(CSV, encoding='utf8')))[1:]
rep = {'sheet_rows': 0, 'applied': [], 'conflicts': [], 'unchanged': 0,
       'skipped': {}, 'skipped_rows': [], 'resolved': 0}
buckets = {}
skips = []

def skip(ref, reason, extra=None):
    skips.append((ref, reason))
    if extra: rep.setdefault('details', []).append({'row': ref, 'reason': reason, **extra})

for n, r in enumerate(rows, start=2):
    if len(r) < 15: continue
    date = (r[2] or '').strip()[:10]
    a, b = (r[3] or '').strip(), (r[4] or '').strip()
    sa, sb = (r[7] or '').strip(), (r[8] or '').strip()
    stage = (r[13] or '').strip(); cat = (r[14] or '').strip()
    if not (date[:4] == '2026' and a and b): continue
    rep['sheet_rows'] += 1
    ref = 'row%d' % n
    _post = ('مؤجل' in sa) or ('مؤجل' in sb) or ('مؤجلة' in sa) or ('مؤجلة' in sb)
    if not (sa.isdigit() and sb.isdigit()) and not _post:
        skip(ref, 'score missing in sheet', {'date': date, 'a': a, 'b': b}); continue
    tid = T.get((stage, cat))
    if not tid:
        skip(ref, 'stage/category not mappable', {'date': date, 'a': a, 'b': b, 'stage': stage, 'cat': cat}); continue
    ca, cb = candidates(a), candidates(b)
    if not ca:
        skip(ref, 'team name not in DB', {'date': date, 'a': a, 'b': b, 'missing': [a]}); continue
    if not cb:
        skip(ref, 'team name not in DB', {'date': date, 'a': a, 'b': b, 'missing': [b]}); continue
    ia = {t for t in ca if tid in tour_of.get(t, ())} or ca
    ib = {t for t in cb if tid in tour_of.get(t, ())} or cb
    if not (ia & {t for t in ca if tid in tour_of.get(t, ())}):
        skip(ref, 'team not in this tournament', {'date': date, 'a': a, 'b': b, 'missing': [a]}); continue
    if not (ib & {t for t in cb if tid in tour_of.get(t, ())}):
        skip(ref, 'team not in this tournament', {'date': date, 'a': a, 'b': b, 'missing': [b]}); continue
    hits = []
    for x in ia:
        for y in ib:
            for m in db.execute("""select id, team_a_id, score_a, score_b, status from matches
                                   where tournament_id=? and match_date=?
                                     and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                                (tid, date, x, y, y, x)):
                if m['id'] not in [h['id'] for h in hits]:
                    hits.append(m)
    if not hits:
        skip(ref, 'no DB match on that date', {'date': date, 'a': a, 'b': b, 'stage': stage, 'cat': cat}); continue
    if len(hits) > 1:
        # a cancelled duplicate row never wins over the live one
        live = [h for h in hits if h['status'] != 'cancelled']
        if len(live) == 1:
            hits = live
        else:
            skip(ref, 'multiple DB matches', {'date': date, 'a': a, 'b': b, 'matches': ['m-%d' % h['id'] for h in hits]}); continue
    m = hits[0]
    rep['resolved'] += 1
    if _post:
        # the committee sheet marks the fixture postponed: status only, never a score
        if m['status'] != 'postponed':
            db.execute("update matches set status='postponed', score_a=NULL, score_b=NULL where id=?", (m['id'],))
            rep.setdefault('postponed', []).append({'match': 'm-%d' % m['id'], 'was': m['status'], 'sheet_row': ref})
        continue
    x, y = int(sa), int(sb)
    if m['team_a_id'] not in ia:      # sheet listed them the other way round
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
for _, reason in skips:
    rep['skipped'][reason] = rep['skipped'].get(reason, 0) + 1
rep['skipped_rows'] = skips
json.dump(rep, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({'sheet_rows': rep['sheet_rows'], 'applied': len(rep['applied']),
                  'unchanged': rep['unchanged'], 'conflicts': len(rep['conflicts']),
                  'skipped': rep['skipped']}, ensure_ascii=False))
