# -*- coding: utf-8 -*-
"""Bring the English standings tables in line with the database (the English twin of
sync_group_standings.py, which only knows the Arabic headers).

A group's table on an English page is not rebuilt by the nightly build, so a result entered after
the page was written leaves the English table a match behind. This finds each English standings
table (header: Team P W L PF PA Diff Pts), identifies its group from the teams it lists, recomputes
the table from that group's finished matches (win 2, loss 1; difference, then points for), and
rewrites the numbers and the order. Team cells keep their own links and markup.

Which group a table belongs to is decided from the page, not from "the first group with these
teams" (Main, 22 Dec 2026): the page's own tournament must match the group's tournament, and when
the same team set plays in more than one stage (a first and a second round robin, a first and a
second qualifier) the round named by the table's own heading decides. A table that cannot be pinned
down to exactly one group is left alone and reported as REVIEW — never written from a guess.

Tables still on the «محتاج مراجعة» list after the 22 Dec 2026 sweep (left as they are on
purpose, do not guess them):
  * en/p/st-288.html — the «Overall after both rounds» table: it is the sum of both rounds, not one
    group, so it cannot be computed from a single group.
  * alex-en/p/u14-girls.html — two tables whose teams play in both g57 (first round) and g58
    (second round) and the page does not say which round the table belongs to.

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

# English spellings used on the competition pages -> the team's Arabic name in the database.
# Reviewed and approved by Main 22 Dec 2026 (each name was checked against the teams of that same
# competition, not by string similarity). Only names that appear on the pages are listed.
ALIAS = {
    'Al-Maadi': 'المعادي', 'Al-Maadi (A)': 'المعادي (أ)', 'Al-Maadi (B)': 'المعادي (ب)',
    'El Qahera': 'القاهرة', 'El Qahera El Gedida': 'القاهرة الجديدة',
    'El Qahera El Gedida (A)': 'القاهرة الجديدة (أ)', 'El Qahera El Gedida (B)': 'القاهرة الجديدة (ب)',
    'El Daher': 'الظاهر', 'El Nile': 'النيل',
    'Gezira Club': 'الجزيرة', 'Gezira Club (B)': 'الجزيرة (ب)',
    'Madinet Nasr': 'مدينة نصر', 'Madinet Nasr (B)': 'مدينة نصر (ب)',
    'Markaz Shabab El Gezira': 'مركز شباب الجزيرة',
    'Markaz Shabab El Tagamoa El Awal': 'مركز شباب التجمع الاول',
    'Markaz Shabab El Tagamoa El Awal (A)': 'مركز شباب التجمع الاول (أ)',
    'Markaz Shabab El Tagamoa El Awal (B)': 'مركز شباب التجمع الاول (ب)',
    'Markaz Shabab Manshiet El Tahrir': 'مركز شباب منشية التحرير',
    'Markaz Shabab Saqr Quraish': 'مركز شباب صقر قريش',
    'M.Sh. Anfoushi': 'مركز شباب الأنفوشي', 'M.Sh. El Haramein': 'مركز شباب الحرمين',
    'Wadi Degla (El Nakheel)': 'وادي دجلة النخيل', 'Degla Maadi': 'وادي دجلة المعادي',
    'Heliopolis El Shorouk': 'هليوبوليس الشروق', 'Katameya Sayd': 'صيد القطامية',
    'Olympi A': 'الأوليمبي أ', 'Olympi B': 'الأوليمبي ب',
    'Tram': 'الترام السكندري', 'Tram B': 'الترام ب',
    'Ittihad A': 'الاتحاد السكندري أ', 'Ittihad B': 'الاتحاد السكندري ب',
}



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

id2row = {r['id']: r for r in c.execute("SELECT id,name_ar FROM teams")}
groups = {}
for g in c.execute("SELECT id FROM groups"):
    teams = frozenset(r['team_id'] for r in c.execute("SELECT team_id FROM group_teams WHERE group_id=?", (g['id'],)))
    if teams:
        groups.setdefault(teams, []).append(g['id'])

# stage / group metadata: which tournament a stage belongs to, a stage's Arabic name, a group's
# stage and ordinal. Used to place a table on the page it sits on, not on the first group it fits.
STAGE_TOURN = {r['id']: r['tournament_id'] for r in c.execute("SELECT id,tournament_id FROM stages")}
STAGE_NAME = {r['id']: (r['name_ar'] or '') for r in c.execute("SELECT id,name_ar FROM stages")}
G_STAGE = {r['id']: r['stage_id'] for r in c.execute("SELECT id,stage_id FROM groups")}
G_ORD = {r['id']: r['ordinal'] for r in c.execute("SELECT id,ordinal FROM groups")}


def fmt_gids(gids):
    out = []
    for g in gids:
        st = G_STAGE.get(g)
        out.append('g%s (%s)' % (g, STAGE_NAME.get(st, '?')))
    return ', '.join(out)


def page_tournament(s):
    """The tournament the page is about, from the stage and group pages it links to."""
    tids = set()
    for m in re.finditer(r'(?:\.\./)*(?:en/p/|p/)?st-(\d+)\.html', s):
        t = STAGE_TOURN.get(int(m.group(1)))
        if t:
            tids.add(t)
    if len(tids) == 1:
        return tids.pop()
    tids = set()
    for m in re.finditer(r'(?:\.\./)*(?:en/p/|p/)?g-(\d+)\.html', s):
        t = STAGE_TOURN.get(G_STAGE.get(int(m.group(1))))
        if t:
            tids.add(t)
    return tids.pop() if len(tids) == 1 else None


HEADING = re.compile(r'<h[1-4][^>]*>(.*?)</h[1-4]>', re.S)
AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def heading_context(s, pos, n=3):
    """The headings above a table: the table's own section tells us which round it belongs to."""
    hs = HEADING.findall(s[:pos])
    txt = [re.sub(r'<[^>]+>', ' ', h).strip() for h in hs[-n:]]
    return ' / '.join(t for t in txt if t)


