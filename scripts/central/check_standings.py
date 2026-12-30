# -*- coding: utf-8 -*-
"""Fail the build when a standings table on a group page disagrees with the database.

The `standings` table is the source of truth for every group table. For each p/g-<id>.html
that shows a standings table this compares every row against the stored row for that team:
played, won, lost, points and, when the page shows them, for/against/difference. It also
flags a team on the page with no stored row and a stored row the page does not show.

A page that shows a table while the database holds no standings for that group is a
failure too, unless the group is listed in standings_no_db.json with a reason (pages whose
numbers come from an official image and were never stored in the database).

Usage: check_standings.py ROOT [--report]
  --report   print the problems but exit 0 (used while tuning)
"""
import sqlite3, re, sys, os, html, json

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
REPORT = '--report' in sys.argv
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
EXC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'standings_no_db.json')
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

HDR = {'لعب': 'played', 'فوز': 'wins', 'خسارة': 'losses', 'تعادل': 'draws', 'نقاط': 'pts',
       'له': 'pf', 'عليه': 'pa', 'فارق': 'diff', 'الفارق': 'diff',
       'P': 'played', 'W': 'wins', 'L': 'losses', 'Pts': 'pts', 'PF': 'pf', 'PA': 'pa', 'Diff': 'diff'}


def norm(x):
    x = html.unescape(x or '')
    # the group table marks the top four with a promotion arrow (owner via Main, 31 Dec 2026)
    x = x.replace('\u2191', ' ').replace('\u25b2', ' ')
    x = x.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    x = re.sub(r'[\u064B-\u065F\u200e\u200f\u2066-\u2069\u2066\u2069]', '', x)
    x = re.sub(r'[\(\)\[\]«»"\'\-–—]', ' ', x)
    x = re.sub(r'\s+', ' ', x).strip()
    # a standings cell may carry the club-page link label after the team name
    if x.endswith(' النادي'): x = x[:-len(' النادي')].strip()
    return x


exc = {}
if os.path.exists(EXC):
    exc = {int(k): v for k, v in json.load(open(EXC, encoding='utf-8')).items() if not str(k).startswith('_')}

bad = []
warn = []
pages = 0
compared = 0
for f in sorted(os.listdir(ROOT + '/p')):
    m = re.fullmatch(r'g-(\d+)\.html', f)
    if not m:
        continue
    gid = int(m.group(1))
    s = open(ROOT + '/p/' + f, encoding='utf-8', errors='ignore').read()
    tbl = None
    for t in re.findall(r'<table.*?</table>', s, re.S):
        rws = re.findall(r'<tr.*?</tr>', t, re.S)
        if not rws:
            continue
        head = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', rws[0], re.S)]
        if any(h in HDR for h in head) and any(h in ('الفريق', 'Team') for h in head):
            tbl = (head, rws[1:]); break
    if not tbl:
        continue
    head, rws = tbl
    cols = [HDR.get(h) for h in head]
    if 'played' not in cols:
        continue
    pages += 1
    stored = {}
    for r in db.execute("""select s.*,t.name_ar from standings s join teams t on t.id=s.team_id
                           where s.group_id=?""", (gid,)):
        stored[norm(r['name_ar'])] = dict(r)
    if not stored:
        nonzero = False
        for row in rws:
            cells = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip()
                     for c in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
            for i, k in enumerate(cols):
                if k in ('played', 'pts') and i < len(cells):
                    try:
                        if int(re.sub(r'[^\d-]', '', cells[i])) > 0:
                            nonzero = True
                    except ValueError:
                        pass
        if nonzero:
            if gid in exc:
                warn.append((f, 'table has no stored standings rows (%s)' % exc[gid]))
            else:
                bad.append((f, '-', 'table shown but the database has no standings rows for this group'))
        continue
    seen = set()
    for row in rws:
        cells = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip()
                 for c in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
        if len(cells) < len(head):
            continue
        name = None
        for i, h in enumerate(head):
            if h in ('الفريق', 'Team'):
                name = cells[i]; break
        if not name:
            continue
        r = stored.get(norm(name))
        if r is None:
            bad.append((f, name, 'row on the page has no stored standings row'))
            continue
        seen.add(norm(name))
        compared += 1
        for i, k in enumerate(cols):
            if not k:
                continue
            try:
                got = int(re.sub(r'[^\d-]', '', cells[i]))
            except ValueError:
                continue
            want = r.get(k) or 0
            if got != want:
                bad.append((f, name, '%s %d != %d' % (k, got, want)))
    for k, r in stored.items():
        if k not in seen:
            if r['withdrawn']:
                continue      # a withdrawn team is deliberately left off the page
            bad.append((f, r['name_ar'], 'stored row missing from the page'))

