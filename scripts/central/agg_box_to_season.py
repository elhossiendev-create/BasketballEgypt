#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تجميع بوكس سكور الماتشات إلى إحصائيات موسم لكل لاعبة (player_season_stats).

Source: box_scores rows of type 'player' for the tournament's finished matches (official FIBA sheets).
Every column is a straight sum; minutes are summed as mm:ss. Re-running replaces the rows of the
tournament it aggregates (source starts with 'تجميع بوكس سكور').

Usage: agg_box_to_season.py --tournament ID [--db PATH] [--apply]
"""
import sqlite3, sys

args = sys.argv[1:]
def opt(n, d=None):
    return args[args.index(n) + 1] if n in args else d
DB = opt('--db', '/tmp/central/multi_v3.db')
TOUR = int(opt('--tournament', 4))
APPLY = '--apply' in args
SRC = 'تجميع بوكس سكور رسمي (FIBA Box Score) — منطقة الإسكندرية'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

rows = list(c.execute("""select bs.player_id, bs.team_id, bs.minutes, bs.fgm, bs.fga, bs.p2m, bs.p2a,
    bs.p3m, bs.p3a, bs.ftm, bs.fta, bs.orb, bs.drb, bs.trb, bs.ast, bs.tov, bs.st, bs.blk, bs.pf, bs.pts, bs.eff
  from box_scores bs join matches m on m.id=bs.match_id
  where m.tournament_id=? and bs.row_type='player' and bs.player_id is not null""", (TOUR,)))

agg = {}
def secs(t):
    if not t: return 0
    p = str(t).split(':')
    try:
        return int(p[0]) * 60 + int(p[1]) if len(p) > 1 else int(p[0]) * 60
    except ValueError:
        return 0

for r in rows:
    k = (r['player_id'], r['team_id'])
    a = agg.setdefault(k, dict(gp=0, sec=0, fgm=0, fga=0, p2m=0, p2a=0, p3m=0, p3a=0, ftm=0, fta=0,
                               orb=0, drb=0, trb=0, ast=0, tov=0, st=0, blk=0, pf=0, pts=0, eff=0))
    a['gp'] += 1
    a['sec'] += secs(r['minutes'])
    for f in ('fgm','fga','p2m','p2a','p3m','p3a','ftm','fta','orb','drb','trb','ast','tov','st','blk','pf','pts','eff'):
        a[f] += (r[f] or 0)

print('players aggregated:', len(agg))
if APPLY:
    c.execute("delete from player_season_stats where tournament_id=? and source like 'تجميع بوكس سكور%'", (TOUR,))
    for (pid, tid), a in agg.items():
        mins = '%d:%02d' % (a['sec'] // 60, a['sec'] % 60)
        pct = lambda m, t: round(100.0 * m / t, 1) if t else 0.0
        c.execute("""insert into player_season_stats(player_id,team_id,tournament_id,gp,minutes,fgm,fga,fg_pct,
            p3m,p3a,p3_pct,ftm,fta,ft_pct,orb,drb,trb,ast,tov,st,blk,pf,pts,ef,source,fetched_at)
          values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,datetime('now'))""",
          (pid, tid, TOUR, a['gp'], mins, a['fgm'], a['fga'], pct(a['fgm'], a['fga']),
           a['p3m'], a['p3a'], pct(a['p3m'], a['p3a']), a['ftm'], a['fta'], pct(a['ftm'], a['fta']),
           a['orb'], a['drb'], a['trb'], a['ast'], a['tov'], a['st'], a['blk'], a['pf'], a['pts'], a['eff'], SRC))
    c.commit()
    print('written', len(agg), 'rows')
top = sorted(agg.items(), key=lambda kv: -((kv[1]['eff'] / max(1, kv[1]['gp']))))
for (pid, tid), a in top[:8]:
    nm = c.execute('select full_name_ar from players where id=?', (pid,)).fetchone()[0]
    print('%-22s team %-3s GP %-2d EF %-4d EF/GP %.1f PTS %d' % (nm, tid, a['gp'], a['eff'], a['eff'] / max(1, a['gp']), a['pts']))
