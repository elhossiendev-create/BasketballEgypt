# -*- coding: utf-8 -*-
"""Cairo region finals, Monday 28 Dec 2026 — the owner's four official posters.

Source: four official Cairo-region posters (نهاييات منطقة القاهرة 2026/2027) the owner sent on
28 Dec 2026. Reading follows the poster layout: the team printed on the right is the home side
(team_a), the one on the left is team_b, and the time printed in the middle is 24h.

Poster 1 — دوري النخبة، تحت ١٦ ناشئات، صالة جامعة العاصمة (venue 166), stage 332:
  14:00 وادي دجلة النخيل (14) × هليوبوليس الشروق (58)   [match 5892: was 16:00 on venue 194]
  16:00 مدينة نصر (ب) (144) × جرين هيلز (أ) (73)        [match 5889: venue 194 -> 166]
Poster 2 — نهائي دوري النخبة، تحت ١٦ ناشئين، صالة جامعة العاصمة (166), tournament 5, new stage:
  18:00 مركز شباب الجزيرة (29) × هليوبوليس الشروق (58)
  20:00 الزهور (ب) (98) × طلائع الجيش (ب) (97)
  (the four are the winners of «قبل نهائي النخبة» on 3 Dec: matches 4570, 4571, 4572, 4573)
Poster 3 — تحت ١٦ ناشئين، الترتيب من الخامس إلى الثامن، صالة مصر للبترول (16), stage 317, group 310:
  14:00 هليوبوليس (أ) (103) × طلائع الجيش (أ) (104)
  16:00 المصرية للاتصالات (أ) (105) × وادي دجلة المعادي (21)
Poster 4 — تحت ١٨ ناشئين، الترتيب من الخامس إلى الثامن، صالة جامعة عين شمس (175), stage 323:
  13:00 وادي دجلة المعادي (21) × مصر للتأمين (5)
  15:00 الشمس (16) × بتروجيت (25)

Stage 323 had no group, so its four teams get the «الترتيب من الخامس إلى الثامن» group and the
table is computed from the matches, like stage 317/318.

Idempotent: every match is keyed by (stage, date, the two teams); existing rows are updated,
missing ones inserted. No team or club is created here.

Usage: cairo_2026_12_28_posters.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
DATE = '2026-12-28'
NOTE = 'المواعيد والملاعب من بوستر منطقة القاهرة الرسمي (٢٨ ديسمبر ٢٠٢٦).'

# (tournament, stage, group, time, home team_a, away team_b, venue)
MATCHES = [
    (7, 332, None, '14:00', 14, 58, 166),
    (7, 332, None, '16:00', 144, 73, 166),
    (5, None, None, '18:00', 29, 58, 166),     # stage resolved/created below (نهائي دوري النخبة)
    (5, None, None, '20:00', 98, 97, 166),
    (5, 317, 310, '14:00', 103, 104, 16),
    (5, 317, 310, '16:00', 105, 21, 16),
    (9, 323, None, '13:00', 21, 5, 175),
    (9, 323, None, '15:00', 16, 25, 175),
]


def stage_elite_final(db):
    row = db.execute("select id from stages where tournament_id=5 and name_ar=?",
                     ('نهائي دوري النخبة',)).fetchone()
    if row:
        return row[0]
    ordinal = (db.execute("select max(ordinal) from stages where tournament_id=5").fetchone()[0] or 0) + 1
    cur = db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings) values(?,?,?,0)",
                     (5, 'نهائي دوري النخبة', ordinal))
    return cur.lastrowid


def group_for(db, stage, name):
    row = db.execute("select id from groups where stage_id=? and name_ar=?", (stage, name)).fetchone()
    if row:
        return row[0]
    ordinal = (db.execute('select max(ordinal) from groups where stage_id=?', (stage,)).fetchone()[0] or 0) + 1
    cur = db.execute("insert into groups(stage_id,name_ar,ordinal) values(?,?,?)", (stage, name, ordinal))
    return cur.lastrowid


def main():
    db = sqlite3.connect(DB)
    elite = stage_elite_final(db)
    print('stage نهائي دوري النخبة =', elite)
    place = group_for(db, 323, 'الترتيب من الخامس إلى الثامن')
    print('group 5-8 for stage 323 =', place)
    for tid in (21, 5, 16, 25):
        if not db.execute('select 1 from group_teams where group_id=? and team_id=?', (place, tid)).fetchone():
            db.execute('insert into group_teams(group_id,team_id) values(?,?)', (place, tid))
    for tour, stage, grp, tm, a, b, venue in MATCHES:
        if stage is None:
            stage = elite
        if stage == 323:
            grp = place
        row = db.execute('select id from matches where stage_id=? and match_date=? and '
                         '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                         (stage, DATE, a, b, b, a)).fetchone()
        if row:
            mid = row[0]
            db.execute('update matches set team_a_id=?, team_b_id=?, match_time=?, venue_id=?, '
                       'status=case when score_a is null then ? else status end, '
                       'group_id=coalesce(group_id,?) where id=?',
                       (a, b, tm, venue, 'scheduled', grp, mid))
            state = 'updated'
        else:
            cur = db.execute('insert into matches(tournament_id,stage_id,group_id,match_date,match_time,'
                             'team_a_id,team_b_id,venue_id,status) values(?,?,?,?,?,?,?,?,?)',
                             (tour, stage, grp, DATE, tm, a, b, venue, 'scheduled'))
            mid = cur.lastrowid
            state = 'inserted'
        old = db.execute('select notes from matches where id=?', (mid,)).fetchone()[0] or ''
        if NOTE not in old:
            db.execute('update matches set notes=? where id=?', ((old + ' | ' if old else '') + NOTE, mid))
        print('m-%d %s stage %d %s %d-%d venue %d' % (mid, state, stage, tm, a, b, venue))
    db.commit()
    print('done')


if __name__ == '__main__':
    main()