# stored tables that lag their own finished results (a round entered after the table was
# computed, or a different points rule) - reported, not failed: the table may follow the
# zone's published sheet, which is a decision for the owner, not for a build step.
drift = []
adj = set(r[0] for r in db.execute('select distinct group_id from standing_adjustments'))
gp = set(r[0] for r in db.execute('select distinct group_id from group_points'))
for gid in [r[0] for r in db.execute('select distinct group_id from standings')]:
    if gid in adj or gid in gp:
        continue
    calc = {}
    alt = {}
    for r in db.execute("""select team_a_id a,team_b_id b,score_a x,score_b y,is_walkover w from matches
                           where group_id=? and status='finished' and score_a is not null and score_b is not null""", (gid,)):
        a, b, x, y = r['a'], r['b'], r['x'], r['y']
        for t in (a, b):
            for box in (calc, alt):
                box.setdefault(t, {'played': 0, 'wins': 0, 'losses': 0, 'pts': 0})['played'] += 1
        if x == y:
            continue
        win, los = (a, b) if x > y else (b, a)
        for box, wo_loser_pts in ((calc, 0), (alt, 1)):
            box[win]['wins'] += 1; box[win]['pts'] += 2
            box[los]['losses'] += 1; box[los]['pts'] += (wo_loser_pts if r['w'] else 1)
    stored = {}
    for r in db.execute('select team_id,played,wins,losses,pts from standings where group_id=?', (gid,)):
        stored[r['team_id']] = {k: (r[k] or 0) for k in ('played', 'wins', 'losses', 'pts')}
    def mismatches(box):
        n = 0
        for t, want in stored.items():
            c = box.get(t)
            if not c:
                continue
            for k in ('played', 'wins', 'losses', 'pts'):
                if want[k] != c[k]:
                    n += 1
        return n
    # the sheet's own points rule varies by zone (a walkover loss earns 1 point in Dakahlia
    # and 0 under the national rule); a table that matches either rule is consistent.
    diffs = min(mismatches(calc), mismatches(alt))
    if diffs:
        drift.append((gid, diffs))
print('standings check: %d group tables, %d rows compared, %d problem(s), %d noted' % (pages, compared, len(bad), len(warn)))
if drift:
    print('  note: %d stored table(s) lag their own finished results: %s'
          % (len(drift), ', '.join('g-%d (%d diffs)' % d for d in drift)))
    print('  note: a table that lags is fixed by scripts/central/recompute_group_standings.py <gid> once its results are confirmed')
for b in bad:
    print('  %s | %s | %s' % b)
for w in warn:
    print('  note: %s | %s' % w)
# Owner via Main (31 Dec 2026): four published tables are the official sheet's numbers and our
# database is missing most of their matches. Recomputing would wipe correct results, so for these
# groups the check is a warning (ALERT + build continues); every other group stays a hard gate.
ADVISORY_GROUPS = {221, 222, 304, 305}
def _gid_of(entry):
    import re as _re
    m = _re.search(r'g-(\d+)\.html', entry[0] or '')
    return int(m.group(1)) if m else None
if bad:
    keep = []
    for b in bad:
        if _gid_of(b) in ADVISORY_GROUPS:
            print('ALERT standings: g-%s table kept as published (official sheet; DB results incomplete) — %s'
                  % (_gid_of(b), b[2]))
        else:
            keep.append(b)
    bad = keep
sys.exit(0 if (REPORT or not bad) else 1)