def _round_one(t):
    if re.search(r'overall|both rounds|combined|after both|total|المجموع(?!ه)|الاجمالي|الدورين', t):
        return 'combined'
    if re.search(r'second|round two|round 2|2nd|الثاني', t):
        return 'second'
    if re.search(r'first|round one|round 1|1st|الاول', t):
        return 'first'
    return None


def round_of(ctx):
    """Which round the table's own section names. The heading closest to the table wins: a table
    under «Round one» inside a page that also says «First combined round» higher up is round one."""
    for part in reversed([p for p in (ctx or '').split(' / ') if p.strip()]):
        t = norm(part).translate(AR_DIGITS)
        # «المجموعة الأولى» is a group number, not the first round (but «الدورة المجمعة» is a round)
        t = re.sub(r'المجموعه\s*(?:\d+|الاولي|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|التاسع|العاشر)', ' ', t)
        r = _round_one(t)
        if r:
            return r
    return None


def ordinal_of(ctx):
    for part in reversed([p for p in (ctx or '').split(' / ') if p.strip()]):
        t = norm(part).translate(AR_DIGITS)
        m = re.search(r'(?:group|المجموعه)\s*(\d+)', t)
        if m:
            return int(m.group(1))
    return None


def db_rank(gid, ids):
    """The order the database already ranks this group in, when it covers exactly these teams.

    The DB `standings` rows are computed by the site's own pipeline with the owner's tie rule
    (head-to-head first, then overall difference). Sorting on difference alone would overturn a
    head-to-head result: on Alexandria U14 boys group 23 the DB ranks Wadi Degla 7th and El
    Montasser 8th (both 9 points) while a difference-only sort puts El Montasser first.
    """
    rows = c.execute("SELECT team_id, rank FROM standings WHERE group_id=?", (gid,)).fetchall()
    m = {r['team_id']: r['rank'] for r in rows if r['rank'] is not None}
    if m and set(m) == set(ids):
        return [t for t, _ in sorted(m.items(), key=lambda kv: kv[1])]
    return None


