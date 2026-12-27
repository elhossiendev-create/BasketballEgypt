# -*- coding: utf-8 -*-
"""Cairo region U18 girls finals (stage 315) - results as they come in from the EBF posters.

Every result here was given by the owner (via Main) with the poster/sheet; nothing is inferred.
The stage is a placement round robin in two bands (groups 308 = 1st-4th, 309 = 5th-8th), so a match
goes into the band both teams already sit in. The poster does not name a round, so no round name is
written (round_no stays NULL).

Idempotent: a match is matched on (tournament, date, the two teams) in either order and its score is
rewritten; a new row is only created when no such match exists. Standings of the touched groups are
recomputed from the group's finished matches afterwards.

Usage: cairo_u18g_finals_results.py [ROOT]
"""
import sqlite3
import subprocess
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TOUR, STAGE = 11, 315

# (date, home team id, away team id, home score, away score) - home = the team printed first on the poster
RESULTS = [
    ('2026-12-23', 1, 17, 74, 48),    # الأهلي - مصر للبترول
    ('2026-12-23', 6, 11, 69, 62),    # الجزيرة - هليوبوليس
    ('2026-12-23', 16, 3, 63, 47),    # الشمس - مدينة نصر
    ('2026-12-23', 26, 5, 57, 50),    # الزهور - مصر للتأمين (poster 23 Dec 2026, «انتهاء المباراة»)
    # poster 27 Dec 2026, «انتهاء المباراة» — the third-round pair of the 5th-8th band. The poster
    # carries no date, so the row stays undated instead of inventing one (the date question went back
    # to the owner).
    (None, 3, 5, 56, 25),             # مدينة نصر - مصر للتأمين
]


def band(c, a, b):
    """the placement band both teams belong to (308 = 1st-4th, 309 = 5th-8th)"""
    for gid in (308, 309):
        ids = {r[0] for r in c.execute("select team_id from standings where group_id=?", (gid,))}
        if a in ids and b in ids:
            return gid
    return None


def main():
    c = sqlite3.connect(DB)
    touched, added = set(), []
    for date, a, b, sa, sb in RESULTS:
        gid = band(c, a, b)
        if date:
            row = c.execute("select id from matches where tournament_id=? and match_date=? and "
                            "((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",
                            (TOUR, date, a, b, b, a)).fetchone()
        else:
            row = c.execute("select id from matches where tournament_id=? and stage_id=? and match_date is null and "
                            "((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",
                            (TOUR, STAGE, a, b, b, a)).fetchone()
        if row:
            c.execute("update matches set score_a=?, score_b=?, status='finished' where id=?", (sa, sb, row[0]))
        else:
            cur = c.execute("insert into matches(tournament_id, stage_id, group_id, match_date, team_a_id, team_b_id, "
                            "score_a, score_b, status) values(?,?,?,?,?,?,?,?,'finished')",
                            (TOUR, STAGE, gid, date, a, b, sa, sb))
            added.append(cur.lastrowid)
        if gid:
            touched.add(gid)
    c.commit()
    for gid in sorted(touched):
        subprocess.run([sys.executable, '/tmp/central/recompute_group_standings.py', str(gid)], check=False)
    print('cairo u18g finals: added %s, groups recomputed %s' % (added, sorted(touched)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
