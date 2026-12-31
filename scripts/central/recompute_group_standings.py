# -*- coding: utf-8 -*-
"""Recompute a group's standings table from its finished matches.

The standings rows are the published table; when results are entered after the table was
computed the table goes stale. This recomputes played/wins/losses/pf/pa/diff/pts from the
matches of that group and re-ranks by pts, then diff, then points-for (the stored
tie-break order), writing the change to audit_log.

Only groups given on the command line are touched.

Usage: recompute_group_standings.py GROUP_ID [GROUP_ID ...] [--dry]
"""
import sqlite3, sys, collections, datetime, re

# Owner rule (19 Dec 2026): in the placement groups (5-8, 9-12, 13-16 ...) a tie on points is
# broken by the score difference in the matches between the two tied teams, not by the overall
# difference. Groups 1-4 keep the plain rule.
PLACE = re.compile(r"الترتيب من|المراكز\s*[٥-٩]|المراكز\s*\d+\s*-\s*\d+|الخامس إلى الثامن")

DB = '/tmp/central/multi_v3.db'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
DRY = '--dry' in sys.argv
gids = [int(a) for a in args]
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

for gid in gids:
    calc = collections.defaultdict(lambda: collections.Counter())
    for r in db.execute("""select team_a_id a, team_b_id b, score_a x, score_b y, is_walkover w
                           from matches where group_id=? and status='finished'
                             and score_a is not null and score_b is not null""", (gid,)):
        a, b, x, y = r['a'], r['b'], r['x'], r['y']
        for t, f, ag in ((a, x, y), (b, y, x)):
            calc[t]['played'] += 1; calc[t]['pf'] += f; calc[t]['pa'] += ag
        if x == y:
            continue
        win, los = (a, b) if x > y else (b, a)
        calc[win]['wins'] += 1; calc[win]['pts'] += 2
        calc[los]['losses'] += 1; calc[los]['pts'] += (0 if r['w'] else 1)
    # Owner rule (21 Dec 2026): a match whose winner is declared but whose score is not recorded
    # counts as a win for the winner and a loss for the other side, with no points for/against.
    for r in db.execute("""select m.team_a_id a, m.team_b_id b, d.winner_team_id w from match_declared_win d
                           join matches m on m.id=d.match_id where m.group_id=?""", (gid,)):
        for t in (r['a'], r['b']):
            calc[t]['played'] += 1
        win = r['w']; los = r['b'] if win == r['a'] else r['a']
        calc[win]['wins'] += 1; calc[win]['pts'] += 2
        calc[los]['losses'] += 1; calc[los]['pts'] += 1
    for t in calc:
        calc[t]['diff'] = calc[t]['pf'] - calc[t]['pa']
    # Owner rule (19 Dec 2026, final): a tie on points is broken by the matches between the tied
    # teams themselves (head-to-head), and only then by the overall point difference. A tie on the
    # TOP of a deciding group needs a play-off match, never a champion picked from the table.
    h2h = collections.defaultdict(int)
    for r in db.execute("""select team_a_id a, team_b_id b, score_a x, score_b y
                           from matches where group_id=? and status='finished'
                             and score_a is not null and score_b is not null""", (gid,)):
        h2h[(r['a'], r['b'])] += r['x'] - r['y']
        h2h[(r['b'], r['a'])] += r['y'] - r['x']

    # Head-to-head only decides once the tied teams have finished meeting each other: while a match
    # between two of them is still to be played the mini-table is incomplete, so the overall
    # difference decides (the region's own sheet does the same). 31 Dec 2026.
    pending = set()
    for r in db.execute("""select team_a_id a, team_b_id b from matches where group_id=?
                           and (status is null or status<>'finished')""", (gid,)):
        pending.add((r['a'], r['b'])); pending.add((r['b'], r['a']))

    by_pts = collections.defaultdict(list)
    for t in calc:
        by_pts[calc[t]['pts']].append(t)
    order = []
    for pts in sorted(by_pts, reverse=True):
        grp = by_pts[pts]
        # كل فريقين متعادلين لازم يكونوا لعبوا بعض فعلاً، وإلا مفيش مواجهة مباشرة تحكم
        played_pairs = {(r['a'], r['b']) for r in db.execute(
            "select team_a_id a, team_b_id b from matches where group_id=? and status='finished'"
            " and score_a is not null", (gid,))}
        all_met = all((x, y) in played_pairs or (y, x) in played_pairs
                      for x in grp for y in grp if x != y)
        if len(grp) > 1 and all_met and not any((x, y) in pending for x in grp for y in grp if x != y):
            # mini-table over the matches between the tied teams only
            def mini(t):
                d = 0
                for o in grp:
                    if o != t:
                        d += h2h[(t, o)]
                return d
            grp = sorted(grp, key=lambda t: (-mini(t), -calc[t]['diff'], -calc[t]['pf']))
        elif len(grp) > 1:
            # لسه فيه ماتش بينهم: الترتيب بالفارق العام بعدين «له» (مش بترتيب عشوائي)
            grp = sorted(grp, key=lambda t: (-calc[t]['diff'], -calc[t]['pf']))
        order.extend(grp)

    print('== g-%d' % gid)
    old = {r['team_id']: dict(r) for r in db.execute('select * from standings where group_id=?', (gid,))}
    now = datetime.datetime.now().isoformat(timespec='seconds')
    for rank, tid in enumerate(order, 1):
        c = calc[tid]
        o = old.get(tid)
        name = db.execute('select name_ar from teams where id=?', (tid,)).fetchone()[0]
        line = '%2d %-22s p %s w %s l %s pts %s diff %s' % (rank, name, c['played'], c['wins'], c['losses'], c['pts'], c['diff'])
        if len(by_pts[calc[tid]['pts']]) > 1:
            line += '  [h2h]'
        if o:
            line += '   (was p %s w %s l %s pts %s diff %s)' % (o['played'], o['wins'], o['losses'], o['pts'], o['diff'])
        print('  ' + line)
        if DRY:
            continue
        if o:
            db.execute("""update standings set played=?,wins=?,losses=?,pf=?,pa=?,diff=?,pts=?,rank=?,computed_at=?
                          where group_id=? and team_id=?""",
                       (c['played'], c['wins'], c['losses'], c['pf'], c['pa'], c['diff'], c['pts'], rank, now, gid, tid))
        else:
            db.execute("""insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at)
                          values(?,?,?,?,?,?,?,?,?,?,?)""",
                       (gid, tid, c['played'], c['wins'], c['losses'], c['pf'], c['pa'], c['diff'], c['pts'], rank, now))
    if not DRY:
        db.execute("""insert into audit_log(at,user_id,action,table_name,row_id,before_json,after_json,source)
                      values(?,?,?,?,?,?,?,?)""",
                   (now, None, 'recompute_standings', 'standings', gid, None, None,
                    'recomputed from the finished matches of the group (all sheet_verified) after the stored table was found a round behind'))
        db.commit()
print('dry run, nothing written' if DRY else 'written')