def pick_group(ids, ctx, tour):
    """Exactly one group for this table, or None with the reason it stays untouched."""
    cands = list(groups.get(frozenset(ids)) or [])
    if not cands:
        return None, 'no group with exactly these teams'
    rnd = round_of(ctx)
    if rnd == 'combined':
        return None, 'REVIEW: combined table across rounds (%s)' % fmt_gids(cands)
    narrowed = cands
    if tour:
        same = [g for g in narrowed if STAGE_TOURN.get(G_STAGE.get(g)) == tour]
        if same:
            narrowed = same
        else:
            return None, 'REVIEW: the only group for these teams is in another tournament (%s)' % fmt_gids(narrowed)
    if len(narrowed) > 1 and rnd in ('first', 'second'):
        want = 'الثاني' if rnd == 'second' else 'الاول'
        f = [g for g in narrowed if want in norm(STAGE_NAME.get(G_STAGE.get(g), ''))]
        if f:
            narrowed = f
    if len(narrowed) > 1:
        o = ordinal_of(ctx)
        if o:
            f = [g for g in narrowed if G_ORD.get(g) == o]
            if f:
                narrowed = f
    if len(narrowed) == 1:
        return narrowed[0], 'ok'
    return None, 'REVIEW: ambiguous team set (%s)' % fmt_gids(narrowed)

TROW = re.compile(r'<tr>(.*?)</tr>', re.S)
TCELL = re.compile(r'<td[^>]*>(.*?)</td>', re.S)
TDFULL = re.compile(r'<td[^>]*>.*?</td>', re.S)
HEAD = re.compile(r'<th[^>]*>([^<]*)</th>', re.S)
TABLE = re.compile(r'<table.*?</table>', re.S)


def cell_text(x):
    return html.unescape(re.sub(r'<[^>]+>', '', x)).strip()


def resolve_in_group(name, known, n_rows):
    """Map an English page name to the one member of the table's group it must be.

    The group is the one that holds every team the table's links already resolved and has exactly
    as many members as the table has rows; the Arabic name comes from ALIAS. Anything that does not
    land on exactly one free member of that group is left unresolved (and reported).
    """
    want = ALIAS.get(name)
    if not want:
        return None
    hits = set()
    for ts, gids in groups.items():
        if len(ts) < n_rows or not known <= ts:
            continue
        # group_teams can still point at a team row that no longer exists (613, 657 on 22 Dec);
        # such a member can never be resolved, so it is ignored instead of raising KeyError.
        free = [t for t in ts if t not in known and t in id2row]
        hit = [t for t in free if norm(id2row[t]['name_ar']) == norm(want)]
        if len(hit) == 1:
            hits.add(hit[0])
    return hits.pop() if len(hits) == 1 else None


def team_id_of(cell):
    m = re.search(r'href="(?:\.\./)?(?:en/p/)?t-([a-z0-9\-]+)\.html"', cell)
    if m and m.group(1) in slug2id:
        return slug2id[m.group(1)]
    return en2id.get(norm(cell_text(cell)))


