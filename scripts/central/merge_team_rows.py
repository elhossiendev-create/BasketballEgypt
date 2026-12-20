# -*- coding: utf-8 -*-
"""Merge one team row into another (owner 20 Dec 2026: «الجياد» -> «أصحاب الجياد»).

Every match of the source row moves to the target row; a match that already exists on the target
(same tournament, date and pairing after the merge) is dropped instead of duplicated, and its old
match page is turned into a redirect stub so the link still answers 200. The source team row stays
in the database with no matches and its page becomes a redirect stub too.
Usage: merge_team_rows.py --from ID --to ID [--apply]
"""
import io, os, sqlite3, sys
from collections import defaultdict

ROOT = '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
args = sys.argv
SRC = int(args[args.index('--from') + 1]); DST = int(args[args.index('--to') + 1])
APPLY = '--apply' in args

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
src = db.execute('select id,name_ar,slug,club_id from teams where id=?', (SRC,)).fetchone()
dst = db.execute('select id,name_ar,slug,club_id from teams where id=?', (DST,)).fetchone()
print('merge %s (%s) -> %s (%s)' % (SRC, src['name_ar'], DST, dst['name_ar']))
rows = [dict(r) for r in db.execute(
    'select id,tournament_id,match_date,team_a_id a,team_b_id b,score_a,score_b from matches where team_a_id=? or team_b_id=?', (SRC, SRC))]
targets = defaultdict(list)
for r in db.execute('select id,tournament_id,match_date,team_a_id a,team_b_id b from matches where team_a_id=? or team_b_id=?', (DST, DST)):
    targets[(r['tournament_id'], r['match_date'], frozenset((r['a'], r['b'])))].append(r['id'])
keep, drop = [], []
for r in rows:
    a, b = (DST if r['a'] == SRC else r['a']), (DST if r['b'] == SRC else r['b'])
    hit = targets.get((r['tournament_id'], r['match_date'], frozenset((a, b))))
    (drop if hit else keep).append((r, a, b, hit[0] if hit else None))
print('move %d, drop as duplicate %d' % (len(keep), len(drop)))
for r, a, b, dup in drop:
    print('   drop m-%d (dup of m-%d) %s %s' % (r['id'], dup, r['match_date'], r['tournament_id']))
if APPLY:
    for r, a, b, dup in keep:
        db.execute('update matches set team_a_id=?, team_b_id=? where id=?', (a, b, r['id']))
    for r, a, b, dup in drop:
        db.execute('delete from matches where id=?', (r['id'],))
    # the club's other squads follow the same club row
    moved = db.execute('update teams set club_id=? where club_id=? and id<>?', (dst['club_id'], src['club_id'], SRC)).rowcount
    db.commit()
    print('applied; squads reparented to club %s: %d' % (dst['club_id'], moved))
    # redirect stubs so the old links still answer 200
    def stub(path, url, title):
        io.open(os.path.join(ROOT, path), 'w', encoding='utf-8').write(
            '<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><title>%s</title>'
            '<meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0;url=%s">'
            '<link rel="canonical" href="https://egybasketball.com/p/%s"></head>'
            '<body><p><a href="%s">%s</a></p></body></html>' % (title, url, url, url, title))
    if src['slug']:
        stub('p/t-%s.html' % src['slug'], 't-%s.html' % dst['slug'], dst['name_ar'])
        print('stub p/t-%s.html -> t-%s.html' % (src['slug'], dst['slug']))
    for r, a, b, dup in drop:
        stub('p/m-%d.html' % r['id'], 'm-%d.html' % dup, 'نتيجة المباراة')
        print('stub p/m-%d.html -> m-%d.html' % (r['id'], dup))
