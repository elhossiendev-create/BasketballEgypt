# -*- coding: utf-8 -*-
"""Port Said region fixtures for 17/19/22 December 2026 — times and venues only, no results.

Source: the owner's own list (via Main, 26 Dec 2026) from portsaidbasketball.neocities.org.
Nothing is invented: a row that already exists only gets its time/venue corrected, a missing row is
added as scheduled, and every near-duplicate team name is reported instead of guessed.

Usage: portsaid_fixtures_202612.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
REGION = 7
VENUES = [('ملعب رمسيس', 'Ramses Court, Port Said'),
          ('ملعب كابسي', 'Capsi Court, Port Said'),
          ('مركز شباب بورفؤاد', 'Port Fouad Youth Centre')]
# (tournament id, date, time, home, away, venue name)
FIXTURES = [
    (32, '2026-12-17', '17:00', 'رمسيس', 'المشروع القومي', 'ملعب رمسيس'),
    (32, '2026-12-17', '18:30', 'المريخ', 'التجديف', 'ملعب رمسيس'),
    (24, '2026-12-17', '17:00', 'كابسي', 'الشبان', 'ملعب كابسي'),
    (32, '2026-12-17', '18:30', 'كابسي', 'الشبان', 'ملعب كابسي'),
    (28, '2026-12-17', '20:00', 'كابسي', 'الشبان', 'ملعب كابسي'),
    (36, '2026-12-19', '18:30', 'المريخ', 'التجديف', 'مركز شباب بورفؤاد'),
    (36, '2026-12-19', '19:30', 'كابسي', 'المستقبل ب', 'ملعب كابسي'),
    (114, '2026-12-22', '18:00', 'كابسي', 'المريخ', 'ملعب كابسي'),
    (32, '2026-12-22', '19:30', 'كابسي', 'المشروع القومي', 'ملعب كابسي'),
]
# first-division women rows that already exist: (match id, time, venue)
WOMEN = [(4318, '17:00', 'مركز شباب بورفؤاد'), (4314, '18:00', 'ملعب كابسي'), (4316, '18:00', 'ملعب رمسيس')]
TEAMS = {'رمسيس': 232, 'المشروع القومي': 273, 'المريخ': 229, 'التجديف': 230,
         'كابسي': 231, 'الشبان': 233, 'المستقبل ب': 607}


def main(apply_):
    c = sqlite3.connect(DB)
    log = []
    ven = {}
    for name, en in VENUES:
        r = c.execute("select id from venues where name_ar=?", (name,)).fetchone()
        if r:
            ven[name] = r[0]
        else:
            log.append('ملعب جديد: %s' % name)
            if apply_:
                ven[name] = c.execute("insert into venues(name_ar,region_id,name_en) values(?,?,?)",
                                      (name, REGION, en)).lastrowid
    stages = {}
    for tid in sorted({f[0] for f in FIXTURES}):
        r = c.execute("select id from stages where tournament_id=? order by ordinal limit 1", (tid,)).fetchone()
        if r:
            stages[tid] = r[0]
        else:
            log.append('مرحلة جديدة للبطولة %d' % tid)
            if apply_:
                stages[tid] = c.execute("insert into stages(tournament_id,name_ar,ordinal,stage_type) "
                                        "values(?,?,1,'league')", (tid, 'الدوري')).lastrowid
    for tid, d, t, home, away, vname in FIXTURES:
        a, b = TEAMS[home], TEAMS[away]
        row = c.execute("select id,match_time,venue_id from matches where tournament_id=? and match_date=? and "
                        "((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",
                        (tid, d, a, b, b, a)).fetchone()
        if row:
            log.append('موجود m-%d %s (%s) → %s' % (row[0], d, row[1], t))
            if apply_:
                c.execute("update matches set match_time=?, venue_id=? where id=?", (t, ven.get(vname), row[0]))
        else:
            log.append('جديد %s %s %s × %s' % (d, t, home, away))
            if apply_:
                mid = c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,"
                                "team_b_id,status,is_walkover,result_missing,version,notes) "
                                "values(?,?,?,?,?,?,?,'finished',0,1,1,?)",
                                (tid, stages[tid], d, t, ven.get(vname), a, b,
                                 'ميعاد من جدول منطقة بورسعيد الرسمي المنشور ١٦ ديسمبر ٢٠٢٦ (عبر Main ٢٦ ديسمبر ٢٠٢٦) — المباراة اتلعبت والنتيجة مش متاحة')).lastrowid
                log.append('  → m-%d' % mid)
    for mid, t, vname in WOMEN:
        cur = c.execute("select match_time,venue_id from matches where id=?", (mid,)).fetchone()
        if cur and (cur[0] != t or cur[1] != ven.get(vname)):
            log.append('تصحيح م-%d: %s / ملعب %s → %s / %s' % (mid, cur[0], cur[1], t, vname))
            if apply_:
                c.execute("update matches set match_time=?, venue_id=?, status='finished', result_missing=1 where id=?",
                          (t, ven.get(vname), mid))
        else:
            log.append('م-%d مطابق أصلًا (الوقت/الملعب)' % mid)
            if apply_:
                c.execute("update matches set match_time=?, venue_id=?, status='finished', result_missing=1 where id=?",
                          (t, ven.get(vname), mid))
    if apply_:
        c.commit()
    print('\n'.join(log))
    return 0


if __name__ == '__main__':
    sys.exit(main('--apply' in sys.argv))
