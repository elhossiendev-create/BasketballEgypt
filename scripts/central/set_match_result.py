# -*- coding: utf-8 -*-
"""Record one match result in the central DB, with its source, and show before/after.

Used for results that arrive from an official poster or the federation platform, so the
same two-step is never hand-written again: set the score, then rebuild the feeds, the
group standings and the pages (rebuild_match_feeds.sh + recompute_group_standings.py +
group_table_refresh.py).

Usage: set_match_result.py MATCH_ID SCORE_A SCORE_B --source "..." [--status finished] [--dry]
  SCORE_A is the score of team_a (the right-hand team on an Arabic poster).
"""
import sqlite3, sys, datetime

DB = '/tmp/central/multi_v3.db'
args = [a for a in sys.argv[1:]]
dry = '--dry' in args
status = 'finished'
src = ''
if '--source' in args:
    i = args.index('--source'); src = args[i + 1]; del args[i:i + 2]
if '--status' in args:
    i = args.index('--status'); status = args[i + 1]; del args[i:i + 2]
assign_only = '--assign-groups' in args
if assign_only:
    args.remove('--assign-groups')
pos = [a for a in args if not a.startswith('--')]
if not assign_only:
    mid, sa, sb = int(pos[0]), int(pos[1]), int(pos[2])

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row


def infer_group(mid_):
    """A match in a stage that is split into groups (المراكز 1-4 / 5-8) must carry its group_id,
    otherwise the group standings skip it. Take the group of that stage both teams belong to."""
    m = c.execute("select stage_id, team_a_id, team_b_id, group_id from matches where id=?", (mid_,)).fetchone()
    if not m or m['group_id']:
        return m['group_id'] if m else None
    g = c.execute("""select g.id from groups g
        where g.stage_id=? and exists(select 1 from group_teams t where t.group_id=g.id and t.team_id=?)
          and exists(select 1 from group_teams t2 where t2.group_id=g.id and t2.team_id=?)""",
        (m['stage_id'], m['team_a_id'], m['team_b_id'])).fetchone()
    return g['id'] if g else None


if assign_only:
    stage = int(pos[0])
    n = 0
    for m in c.execute("select id from matches where stage_id=? and group_id is null", (stage,)).fetchall():
        gid = infer_group(m['id'])
        if gid:
            c.execute("update matches set group_id=? where id=?", (gid, m['id'])); n += 1
            print('match %d -> group %d' % (m['id'], gid))
    c.commit()
    print('assigned %d matches in stage %d' % (n, stage))
    sys.exit(0)

r = c.execute("""select m.id,m.match_date,m.status,m.score_a,m.score_b,m.notes,ta.name_ar a,tb.name_ar b
    from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.id=?""", (mid,)).fetchone()
if not r:
    sys.exit('match %d not found' % mid)
print('match %d  %s × %s  %s' % (mid, r['a'], r['b'], r['match_date']))
print('before: %s %s-%s' % (r['status'], r['score_a'], r['score_b']))
notes = (r['notes'] or '').strip()
note = 'النتيجة من %s' % src if src else ''
if note and note not in notes:
    notes = (notes + ' | ' if notes else '') + note
if dry:
    print('would set: %s %d-%d' % (status, sa, sb)); sys.exit(0)
gid = infer_group(mid)
c.execute("update matches set score_a=?,score_b=?,status=?,notes=?,group_id=coalesce(group_id,?) where id=?",
          (sa, sb, status, notes, gid, mid))
c.commit()
print('after : %s %d-%d' % (status, sa, sb))
print('teams in db: a=%s (score %d) | b=%s (score %d)' % (r['a'], sa, r['b'], sb))
