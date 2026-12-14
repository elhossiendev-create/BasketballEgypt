# -*- coding: utf-8 -*-
"""Assign a group to Alexandria matches that were saved without one.

Rule (owner-approved 14 Dec 2026): a match belongs to the single group that holds both
its teams inside the same tournament; if the stage has exactly one group, use it.
Anything ambiguous is reported, never guessed.

Usage: fix_alex_groups.py [--apply]
"""
import sqlite3, sys, collections
APPLY = '--apply' in sys.argv
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row

stage_tour = {r['id']: r['tournament_id'] for r in db.execute("select id, tournament_id from stages")}
grp_stage = collections.defaultdict(list)
for r in db.execute("select id, stage_id from groups"):
    grp_stage[(stage_tour.get(r['stage_id']), r['stage_id'])].append(r['id'])

teams_in_group = collections.defaultdict(set)
for r in db.execute("select group_id, team_id from standings"):
    teams_in_group[r['group_id']].add(r['team_id'])
# also learn membership from matches that already carry a group
for r in db.execute("select group_id, team_a_id a, team_b_id b from matches where group_id is not null"):
    teams_in_group[r['group_id']].add(r['a']); teams_in_group[r['group_id']].add(r['b'])

rows = db.execute("""select m.id, m.tournament_id, m.stage_id, m.team_a_id, m.team_b_id
                     from matches m join tournaments t on t.id=m.tournament_id
                     where t.name_ar like '%إسكندرية%' and m.group_id is null""").fetchall()
fixed, ambiguous = [], []
for m in rows:
    cands = [g for g in grp_stage.get((m['tournament_id'], m['stage_id']), [])
             if m['team_a_id'] in teams_in_group[g] and m['team_b_id'] in teams_in_group[g]]
    if len(cands) == 1:
        fixed.append((m['id'], cands[0]))
    else:
        ambiguous.append((m['id'], m['tournament_id'], m['stage_id'], len(cands)))
print('null-group matches:', len(rows), '| resolved:', len(fixed), '| ambiguous:', len(ambiguous))
for a in ambiguous[:10]:
    print('  ambiguous m-%d tournament=%s stage=%s candidates=%d' % a)
if APPLY and fixed:
    db.executemany("update matches set group_id=? where id=?", [(g, i) for i, g in fixed])
    db.commit()
    print('applied', len(fixed))
    print('groups touched:', sorted({g for _, g in fixed}))
