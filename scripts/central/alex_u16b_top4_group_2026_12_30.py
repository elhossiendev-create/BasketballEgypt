# -*- coding: utf-8 -*-
"""Alexandria U16 boys — the top-4 placement group («المراكز ١–٤») of the finals, 30 Dec 2026.

Source: the zone's own drive sheet «16اولاد.xlsx» (فولدر «نتائج موسم 2026-2027»), tab
«من الاولى الى الرابع»: a four-team round robin (سموحة أ، الاتحاد أ، الجياد أ، سبورتنج أ) with
six fixtures. Two were played on 30 Dec and are already recorded (m-5950 / m-5951, imported from
the official box scores). The other four have a date only in the sheet — no time and no hall —
so they are created with match_date set and match_time / venue_id left NULL (owner via Main,
30 Dec 2026: «ضيف الأربع ماتشات الباقية بالتاريخ بس … ماتخمنش مكان»).

This script
  * ensures the group «المراكز ١–٤» exists in tournament 6 / stage 295,
  * ensures the four remaining fixtures exist (found by stage + teams + date),
  * points all six matches at that group.
Idempotent. Run recompute_group_standings.py <group id> afterwards to publish the table.

Usage: alex_u16b_top4_group_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
TOUR, STAGE = 6, 295
GROUP_NAME = 'المراكز ١–٤'
ITTIHAD, HORSES, SMOUHA, SPORTING = 44, 49, 39, 33

# date, team_a, team_b — exactly the sheet's own order, date only (no time, no hall)
FIXTURES = [
    ('2026-12-31', SPORTING, ITTIHAD),
    ('2026-12-31', HORSES, SMOUHA),
    ('2027-01-01', HORSES, SPORTING),
    ('2027-01-01', SMOUHA, ITTIHAD),
]
PLAYED = [(ITTIHAD, HORSES, '2026-12-30'), (SMOUHA, SPORTING, '2026-12-30')]
NOTE = ('مصدر الترتيب: شيت منطقة الإسكندرية الرسمي «16اولاد.xlsx» — تاب «من الاولى الى الرابع». '
        'التاريخ من الشيت؛ الوقت والصالة مش معلنين في الشيت فمسيبينهم فاضيين.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def ensure_group():
    r = c.execute('select id from groups where stage_id=? and name_ar=?', (STAGE, GROUP_NAME)).fetchone()
    if r:
        return r['id']
    gid = (c.execute('select max(id) from groups').fetchone()[0] or 0) + 1
    c.execute('insert into groups(id,stage_id,name_ar,ordinal,is_official) values(?,?,?,?,1)',
              (gid, STAGE, GROUP_NAME, 1))
    print('created group', gid, GROUP_NAME)
    return gid


def find_match(a, b, d):
    r = c.execute("""select id from matches where tournament_id=? and stage_id=? and team_a_id=?
                     and team_b_id=? and match_date=?""", (TOUR, STAGE, a, b, d)).fetchone()
    return r['id'] if r else None


def main():
    gid = ensure_group()
    print('group', gid)
    for d, a, b in FIXTURES:
        mid = find_match(a, b, d)
        if mid is None:
            print('  fixture missing:', d, a, 'x', b)
            if APPLY:
                mid = (c.execute('select max(id) from matches').fetchone()[0] or 0) + 1
                c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,match_time,
                             venue_id,team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,
                             version,sheet_verified,notes)
                             values(?,?,?,?,?,NULL,NULL,?,?,NULL,NULL,'scheduled',0,0,1,1,?)""",
                          (mid, TOUR, STAGE, gid, d, a, b, NOTE))
                print('  created', mid)
        else:
            print('  fixture', mid, d, a, 'x', b)
        if APPLY and mid is not None:
            c.execute('update matches set group_id=? where id=?', (gid, mid))
    for a, b, d in PLAYED:
        mid = find_match(a, b, d)
        print('  played', mid, d, a, 'x', b)
        if APPLY and mid is not None:
            c.execute('update matches set group_id=? where id=?', (gid, mid))
    if APPLY:
        c.commit()
    print('applied' if APPLY else 'dry run')


main()