def compute(gid):
    S = {}
    for r in c.execute("""SELECT team_a_id a,team_b_id b,score_a sa,score_b sb,is_walkover w FROM matches
                          WHERE group_id=? AND status='finished' AND score_a IS NOT NULL""", (gid,)):
        a, b, sa, sb = r['a'], r['b'], r['sa'], r['sb']
        for t in (a, b):
            S.setdefault(t, dict(p=0, w=0, l=0, pf=0, pa=0, pts=0))
        for t in (a, b):
            S[t]['p'] += 1
        S[a]['pf'] += sa; S[a]['pa'] += sb; S[b]['pf'] += sb; S[b]['pa'] += sa
        # scoring rule in scoring_rules: a win is 2, a loss 1 — but a walkover loss scores 0
        loser_pts = 0 if r['w'] else 1
        if sa > sb:
            S[a]['w'] += 1; S[b]['l'] += 1; S[a]['pts'] += 2; S[b]['pts'] += loser_pts
        else:
            S[b]['w'] += 1; S[a]['l'] += 1; S[b]['pts'] += 2; S[a]['pts'] += loser_pts
    order = sorted(S.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pa']), -kv[1]['pf']))
    return order


IDS_CACHE = {}


def table_ids(tbl):
    """The team ids a standings table lists (None when it is not one / cannot be resolved)."""
    if tbl in IDS_CACHE:
        return IDS_CACHE[tbl]
    res = (None, None)
    hdr = [cell_text(x) for x in HEAD.findall(tbl)]
    if 'Team' not in hdr or 'Pts' not in hdr or 'P' not in hdr:
        res = (None, 'not a standings table')
    elif 'PF' not in hdr or 'PA' not in hdr:
        res = (None, 'no PF/PA columns')
    else:
        rows = [r for r in TROW.findall(tbl) if '<td' in r]
        cells = [TCELL.findall(r) for r in rows]
        if any(len(cs) < len(hdr) for cs in cells):
            res = (None, 'row shape')
        else:
            known = frozenset(t for t in (team_id_of(cs[1]) for cs in cells) if t)
            ids = set()
            why = None
            for cs in cells:
                tid = team_id_of(cs[1]) or resolve_in_group(cell_text(cs[1]), known, len(cells))
                if not tid:
                    why = 'unknown team %r' % cell_text(cs[1])[:30]
                    break
                ids.add(tid)
            res = (None, why) if why else (frozenset(ids), None)
    IDS_CACHE[tbl] = res
    return res


def same_value(have, want):
    def k(x):
        x = re.sub(r'<[^>]+>', '', str(x))
        x = re.sub(r'[\u200e\u200f\u2066-\u2069]', '', x)
        return x.replace('+', '').strip()
    return k(have) == k(want)


def fix_table(tbl, ctx='', tour=None):
    _ids, early = table_ids(tbl)
    if early:
        return tbl, early
    hdr = [cell_text(x) for x in HEAD.findall(tbl)]
    if 'Team' not in hdr or 'Pts' not in hdr or 'P' not in hdr:
        return tbl, 'not a standings table'
    # A table with no PF/PA columns has fewer cells than the values below; writing them anyway
    # would put points-for in the Diff cell and points-against in the Pts cell (seen 22 Dec on
    # en/p/c-alex-u18-girls.html). Such a table is left alone.
    if 'PF' not in hdr or 'PA' not in hdr:
        return tbl, 'no PF/PA columns'
    rows = TROW.findall(tbl)
    body_rows = [r for r in rows if '<td' in r]
    parsed = []
    known = frozenset(t for t in (team_id_of(TCELL.findall(r)[1]) for r in body_rows if len(TCELL.findall(r)) >= len(hdr)) if t)
    for r in body_rows:
        cells = TCELL.findall(r)
        if len(cells) < len(hdr):
            return tbl, 'row shape'
        tid = team_id_of(cells[1])
        if not tid:
            tid = resolve_in_group(cell_text(cells[1]), known, len(body_rows))
        if not tid:
            return tbl, 'unknown team %r' % cell_text(cells[1])[:30]
        parsed.append((tid, r, cells))
    ids = frozenset(t for t, _, _ in parsed)
    gid, why = pick_group(ids, ctx, tour)
    if gid is None:
        return tbl, why
    order = compute(gid)
    if not order or frozenset(t for t, _ in order) != ids:
        return tbl, 'group results do not cover these teams'
    ranked = db_rank(gid, ids)
    if ranked:
        stats = dict(order)
        order = [(t, stats[t]) for t in ranked]
    # never write a table whose numbers disagree with the DB standings row for that team: the
    # mismatch would mean the walkover/tie rules were applied differently somewhere.
    dbrows = {r['team_id']: r for r in c.execute("SELECT * FROM standings WHERE group_id=?", (gid,))}
    for t, d in order:
        r = dbrows.get(t)
        if not r:
            continue
        if (r['played'], r['wins'], r['losses'], r['pf'], r['pa'], r['pts']) != (d['p'], d['w'], d['l'], d['pf'], d['pa'], d['pts']):
            _r = id2row.get(t)
            return tbl, 'REVIEW: numbers disagree with DB standings for team %s' % (_r['name_ar'] if _r is not None else t)
    row_by_team = {t: (r, cells) for t, r, cells in parsed}
    out_rows = []
    for i, (t, d) in enumerate(order, 1):
        r, cells = row_by_team[t]
        vals = [str(i), cells[1], str(d['p']), str(d['w']), str(d['l']), str(d['pf']), str(d['pa']),
                ('%+d' % (d['pf'] - d['pa'])), '<b>%d</b>' % d['pts']]
        full = TDFULL.findall(r)
        new_cells = []
        for j, cell in enumerate(cells):
            style = re.match(r'<td([^>]*)>', cell)
            want = vals[j] if j < len(vals) else cell_text(cell)
            # a cell whose value is already right keeps its own markup (the direction marks and
            # the '+/-' spelling on Diff are formatting, not a wrong number — rewriting them
            # churned 60+ tables a night and hid the handful of real fixes)
            if same_value(cell_text(cell), want) and j < len(full):
                new_cells.append(full[j])
            else:
                new_cells.append('<td%s>%s</td>' % (style.group(1) if style else '', want))
        out_rows.append('<tr>%s</tr>' % ''.join(new_cells))
    new_tbl = tbl
    for old, new in zip(body_rows, out_rows):
        new_tbl = new_tbl.replace('<tr>%s</tr>' % old, new, 1)
    return new_tbl, ('changed' if new_tbl != tbl else 'unchanged')


def main():
    pages = PAGES or sorted(glob.glob(ROOT + '/en/p/*.html')) + sorted(glob.glob(ROOT + '/alex-en/p/*.html'))
    changed_pages = skipped = changed_tables = 0
    notes = []
    touched = []
    for rel in pages:
        p = rel if rel.startswith('/') else os.path.join(ROOT, rel)
        s = io.open(p, encoding='utf8', errors='ignore').read()
        if '>Pts<' not in s:
            continue
        orig = s
        tour = page_tournament(s)
        if not tour:
            # these pages carry no stage/group links, so the tournament comes from the tables
            # themselves: the competition most of them belong to (one stray table from another
            # competition must not drag the page there).
            votes = {}
            for m in TABLE.finditer(s):
                ids, _ = table_ids(m.group(0))
                cands = list(groups.get(ids) or []) if ids else []
                for g in cands:
                    t = STAGE_TOURN.get(G_STAGE.get(g))
                    if t:
                        votes[t] = votes.get(t, 0.0) + 1.0 / len(cands)
            if votes:
                best = max(votes, key=votes.get)
                if votes[best] >= 1.5:
                    tour = best
        out = []
        last = 0
        for m in TABLE.finditer(s):
            tbl = m.group(0)
            new, why = fix_table(tbl, heading_context(s, m.start()), tour)
            if why == 'changed':
                out.append(s[last:m.start()])
                out.append(new)
                last = m.end()
                changed_tables += 1
            elif why not in ('unchanged', 'not a standings table'):
                skipped += 1
                notes.append('%s: %s' % (os.path.relpath(p, ROOT), why))
        out.append(s[last:])
        s = ''.join(out)
        if s != orig:
            changed_pages += 1
            touched.append(os.path.relpath(p, ROOT))
            if APPLY:
                io.open(p, 'w', encoding='utf8').write(s)
    print('en_standings_sync: %d pages changed, %d tables changed, %d skipped %s'
          % (changed_pages, changed_tables, skipped, '' if APPLY else '(dry)'))
    for t in touched:
        print('  page', t)
    for n in notes:
        if n.split(': ', 1)[-1].startswith('REVIEW'):
            print('  review', n)


if __name__ == '__main__':
    main()
