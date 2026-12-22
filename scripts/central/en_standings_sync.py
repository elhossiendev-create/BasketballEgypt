# -*- coding: utf-8 -*-
"""Bring the English standings tables in line with the database (the English twin of
sync_group_standings.py, which only knows the Arabic headers).

A group's table on an English page is not rebuilt by the nightly build, so a result entered after
the page was written leaves the English table a match behind. This finds each English standings
table (header: Team P W L PF PA Diff Pts), identifies its group from the teams it lists, recomputes
the table from that group's finished matches (win 2, loss 1; difference, then points for), and
rewrites the numbers and the order. Team cells keep their own links and markup.

Tables whose teams do not match one group exactly are left alone and reported.

Usage: en_standings_sync.py ROOT [--apply] [PAGE ...]
"""
import glob, html, io, os, re, sqlite3, sys, unicodedata

DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
APPLY = '--apply' in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm')
PAGES = args[1:] if args and args[0].startswith('/') else args

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def norm(x):
    x = html.unescape(x or '').strip().lower()
    x = re.sub(r'[\u064B-\u065F\u200e\u200f\u2066-\u2069]', '', x)
    x = x.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    x = re.sub(r'[\(\)\[\]«»"\'\-–—\.]', ' ', x)
    return re.sub(r'\s+', ' ', x).strip()


en2id = {}
for r in c.execute("""SELECT t.id, t.name_ar, COALESCE(NULLIF(t.name_en,''), ne.name_en) en, t.slug
                      FROM teams t LEFT JOIN clubs cl ON cl.id=t.club_id
                      LEFT JOIN names_en ne ON ne.kind='club' AND ne.name_ar=cl.name_ar"""):
    for k in (r['en'], r['name_ar']):
        if k:
            en2id.setdefault(norm(k), r['id'])
slug2id = {r['slug']: r['id'] for r in c.execute("SELECT id,slug FROM teams") if r['slug']}

groups = {}
for g in c.execute("SELECT id FROM groups"):
    teams = frozenset(r['team_id'] for r in c.execute("SELECT team_id FROM group_teams WHERE group_id=?", (g['id'],)))
    if teams:
        groups.setdefault(teams, []).append(g['id'])

TROW = re.compile(r'<tr>(.*?)</tr>', re.S)
TCELL = re.compile(r'<td[^>]*>(.*?)</td>', re.S)
HEAD = re.compile(r'<th[^>]*>([^<]*)</th>', re.S)
TABLE = re.compile(r'<table.*?</table>', re.S)


def cell_text(x):
    return html.unescape(re.sub(r'<[^>]+>', '', x)).strip()


def team_id_of(cell):
    m = re.search(r'href="(?:\.\./)?(?:en/p/)?t-([a-z0-9\-]+)\.html"', cell)
    if m and m.group(1) in slug2id:
        return slug2id[m.group(1)]
    return en2id.get(norm(cell_text(cell)))


def compute(gid):
    S = {}
    for r in c.execute("""SELECT team_a_id a,team_b_id b,score_a sa,score_b sb FROM matches
                          WHERE group_id=? AND status='finished' AND score_a IS NOT NULL""", (gid,)):
        a, b, sa, sb = r['a'], r['b'], r['sa'], r['sb']
        for t in (a, b):
            S.setdefault(t, dict(p=0, w=0, l=0, pf=0, pa=0, pts=0))
        for t in (a, b):
            S[t]['p'] += 1
        S[a]['pf'] += sa; S[a]['pa'] += sb; S[b]['pf'] += sb; S[b]['pa'] += sa
        if sa > sb:
            S[a]['w'] += 1; S[b]['l'] += 1; S[a]['pts'] += 2; S[b]['pts'] += 1
        else:
            S[b]['w'] += 1; S[a]['l'] += 1; S[b]['pts'] += 2; S[a]['pts'] += 1
    order = sorted(S.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pa']), -kv[1]['pf']))
    return order


def fix_table(tbl):
    hdr = [cell_text(x) for x in HEAD.findall(tbl)]
    if 'Team' not in hdr or 'Pts' not in hdr or 'P' not in hdr:
        return tbl, 'not a standings table'
    rows = TROW.findall(tbl)
    body_rows = [r for r in rows if '<td' in r]
    parsed = []
    for r in body_rows:
        cells = TCELL.findall(r)
        if len(cells) < len(hdr):
            return tbl, 'row shape'
        tid = team_id_of(cells[1])
        if not tid:
            return tbl, 'unknown team %r' % cell_text(cells[1])[:30]
        parsed.append((tid, r, cells))
    ids = frozenset(t for t, _, _ in parsed)
    gids = groups.get(ids)
    if not gids:
        return tbl, 'no group with exactly these teams'
    order = compute(gids[0])
    if not order or frozenset(t for t, _ in order) != ids:
        return tbl, 'group results do not cover these teams'
    row_by_team = {t: (r, cells) for t, r, cells in parsed}
    out_rows = []
    for i, (t, d) in enumerate(order, 1):
        r, cells = row_by_team[t]
        vals = [str(i), cells[1], str(d['p']), str(d['w']), str(d['l']), str(d['pf']), str(d['pa']),
                ('%+d' % (d['pf'] - d['pa'])), '<b>%d</b>' % d['pts']]
        new_cells = []
        for j, cell in enumerate(cells):
            style = re.match(r'<td([^>]*)>', cell)
            new_cells.append('<td%s>%s</td>' % (style.group(1) if style else '', vals[j] if j < len(vals) else cell_text(cell)))
        out_rows.append('<tr>%s</tr>' % ''.join(new_cells))
    new_tbl = tbl
    for old, new in zip(body_rows, out_rows):
        new_tbl = new_tbl.replace('<tr>%s</tr>' % old, new, 1)
    return new_tbl, ('changed' if new_tbl != tbl else 'unchanged')


def main():
    pages = PAGES or sorted(glob.glob(ROOT + '/en/p/*.html')) + sorted(glob.glob(ROOT + '/alex-en/p/*.html'))
    changed_pages = skipped = changed_tables = 0
    notes = []
    for rel in pages:
        p = rel if rel.startswith('/') else os.path.join(ROOT, rel)
        s = io.open(p, encoding='utf8', errors='ignore').read()
        if '>Pts<' not in s:
            continue
        orig = s
        for tbl in TABLE.findall(s):
            new, why = fix_table(tbl)
            if why == 'changed':
                s = s.replace(tbl, new, 1)
                changed_tables += 1
            elif why not in ('unchanged', 'not a standings table'):
                skipped += 1
                notes.append('%s: %s' % (os.path.relpath(p, ROOT), why))
        if s != orig:
            changed_pages += 1
            if APPLY:
                io.open(p, 'w', encoding='utf8').write(s)
    print('en_standings_sync: %d pages changed, %d tables changed, %d skipped %s'
          % (changed_pages, changed_tables, skipped, '' if APPLY else '(dry)'))
    for n in notes[:20]:
        print('  skip', n)


if __name__ == '__main__':
    main()
