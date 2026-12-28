# -*- coding: utf-8 -*-
"""Giza region placement rounds 5–8 (2026/2027) from the three official sheets (28 Dec 2026).

Sheets the owner sent:
  1) Giza U18 boys, placement 5–8 — teams زايد بونداك · مصر للتأمين · أبو الهول · الترسانة.
     «زايد بونداك» = «زايد يونايتد» (owner-confirmed 28 Dec 2026), so its three matches are written
     here against the existing team row (id 242, club-c158); no new team is created.
  2) Giza U20 boys, placement 5–8 — نيوجيزة · صيد الدقي · 6 أكتوبر · الزمالك, all at
     صالة جامعة مصر للعلوم والتكنولوجيا (venue created here).
  3) Giza U18 girls, placement 5–8 — already recorded as stage 331 (matches 5881–5886), verified
     against the sheet: same teams, times and venues, so nothing is written for it.

Reading rule: the team printed first in each sheet row is the home side (team_a), the second is
team_b; the printed time is 24h.

Idempotent: keyed by (stage, date, the two teams).

Usage: giza_placement_58_2026_12_28.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
NOTE = ('من جدول منطقة الجيزة الرسمي (الدور النهائي — تحديد المراكز من الخامس إلى الثامن ٢٠٢٦/٢٠٢٧).'
        ' الجدول الرسمي مكتوب فيه «زايد بونداك» وهو نفسه «زايد يونايتد».')

TEAMS = {  # ids that already exist in the database
    'تأمين': 269,      # مصر للتأمين (أ)
    'أبو الهول': 214,
    'الترسانة': 212,
    'نيو جيزة': 210,
    'صيد الدقي': 289,
    '6 أكتوبر': 207,
    'الزمالك': 209,
    'زايد': 242,      # زايد يونايتد — the official sheet spells it «زايد بونداك» (owner-confirmed 28 Dec)
}

# (tournament, stage name, [(date, time, home, away, venue)])
ROUNDS = [
    (46, 'تحديد المراكز من الخامس إلى الثامن', [
        ('2026-12-28', '16:00', 'نيو جيزة', 'الزمالك', 'MUST'),
        ('2026-12-28', '18:00', 'صيد الدقي', '6 أكتوبر', 'MUST'),
        ('2026-12-29', '18:00', 'نيو جيزة', '6 أكتوبر', 'MUST'),
        ('2026-12-29', '20:00', 'الزمالك', 'صيد الدقي', 'MUST'),
        ('2026-12-31', '16:00', '6 أكتوبر', 'الزمالك', 'MUST'),
        ('2026-12-31', '18:00', 'نيو جيزة', 'صيد الدقي', 'MUST'),
    ]),
    (38, 'تحديد المراكز من الخامس إلى الثامن', [
        ('2026-12-28', '18:30', 'تأمين', 'أبو الهول', 'ZAID'),
        ('2026-12-30', '18:30', 'الترسانة', 'تأمين', 80),
        ('2027-01-01', '17:00', 'أبو الهول', 'الترسانة', 77),
        ('2026-12-28', '17:00', 'زايد', 'الترسانة', 89),
        ('2026-12-30', '17:00', 'زايد', 'أبو الهول', 80),
        ('2027-01-01', '18:30', 'زايد', 'تأمين', 109),
    ]),
]
VENUES = {'MUST': 'صالة جامعة مصر للعلوم والتكنولوجيا', 'ZAID': 'ملعب زايد بونداك'}
GROUPS = {
    46: ['نيو جيزة', 'صيد الدقي', '6 أكتوبر', 'الزمالك'],
    38: ['تأمين', 'أبو الهول', 'الترسانة', 'زايد'],
}


def venue_id(db, key):
    if isinstance(key, int):
        return key
    row = db.execute('select id from venues where name_ar=?', (VENUES[key],)).fetchone()
    if row:
        return row[0]
    return db.execute('insert into venues(name_ar) values(?)', (VENUES[key],)).lastrowid


def stage_and_group(db, tour, name, teams):
    row = db.execute('select id from stages where tournament_id=? and name_ar=?', (tour, name)).fetchone()
    if row:
        sid = row[0]
    else:
        ordinal = (db.execute('select max(ordinal) from stages where tournament_id=?', (tour,)).fetchone()[0] or 0) + 1
        sid = db.execute('insert into stages(tournament_id,name_ar,ordinal,has_standings) values(?,?,?,1)',
                         (tour, name, ordinal)).lastrowid
    grow = db.execute('select id from groups where stage_id=?', (sid,)).fetchone()
    if grow:
        gid = grow[0]
    else:
        gid = db.execute('insert into groups(stage_id,name_ar,ordinal) values(?,?,1)', (sid, name)).lastrowid
    for t in teams:
        if not db.execute('select 1 from group_teams where group_id=? and team_id=?', (gid, t)).fetchone():
            db.execute('insert into group_teams(group_id,team_id) values(?,?)', (gid, t))
    return sid, gid


def main():
    db = sqlite3.connect(DB)
    for tour, name, rows in ROUNDS:
        sid, gid = stage_and_group(db, tour, name, [TEAMS[t] for t in GROUPS[tour]])
        for date, tm, home, away, vk in rows:
            a, b = TEAMS[home], TEAMS[away]
            vid = venue_id(db, vk)
            row = db.execute('select id from matches where stage_id=? and match_date=? and '
                             '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                             (sid, date, a, b, b, a)).fetchone()
            if row:
                mid = row[0]
                db.execute('update matches set team_a_id=?, team_b_id=?, match_time=?, venue_id=?, '
                           'group_id=coalesce(group_id,?) where id=?', (a, b, tm, vid, gid, mid))
                state = 'updated'
            else:
                mid = db.execute('insert into matches(tournament_id,stage_id,group_id,match_date,match_time,'
                                 'team_a_id,team_b_id,venue_id,status) values(?,?,?,?,?,?,?,?,?)',
                                 (tour, sid, gid, date, tm, a, b, vid, 'scheduled')).lastrowid
                state = 'inserted'
            old = db.execute('select notes from matches where id=?', (mid,)).fetchone()[0] or ''
            if NOTE not in old:
                db.execute('update matches set notes=? where id=?', ((old + ' | ' if old else '') + NOTE, mid))
            print('m-%d %s stage %d %s %s %s-%s venue %s' % (mid, state, sid, date, tm, home, away, vid))
    db.commit()
    print('done')


if __name__ == '__main__':
    main()
