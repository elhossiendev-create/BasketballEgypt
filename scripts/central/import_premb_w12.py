# -*- coding: utf-8 -*-
"""Premier B women 2026/27 (tournament 52) — week 12 (return leg) results, from the four EBF
posters the owner sent on 21 Dec 2026 (two standings + two fixture sheets).

Poster rule: «الفريق باللون الأزرق تقام المباراة على ملعبه» — the blue team is the home side, and
the number beside each name is that team's score. No date is printed on the fixture sheets, so the
rows carry round_no=12 and no match_date (same as the other undated return-leg rounds in the DB).
No venue is printed either. Idempotent: a pair already stored in round 12 is skipped.

Usage: import_premb_w12.py [--apply]
"""
import sqlite3

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in __import__('sys').argv
ROUND = 12
SRC = 'بوستر EBF — الأسبوع 12 (إياب) — الممتاز ب سيدات 2026/2027، وصل من المستخدم 21 ديسمبر 2026'
# (group_id, home team, home score, away team, away score)
GAMES = [
    (221, 'وادي دجلة', 60, 'الغابة', 43),
    (221, 'الترام السكندري', 40, 'مصر للبترول', 47),
    (221, '6 أكتوبر', 85, 'القاهرة', 41),
    (221, 'أصحاب الجياد', 63, 'القناة', 19),
    (222, 'الطيران', 50, 'العبور', 68),
    (222, 'المعادي', 55, 'مركز شباب سموحة', 45),
    (222, 'راية', 64, 'الشيخ زايد', 39),
    (222, 'ريمو', 53, 'الرواد', 36),
]

db = sqlite3.connect(DB)
cur = db.cursor()
tid = 52
stage = cur.execute("select id from stages where tournament_id=? and ordinal=2", (tid,)).fetchone()[0]
added = skipped = 0
for gid, ha, sa, ab, sb in GAMES:
    ta = cur.execute("select team_id from group_teams where group_id=? and team_id in "
                     "(select id from teams where name_ar=?)", (gid, ha)).fetchone()
    tb = cur.execute("select team_id from group_teams where group_id=? and team_id in "
                     "(select id from teams where name_ar=?)", (gid, ab)).fetchone()
    if not ta or not tb:
        print('MISSING TEAM', gid, ha, ab); continue
    a, b = ta[0], tb[0]
    dup = cur.execute("""select id from matches where tournament_id=? and round_no=? and
                         ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
                      (tid, ROUND, a, b, b, a)).fetchone()
    if dup:
        print('skip (already stored):', ha, sa, ab, sb, '->', dup[0]); skipped += 1; continue
    print('%s %d-%d %s  (group %d)' % (ha, sa, sb, ab, gid))
    if APPLY:
        cur.execute("""insert into matches(tournament_id,stage_id,group_id,round_no,team_a_id,team_b_id,
                       score_a,score_b,status,notes,version) values(?,?,?,?,?,?,?,?,'finished',?,1)""",
                    (tid, stage, gid, ROUND, a, b, sa, sb, SRC))
    added += 1
if APPLY:
    db.commit()
print(('APPLIED ' if APPLY else 'dry run: ') + '%d matches, %d skipped' % (added, skipped))
