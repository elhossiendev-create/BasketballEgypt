# -*- coding: utf-8 -*-
"""Remove the duplicate women's-league final.

Two tournaments hold the same final (same two legs, same two clubs):
  * 87  «دوري المرتبط سيدات»  — the full season, sourced from the official platform
        (Genius competition 50118 "Egypt Martabet League Women", stage «الدور النهائي»):
        m-5306 (26/12 20:00 سبورتنج × الأهلي) and m-5307 (28/12 18:30 الأهلي × سبورتنج)
  * 139 «الدوري الممتاز سيدات» — created 24/12 from a poster with only those two legs,
        and with the second leg at the wrong time (20:00 against the platform's 18:30)

Owner via Main, 26 Dec 2026: the duplicate row must go and the correct one stays. The platform is
the higher source, so 87 stays and 139 (tournament + stage + its two matches) is removed.

Usage: dup_women_final_2026_12.py [--apply]
"""
import json
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
KEEP, DUP = 87, 139


def main(apply_):
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    keep = [dict(r) for r in c.execute(
        "select id,match_date,match_time,team_a_id,team_b_id,venue_id,status from matches where tournament_id=? "
        "and stage_id=280 order by match_date", (KEEP,))]
    dup = [dict(r) for r in c.execute(
        "select id,match_date,match_time,team_a_id,team_b_id,venue_id,status from matches where tournament_id=? order by match_date", (DUP,))]
    print('keep t%d:' % KEEP, json.dumps(keep, ensure_ascii=False))
    print('dup  t%d:' % DUP, json.dumps(dup, ensure_ascii=False))
    # both must describe the same two legs (same dates and the same pair of clubs)
    kp = sorted((m['match_date'], tuple(sorted((m['team_a_id'], m['team_b_id'])))) for m in keep)
    dp = sorted((m['match_date'], tuple(sorted((m['team_a_id'], m['team_b_id'])))) for m in dup)
    if kp != dp:
        print('NOT a duplicate: legs differ - nothing deleted')
        return 1
    if apply_:
        c.execute("delete from matches where tournament_id=?", (DUP,))
        c.execute("delete from standings where group_id in (select id from groups where stage_id in "
                  "(select id from stages where tournament_id=?))", (DUP,))
        c.execute("delete from groups where stage_id in (select id from stages where tournament_id=?)", (DUP,))
        c.execute("delete from stages where tournament_id=?", (DUP,))
        c.execute("delete from tournaments where id=?", (DUP,))
        c.commit()
        print('deleted tournament %d and its %d matches' % (DUP, len(dup)))
    else:
        print('dry run: would delete tournament %d and %d matches' % (DUP, len(dup)))
    return 0


if __name__ == '__main__':
    sys.exit(main('--apply' in sys.argv))
