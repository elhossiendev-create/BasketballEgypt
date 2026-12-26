# -*- coding: utf-8 -*-
"""Premier B men 2026/27 — round 7 (return leg, Fri 25 Dec 2026) results, the postponed fixtures the
federation sheet lists, and the federation's published tables stored exactly as printed.

Source: four official federation sheets sent by the owner via Main, 26 Dec 2026.
Owner rule: the published table is the reference even when it does not match our own computation.
Idempotent: a match row is matched on (stage, date, team_a, team_b); imported_standings rows for
tournament 121 are replaced.

Usage: premb_men_r7_20261225.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
STAGE = 246
TID = 121
DATE = '2026-12-25'
ROUND = 7
G1, G2 = 304, 305

# (group, home team id, away team id, home score, away score) — home = the first team on the sheet
RESULTS = [
    (G1, 207, 16, 30, 92),   # 6 أكتوبر - الشمس
    (G1, 188, 212, 69, 65),  # العبور - الترسانة
    (G1, 632, 3, 60, 65),    # طنطا - مدينة نصر
    (G1, 4, 166, 65, 53),    # اتحاد الشرطة - سان مارك
    (G2, 167, 8, 62, 54),    # راية - الطيران
    (G2, 10, 648, 66, 51),   # السكة الحديد - جزيرة الورد
    (G2, 15, 5, 60, 82),     # الداخلية - مصر للتأمين
    (G2, 69, 640, 67, 80),   # الكهرباء - بنها
]

# postponed fixtures printed on the federation's sheet: (group, home, away, date, round)
POSTPONED = [
    (G1, 166, 16, '2026-12-08', 3),   # سان مارك - الشمس (إياب الجولة ٣)
    (G1, 42, 4, '2026-12-08', 3),     # الترام السكندري - اتحاد الشرطة (إياب الجولة ٣)
]

# published tables, printed order kept (rank, name, played, wins, losses, pf, pa, diff, pts)
PUB = {
    'المجموعة الأولى': [
        (1, 'العبور', 15, 11, 4, 1078, 934, 144, 26),
        (2, 'مدينة نصر', 14, 9, 5, 977, 915, 62, 23),
        (3, 'اتحاد الشرطة', 13, 9, 4, 874, 780, 94, 22),
        (4, 'الشمس', 12, 10, 2, 918, 683, 235, 22),
        (5, 'سان مارك', 13, 8, 5, 864, 846, 18, 21),
        (6, 'الترسانة', 15, 6, 9, 939, 1011, -72, 21),
        (7, '6 أكتوبر', 14, 5, 9, 813, 923, -110, 19),
        (8, 'الترام السكندري', 13, 2, 11, 762, 918, -156, 15),
        (9, 'طنطا', 13, 1, 12, 689, 904, -215, 14),
    ],
    'المجموعة الثانية': [
        (1, 'مصر للتأمين', 14, 14, 0, 1017, 743, 274, 28),
        (2, 'السكة الحديد', 15, 11, 4, 968, 883, 85, 26),
        (3, 'راية', 14, 11, 3, 840, 741, 99, 25),
        (4, 'مصر للبترول', 14, 9, 5, 888, 838, 50, 23),
        (5, 'جزيرة الورد', 15, 5, 10, 917, 955, -38, 20),
        (6, 'الداخلية', 14, 6, 8, 838, 902, -64, 20),
        (7, 'الطيران', 14, 5, 9, 828, 858, -30, 19),
        (8, 'بنها', 14, 3, 11, 908, 1035, -127, 17),
        (9, 'الكهرباء', 14, 0, 14, 733, 982, -249, 14),
    ],
}


def main(apply_):
    c = sqlite3.connect(DB)
    log = []
    for gid, a, b, sa, sb in RESULTS:
        row = c.execute("select id from matches where stage_id=? and match_date=? and team_a_id=? and team_b_id=?",
                        (STAGE, DATE, a, b)).fetchone()
        if row:
            mid = row[0]
            cur = c.execute("select score_a,score_b,status from matches where id=?", (mid,)).fetchone()
            if cur[0] == sa and cur[1] == sb:
                log.append('m-%d موجود صح %d-%d' % (mid, sa, sb))
            else:
                log.append('m-%d كان %s-%s (%s) → %d-%d' % (mid, cur[0], cur[1], cur[2], sa, sb))
                if apply_:
                    c.execute("update matches set score_a=?,score_b=?,status='finished',result_missing=0,"
                              "version=version+1 where id=?", (sa, sb, mid))
        else:
            log.append('صف جديد %s %d-%d %d' % (DATE, sa, sb, a))
            if apply_:
                mid = c.execute("insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,"
                                "score_a,score_b,status,is_walkover,result_missing,version,round_no,notes) "
                                "values(?,?,?,?,?,?,?,?,'finished',0,0,1,?,?)",
                                (TID, STAGE, gid, DATE, a, b, sa, sb, ROUND,
                                 'إياب الجولة ٧ (٢٥ ديسمبر ٢٠٢٦) — كشف رسمي من الاتحاد عبر Main')).lastrowid
                log.append('  → m-%d' % mid)
    for gid, a, b, d, rnd in POSTPONED:
        row = c.execute("select id,status from matches where stage_id=? and team_a_id=? and team_b_id=? and match_date=?",
                        (STAGE, a, b, d)).fetchone()
        if row:
            log.append('مؤجلة موجودة m-%d (%s)' % (row[0], row[1]))
            if apply_ and row[1] != 'postponed':
                c.execute("update matches set status='postponed' where id=?", (row[0],))
        else:
            log.append('مؤجلة جديدة %s (%d-%d)' % (d, a, b))
            if apply_:
                mid = c.execute("insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,"
                                "status,is_walkover,result_missing,version,round_no,notes) "
                                "values(?,?,?,?,?,?,'postponed',0,0,1,?,?)",
                                (TID, STAGE, gid, d, a, b, rnd,
                                 'مؤجلة — كشف رسمي من الاتحاد عبر Main ٢٦ ديسمبر ٢٠٢٦')).lastrowid
                log.append('  → m-%d' % mid)
    if apply_:
        c.execute("delete from imported_standings where tournament_id=?", (TID,))
        for label, rows in PUB.items():
            for rk, nm, p, w, l, pf, pa, d, pt in rows:
                c.execute("insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,"
                          "pf,pa,diff,pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                          (TID, label, rk, nm, p, w, l, pf, pa, d, pt,
                           'الاتحاد المصري لكرة السلة — كشف رسمي', 'published 2026-12-25'))
        log.append('الجداول المنشورة: ٩+٩ صف اتخزنوا زي ما هما')
        # the site's own table pages read the standings table, so the published numbers go there too
        # (owner rule: the published table is the reference even when our computation differs)
        for label, rows in PUB.items():
            gid = c.execute("select id from groups where stage_id=? and name_ar=?", (STAGE, label)).fetchone()[0]
            for rk, nm, p_, w, l, pf, pa, d, pt in rows:
                # resolve the team from THIS group's matches: several teams share a name in the DB
                tid = c.execute("select team_a_id from matches where group_id=? and team_a_id in "
                                "(select id from teams where name_ar=?) union "
                                "select team_b_id from matches where group_id=? and team_b_id in "
                                "(select id from teams where name_ar=?)", (gid, nm, gid, nm)).fetchone()
                if not tid:
                    log.append('  ! فريق مش موجود: %s' % nm); continue
                tid = tid[0]
                cur = c.execute("select 1 from standings where group_id=? and team_id=?", (gid, tid)).fetchone()
                if cur:
                    c.execute("update standings set played=?,wins=?,losses=?,pf=?,pa=?,diff=?,pts=?,rank=?,"
                              "computed_at=datetime('now') where group_id=? and team_id=?",
                              (p_, w, l, pf, pa, d, pt, rk, gid, tid))
                else:
                    c.execute("insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) "
                              "values(?,?,?,?,?,?,?,?,?,?,datetime('now'))", (gid, tid, p_, w, l, pf, pa, d, pt, rk))
        # a stale row for a same-name duplicate team id must not sit in the table next to the real one
        for label, rows in PUB.items():
            gid = c.execute("select id from groups where stage_id=? and name_ar=?", (STAGE, label)).fetchone()[0]
            keep = set()
            for rk, nm, *_ in rows:
                t = c.execute("select team_a_id from matches where group_id=? and team_a_id in "
                              "(select id from teams where name_ar=?) union "
                              "select team_b_id from matches where group_id=? and team_b_id in "
                              "(select id from teams where name_ar=?)", (gid, nm, gid, nm)).fetchone()
                if t: keep.add(t[0])
            for (stid,) in c.execute("select team_id from standings where group_id=?", (gid,)).fetchall():
                if stid not in keep:
                    c.execute("delete from standings where group_id=? and team_id=?", (gid, stid))
                    log.append('  شلت صف ترتيب قديم لفريق مكرر id=%d من %s' % (stid, label))
        log.append('جدول الموقع اتظبط على الأرقام المنشورة للمجموعتين')
    c.commit()
    print('\n'.join(log))
    return 0


if __name__ == '__main__':
    sys.exit(main('--apply' in sys.argv))
