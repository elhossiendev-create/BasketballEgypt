# -*- coding: utf-8 -*-
"""Merge one duplicate team row into another and leave a redirect behind.

Owner rule (via Main, 19 Dec 2026): a club's duplicate rows are one club; the kept row is the
canonical one, every reference moves to it, and the dropped row's page becomes a redirect.
With --prune-phantom it also drops standings rows the kept team has in groups where it has no
matches at all (those rows come from an import that matched a club name, not from a result).

Usage: merge_teams.py --keep ID --drop ID [--prune-phantom] [--dry]
"""
import io, os, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
ROOT = '/tmp/gm'
args = sys.argv[1:]
def opt(name):
    return int(args[args.index(name) + 1]) if name in args else None
keep, drop = opt('--keep'), opt('--drop')
dry = '--dry' in args
prune = '--prune-phantom' in args
if not keep or not drop:
    sys.exit('usage: merge_teams.py --keep ID --drop ID [--prune-phantom] [--dry]')

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
K = c.execute('select * from teams where id=?', (keep,)).fetchone()
D = c.execute('select * from teams where id=?', (drop,)).fetchone()
if not K or not D:
    sys.exit('team not found')
print('keep %d %s (club %s, slug %s)' % (keep, K['name_ar'], K['club_id'], K['slug']))
print('drop %d %s (club %s, slug %s)' % (drop, D['name_ar'], D['club_id'], D['slug']))

drop_slugs = []
for r in c.execute('select page_slug from team_page_link where team_id=?', (drop,)).fetchall():
    drop_slugs.append(r['page_slug'])
if D['slug']:
    drop_slugs.append(D['slug'])
print('pages to redirect:', drop_slugs)

REFS = [('matches', 'team_a_id'), ('matches', 'team_b_id'), ('group_teams', 'team_id'),
        ('standings', 'team_id'), ('box_scores', 'team_id'), ('rosters', 'team_id'),
        ('players', 'team_id'), ('extra_fixtures', 'team_a_id'), ('extra_fixtures', 'team_b_id'),
        ('fixtures_team_link', 'team_id'), ('team_page_link', 'team_id'), ('podium', 'team_id'),
        ('standing_adjustments', 'team_id'), ('group_carry_over', 'team_id')]
moved = {}
for tbl, col in REFS:
    try:
        n = c.execute('select count(*) from %s where %s=?' % (tbl, col), (drop,)).fetchone()[0]
    except sqlite3.OperationalError:
        continue
    if n:
        moved['%s.%s' % (tbl, col)] = n
print('references to move:', moved or 'none')

if dry:
    sys.exit(0)

# standings: a row for the dropped team in a group the kept team already has is a duplicate
dup_std = c.execute('select group_id from standings where team_id=?', (drop,)).fetchall()
for r in dup_std:
    if c.execute('select 1 from standings where group_id=? and team_id=?', (r['group_id'], keep)).fetchone():
        c.execute('delete from standings where group_id=? and team_id=?', (r['group_id'], drop))

for tbl, col in REFS:
    try:
        c.execute('update %s set %s=? where %s=?' % (tbl, col, col), (keep, drop))
    except sqlite3.OperationalError:
        continue

# the dropped team's page becomes a redirect to the kept team's page
slug_k = K['slug'] or ('tm-%05d' % keep)
slug_d = D['slug'] or ('tm-%05d' % drop)
src = os.path.join(ROOT, 'p', 't-%s.html' % slug_k)
dst = os.path.join(ROOT, 'p', 't-%s.html' % slug_d)
if os.path.exists(src):
    body = io.open(src, encoding='utf8').read()
    title = K['name_ar']
    io.open(dst, 'w', encoding='utf8').write(
        '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
        '<title>%s</title><link rel="canonical" href="t-%s.html">'
        '<meta name="robots" content="noindex,follow">'
        '<meta http-equiv="refresh" content="0;url=t-%s.html"></head>'
        '<body><p>الصفحة اتحدثت: <a href="t-%s.html">%s</a></p></body></html>'
        % (title, slug_k, slug_k, slug_k, title))
    print('redirect written: p/t-%s.html -> t-%s.html' % (slug_d, slug_k))

# every page the dropped row owned redirects to the kept team's page
for r in c.execute('select page_slug from team_page_link where team_id=?', (keep,)).fetchall():
    pass
for extra in drop_slugs:
    fp = os.path.join(ROOT, 'p', extra if extra.startswith('t-') else 't-%s' % extra)
    if not fp.endswith('.html'):
        fp += '.html'
    if os.path.exists(src):
        io.open(fp, 'w', encoding='utf8').write(
            '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<title>%s</title><link rel="canonical" href="t-%s.html">'
            '<meta name="robots" content="noindex,follow">'
            '<meta http-equiv="refresh" content="0;url=t-%s.html"></head>'
            '<body><p>الصفحة اتحدثت: <a href="t-%s.html">%s</a></p></body></html>'
            % (K['name_ar'], slug_k, slug_k, slug_k, K['name_ar']))
        print('redirect written: %s' % os.path.basename(fp))

c.execute('delete from teams where id=?', (drop,))
c.commit()
print('merged %d into %d' % (drop, keep))

if prune:
    rows = c.execute('select group_id from standings where team_id=?', (keep,)).fetchall()
    pruned = []
    for r in rows:
        g = r['group_id']
        n = c.execute('select count(*) from matches where group_id=? and (team_a_id=? or team_b_id=?)',
                      (g, keep, keep)).fetchone()[0]
        if n == 0:
            c.execute('delete from standings where group_id=? and team_id=?', (g, keep))
            pruned.append(g)
    c.commit()
    print('pruned phantom standings rows for team %d in groups %s' % (keep, pruned or 'none'))
