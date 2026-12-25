#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merge duplicate player records the owner has ruled on — never delete a record.

Owner via Main, 25 Dec 2026 (Sporting A, U14 girls, shirt 30):
  «لاعبة واحدة اسمها «سينا» — ادمج الثلاث سجلات (سيينا أحمد / سلينا أحمد / سينا أحمد) في سجل واحد
   باسم «سينا أحمد»، وثبّت الاسم ده في كل الكشوف وصفحات الإحصائيات. شيل التلاتة المكررين وسيب واحد.»

What a merge means here (the standing rules):
  * the surviving record keeps its id and gets the owner's spelling of the name;
  * every box-score row of a duplicate is re-pointed to the survivor — its numbers are the sheet's,
    so the survivor's season totals become the sum of all the rows that were split across the records;
  * the duplicate roster rows stay in the DB with status='duplicate' (never published, never deleted);
  * the duplicate aggregate rows in player_season_stats are dropped and re-aggregated from the box scores;
  * the pages that print the shirt number are rebuilt.

The merges live in player_merges.json next to this script; running it again is a no-op.

Usage: merge_duplicate_player.py [ROOT] [--apply]
"""
import json
import os
import sqlite3
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
MERGES = os.path.join(HERE, 'player_merges.json')


def run(*cmd):
    print('$', ' '.join(cmd))
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    for line in ((r.stdout or '').strip().splitlines() + (r.stderr or '').strip().splitlines())[-4:]:
        print('   ', line)
    if r.returncode:
        print('    !! exit', r.returncode)


def main():
    merges = json.load(open(MERGES, encoding='utf-8')) if os.path.exists(MERGES) else []
    if not merges:
        print('no merges')
        return
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    todo = []
    for m in merges:
        keep, dup = m['keep'], [d for d in m['merge'] if d != m['keep']]
        todo.append((keep, dup, m))
    if not APPLY:
        for keep, dup, m in todo:
            print('merge', dup, '->', keep, m.get('name'))
        print('dry run — pass --apply')
        return

    match_ids, teams = set(), set()
    for keep, dup, m in todo:
        for d in dup:
            rows = list(c.execute('SELECT match_id, team_id FROM box_scores WHERE player_id=?', (d,)))
            match_ids |= {r['match_id'] for r in rows}
            teams |= {r['team_id'] for r in rows}
            c.execute('UPDATE box_scores SET player_id=?, name_ar=? WHERE player_id=?',
                      (keep, m['name'], d))
            if m.get('name_en'):
                c.execute('UPDATE box_scores SET name_en=? WHERE player_id=?', (m['name_en'], keep))
            c.execute("UPDATE rosters SET status='duplicate' WHERE player_id=?", (d,))
            c.execute('DELETE FROM player_season_stats WHERE player_id=?', (d,))
            print('merged player %d -> %d (%d box rows moved)' % (d, keep, len(rows)))
        c.execute('UPDATE players SET full_name_ar=? WHERE id=?', (m['name'], keep))
        if m.get('name_en'):
            c.execute('UPDATE players SET full_name_en=? WHERE id=?', (m['name_en'], keep))
        for r in c.execute('SELECT DISTINCT team_id, tournament_id FROM rosters WHERE player_id=?', (keep,)):
            c.execute('DELETE FROM player_season_stats WHERE player_id=? AND team_id=? AND tournament_id=?',
                      (keep, r['team_id'], r['tournament_id']))
    c.commit()

    # re-aggregate the season totals from the official box scores
    tour_ids = sorted({m.get('tournament_id') for _, _, m in todo if m.get('tournament_id')} or {4})
    for t in tour_ids:
        run('python3', os.path.join(HERE, 'agg_box_to_season.py'), '--tournament', str(t), '--apply')
    if match_ids:
        run('python3', os.path.join(HERE, 'box_score_pages.py'), ROOT, *[str(x) for x in sorted(match_ids)])
    for team, key, page, title in [
            (33, 'sporting', 'p/sporting-u14g-finals-stats.html', 'إحصائيات الدور النهائي — سبورتنج ناشئات تحت ١٤ (٢٦/٢٧)'),
            (38, 'gaish', 'p/gaish-u14g-finals-stats.html', 'إحصائيات الدور النهائي — الجيش ناشئات تحت ١٤ (٢٦/٢٧)'),
            (39, 'smouha', 'p/smouha-u14g-finals-stats.html', 'إحصائيات الدور النهائي — سموحة ناشئات تحت ١٤ (٢٦/٢٧)'),
            (44, 'ittihad', 'p/ittihad-u14g-finals-stats.html', 'إحصائيات الدور النهائي — الاتحاد السكندري ناشئات تحت ١٤ (٢٦/٢٧)')]:
        run('python3', os.path.join(HERE, 'stats_full_page.py'), ROOT, '--team', str(team), '--tournament', '4',
            '--page', page, '--lang', 'ar', '--key', key, '--min-gp', '3', '--title', title,
            '--comp', 'c-alex-u14-girls.html', '--top5-tournament', '--apply')
    run('python3', os.path.join(HERE, 'u14g_alex_pages.py'), ROOT, '--apply')
    if teams:
        run('python3', os.path.join(HERE, 'team_roster_page.py'), ROOT, '4', *[str(t) for t in sorted(teams)])
    run('python3', os.path.join(HERE, 'alex_comp_cards.py'), ROOT)


if __name__ == '__main__':
    main()
