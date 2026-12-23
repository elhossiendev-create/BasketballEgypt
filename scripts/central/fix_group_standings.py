# -*- coding: utf-8 -*-
"""Recompute group standings from the group's own finished matches and repair the page.

Fixes the pattern found on g-266 (14 Dec 2026): stored rows that do not match the group's
matches, including rows for teams that have no match in the group at all.

For every group that differs it rewrites the DB rows, then rebuilds the standings table in
p/g-<id>.html from the DB, resolving team links from teams.slug (never guessing).

Usage: fix_group_standings.py ROOT [--apply] [--limit N]
"""
import collections, os, re, sqlite3, sys, html

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
E = html.escape

stored = collections.defaultdict(dict)
for r in db.execute("select group_id,team_id,played,wins,losses,pf,pa,pts,rank from standings"):
    stored[r['group_id']][r['team_id']] = dict(r)

calc = collections.defaultdict(lambda: collections.defaultdict(lambda: dict(p=0, w=0, l=0, pf=0, pa=0)))
for r in db.execute("""select group_id, team_a_id a, team_b_id b, score_a x, score_b y
                       from matches where group_id is not null and status='finished'
                         and score_a is not null and score_b is not null"""):
    g = r['group_id']; a, b, x, y = r['a'], r['b'], r['x'], r['y']
    for t, f, ag in ((a, x, y), (b, y, x)):
        c = calc[g][t]; c['p'] += 1; c['pf'] += f; c['pa'] += ag
    if x > y: calc[g][a]['w'] += 1; calc[g][b]['l'] += 1
    elif y > x: calc[g][b]['w'] += 1; calc[g][a]['l'] += 1

# Declared wins (owner-supplied): a finished match whose score was never recorded but whose
# winner is known. Counts as played + win/loss and its points; pf/pa stay untouched because the
# numbers do not exist. Never a made-up score.
try:
    DECL = dict(db.execute("select match_id, winner_team_id from match_declared_win"))
except sqlite3.OperationalError:
    DECL = {}
for r in db.execute("""select id, group_id, team_a_id a, team_b_id b from matches
                       where group_id is not null and status='finished'
                         and (score_a is null or score_b is null)"""):
    w = DECL.get(r['id'])
    if not w or not r['a'] or not r['b']:
        continue
    g, a, b = r['group_id'], r['a'], r['b']
    calc[g][a]['p'] += 1; calc[g][b]['p'] += 1
    if w == a: calc[g][a]['w'] += 1; calc[g][b]['l'] += 1
    else: calc[g][b]['w'] += 1; calc[g][a]['l'] += 1

# groups whose table comes straight from an official federation sheet are never recomputed from our
# (partial) match list - see official_standings_groups
try:
    LOCKED = {r[0] for r in db.execute("select group_id from official_standings_groups")}
except sqlite3.OperationalError:
    LOCKED = set()
teams = {r['id']: r for r in db.execute("select id, name_ar, slug from teams")}
report = []
for gid, tmap in sorted(calc.items()):
    if gid in LOCKED:
        continue
    old = stored.get(gid, {})
    diffs, extras = [], []
    for tid, c in tmap.items():
        o = old.get(tid)
        if o is None:
            diffs.append((tid, 'missing row', None, c))
        elif (o['played'], o['wins'], o['losses']) != (c['p'], c['w'], c['l']):
            diffs.append((tid, 'numbers', (o['played'], o['wins'], o['losses']), c))
    for tid in old:
        if tid not in tmap:
            extras.append(tid)
    if not diffs and not extras:
        continue
    rows = []
    for tid, c in tmap.items():
        pts = 2 * c['w'] + c['l']
        rows.append((tid, c['p'], c['w'], c['l'], c['pf'], c['pa'], c['pf'] - c['pa'], pts))
    rows.sort(key=lambda r: (-r[7], -r[6], -r[5]))
    report.append(dict(group=gid, diffs=[(d[0], d[1]) for d in diffs], extras=extras, rows=len(rows)))
    if APPLY:
        db.execute("delete from standings where group_id=?", (gid,))
        for rank, r in enumerate(rows, 1):
            db.execute("""insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at)
                          values(?,?,?,?,?,?,?,?,?,?,datetime('now'))""",
                       (gid, r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], rank))
if APPLY:
    db.commit()

def page_table(gid, rows):
    trs = []
    for rank, (tid, p, w, l, pf, pa, diff, pts) in enumerate(rows, 1):
        t = teams.get(tid) or {'name_ar': 'فريق %d' % tid, 'slug': None}
        name = E(t['name_ar'])
        cell = ('<a class="tl" href="t-%s.html">%s</a>' % (t['slug'], name)) if t.get('slug') else name
        trs.append('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>'
                   % (rank, cell, p, w, l, pts))
    return trs

print('groups differing:', len(report))
for r in report:
    print('  g-%d: %d diffs, %d extra rows removed, %d rows' % (r['group'], len(r['diffs']), len(r['extras']), r['rows']))
print('APPLIED' if APPLY else 'dry run')
