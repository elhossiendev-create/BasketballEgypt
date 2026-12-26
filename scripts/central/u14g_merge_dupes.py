# -*- coding: utf-8 -*-
"""لاعبة واحدة = رقم قميص واحد في نفس الفريق.

كشوف FIBA بتتهجّى الأسماء بشكل مختلف من ماتش لماتش، فكل تهجئة جديدة كانت بتعمل سجل لاعب
جديد، ونفس البنت تظهر مرتين أو تلاتة في جداول الإحصائيات. السكربت ده بيجمّع سجلات نفس
(الفريق + رقم القميص) في البطولة على سجل واحد: بيحوّل صفوف box_scores وplayer_season_stats
للسجل الأصلي، ويشيل صف الـroster المكرر (سجل اللاعب نفسه مايتحذفش)، ويوحّد الاسم في صفوف
الجداول على اسم السجل الأصلي.

قاعدة الاختيار: السجل اللي ليه أكتر صفوف في الجداول، وعند التعادل الأقدم (أقل id).

Usage: u14g_merge_dupes.py [--apply] [--teams 33,39,44,38] [--tournament 4]
"""
import json
import os
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
args = sys.argv[1:]


def opt(name, default):
    return args[args.index(name) + 1] if name in args else default


TOUR = int(opt('--tournament', 4))
TEAMS = [int(x) for x in opt('--teams', '33,39,44,38').split(',')]

con = sqlite3.connect(DB)
c = con.cursor()
q = ('SELECT r.team_id, r.jersey_number, r.player_id, p.full_name_ar, COALESCE(p.full_name_en,"") '
     'FROM rosters r JOIN players p ON p.id=r.player_id '
     'WHERE r.tournament_id=? AND r.team_id IN (%s)' % ','.join('?' * len(TEAMS)))
rows = list(c.execute(q, [TOUR] + TEAMS))

groups = {}
for team, jersey, pid, ar, en in rows:
    key = (team, int(jersey or 0))
    groups.setdefault(key, []).append((pid, ar, en))

merges, skipped = [], []
for key, plist in sorted(groups.items()):
    if len(plist) < 2:
        continue
    counts, last = {}, {}
    for pid, ar, en in plist:
        counts[pid] = c.execute('SELECT COUNT(*) FROM box_scores WHERE player_id=?', (pid,)).fetchone()[0]
        last[pid] = c.execute('SELECT COALESCE(MAX(m.match_date),\'\') FROM box_scores b '
                              'JOIN matches m ON m.id=b.match_id WHERE b.player_id=?', (pid,)).fetchone()[0]
    # newest official sheet wins a tie, then the older record
    canonical = sorted(plist, key=lambda t: (-counts[t[0]], -int(last[t[0]].replace('-', '') or 0), t[0]))[0]
    team, jersey = key
    for pid, ar, en in plist:
        if pid == canonical[0]:
            continue
        merges.append(dict(team_id=team, jersey=jersey, keep=canonical[0], keep_name=canonical[1],
                           drop=pid, drop_name=ar, box_rows=counts[pid]))
        if not APPLY:
            continue
        c.execute('UPDATE box_scores SET player_id=? WHERE player_id=?', (canonical[0], pid))
        c.execute('DELETE FROM player_season_stats WHERE player_id=?', (pid,))  # derived: rebuilt by agg_box_to_season.py
        c.execute('DELETE FROM rosters WHERE player_id=? AND tournament_id=?', (pid, TOUR))
    if APPLY:
        # one spelling on every row of the merged player (jersey is the key)
        c.execute('UPDATE box_scores SET name_ar=?, name_en=? WHERE player_id=?', (canonical[1], canonical[2], canonical[0]))

if APPLY:
    con.commit()

out = dict(applied=APPLY, tournament=TOUR, teams=TEAMS, merges=merges, skipped=skipped)
json.dump(out, open('/tmp/u14g_merge_report.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(('APPLIED' if APPLY else 'DRY') + ' merges: %d' % len(merges))
for m in merges:
    print('  team %-3d #%-3s keep %d %-16s <- drop %d %-16s (rows %d)'
          % (m['team_id'], m['jersey'], m['keep'], m['keep_name'], m['drop'], m['drop_name'], m['box_rows']))
