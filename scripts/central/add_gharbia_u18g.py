# -*- coding: utf-8 -*-
"""Gharbia U18 girls: create the tournament, the missing clubs/teams and the 2/12/2026 results
from the zone's own results poster (screenshot sent by the owner 2026-12-03).
Idempotent: re-running finds what it already created. Usage: add_gharbia_u18g.py [--dry]
"""
import sqlite3, sys, os

DB = '/tmp/central/multi_v3.db'
DRY = '--dry' in sys.argv
REG = 9
SEASON = 1
AGE = 6            # u18-girls
TNAME = 'منطقة الغربية ناشئات تحت 18 سنة'
DATE = '2026-12-02'
TIME = '20:00'
NOTE = 'created 2026-12-03 from Gharbia zone results poster 2/12/2026'

c = sqlite3.connect(DB)
if not DRY:
    c.execute('PRAGMA foreign_keys=ON')


def nid(tbl):
    return c.execute('select coalesce(max(id),0)+1 from %s' % tbl).fetchone()[0]


def club(name):
    r = c.execute('select id from clubs where name_ar=? and region_id=?', (name, REG)).fetchone()
    if r:
        return r[0], False
    i = nid('clubs')
    if not DRY:
        c.execute("""insert into clubs(id,name_ar,slug,region_id,club_code,review_note)
                     values(?,?,?,?,?,?)""", (i, name, 'r%d:%s' % (REG, name), REG, 'CLB-%04d' % i, NOTE))
    return i, True


def team(cid, name):
    r = c.execute('select id from teams where club_id=? and name_ar=?', (cid, name)).fetchone()
    if r:
        return r[0], False
    i = nid('teams')
    if not DRY:
        c.execute("""insert into teams(id,club_id,squad_label,name_ar,team_code,slug)
                     values(?,?,?,?,?,?)""", (i, cid, None, name, 'TM-%05d' % i, 'tm-%05d' % i))
    return i, True


# tournament
t = c.execute("select id from tournaments where region_id=? and age_group_id=? and season_id=?",
              (REG, AGE, SEASON)).fetchone()
if t:
    tid = t[0]; tnew = False
else:
    tid = nid('tournaments'); tnew = True
    if not DRY:
        c.execute("""insert into tournaments(id,season_id,region_id,age_group_id,scoring_rule_id,name_ar,status)
                     values(?,?,?,?,?,?,?)""", (tid, SEASON, REG, AGE, 1, TNAME, 'active'))

# stage
s = c.execute("select id from stages where tournament_id=? order by id limit 1", (tid,)).fetchone()
if s:
    sid = s[0]; snew = False
else:
    sid = nid('stages'); snew = True
    if not DRY:
        c.execute("""insert into stages(id,tournament_id,name_ar,ordinal,has_standings,stage_type)
                     values(?,?,?,?,?,?)""", (sid, tid, 'مباريات', 1, 0, 'league'))

# teams on the poster (right side first, as printed)
POSTER = [
    ('طنطا أ', 75, 'العبد', 35),
    ('٢٣ يوليو', 33, 'بلدية المحلة', 48),
    ('سيتي طنطا', 27, 'كفر الزيات', 45),
]
resolved = {}
log = []


def find_team(nm):
    """existing team for this name in the zone; prefer one already playing in a girls competition"""
    rows = c.execute("""select t.id from teams t join clubs cl on cl.id=t.club_id
      where cl.region_id=? and t.name_ar=?
      order by (select count(*) from tournament_teams tt join tournaments tr on tr.id=tt.tournament_id
                join age_groups g on g.id=tr.age_group_id
                where tt.team_id=t.id and g.gender='F' and tr.region_id=?) desc, t.id""", (REG, nm, REG)).fetchall()
    return rows[0][0] if rows else None


for a, sa, b, sb in POSTER:
    for nm in (a, b):
        if nm in resolved:
            continue
        ex = find_team(nm)
        if ex:
            resolved[nm] = ex
            continue
        cid, cnew = club(nm)
        tid_, tnew_ = team(cid, nm)
        resolved[nm] = tid_
        log.append('club/team created: %s (club %d, team %d)%s%s' % (nm, cid, tid_, ' [club new]' if cnew else '', ' [team new]' if tnew_ else ''))

for nm, tid_ in resolved.items():
    if not c.execute('select 1 from tournament_teams where tournament_id=? and team_id=?', (tid, tid_)).fetchone():
        if not DRY:
            c.execute('insert into tournament_teams(tournament_id,team_id) values(?,?)', (tid, tid_))
        log.append('tournament_teams + %s' % nm)

for a, sa, b, sb in POSTER:
    ia, ib = resolved[a], resolved[b]
    ex = c.execute("""select id,score_a,score_b,status from matches where tournament_id=? and match_date=?
                      and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                   (tid, DATE, ia, ib, ib, ia)).fetchone()
    if ex:
        mid, xa, xb, st = ex
        if (xa, xb, st) != (sa, sb, 'finished'):
            if not DRY:
                c.execute("update matches set score_a=?,score_b=?,status='finished' where id=?", (sa, sb, mid))
            log.append('match %d updated to %d-%d' % (mid, sa, sb))
        else:
            log.append('match %d already %d-%d' % (mid, sa, sb))
        continue
    mid = nid('matches')
    if not DRY:
        c.execute("""insert into matches(id,tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,
                     score_a,score_b,status,is_walkover) values(?,?,?,?,?,?,?,?,?,'finished',0)""",
                  (mid, tid, sid, DATE, TIME, ia, ib, sa, sb))
    log.append('match created %d: %s %d-%d %s' % (mid, a, sa, sb, b))

if not DRY:
    c.commit()

print('tournament', tid, 'new' if tnew else 'existing', TNAME)
print('stage', sid, 'new' if snew else 'existing')
for l in log:
    print(' ', l)
print('DRY' if DRY else 'COMMITTED')
