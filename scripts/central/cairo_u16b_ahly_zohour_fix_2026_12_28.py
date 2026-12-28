# -*- coding: utf-8 -*-
"""Owner correction (via Main, 28 Dec 2026): the Al Ahly 97-53 Zohour game is U16, not U18.

It was recorded on 27 Dec as a new U18 match (5887) inside stage 322 from a Cairo-region stats
file; the owner says it is the U16 game. The U16 fixture for the same day already exists as
match 5875 (stage 318, الأهلي (أ) × الزهور (أ), 27 Dec 14:00), which had no result — so the
score and the printed team totals move there and the wrongly created 5887 is removed.

Numbers (unchanged, from the official file): Al Ahly 97 - Zohour 53; FG 37/71 vs 19/69,
3P 9/24 vs 4/30, rebounds 51/36, assists 24/8.

Usage: cairo_u16b_ahly_zohour_fix_2026_12_28.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
U16_MATCH = 5875
WRONG_MATCH = 5887
AHLY, ZOHOUR = 101, 107
SA, SB = 97, 53
TOTALS = {AHLY: dict(pts=97, fgm=37, fga=71, p3m=9, p3a=24, ast=24, trb=51),
          ZOHOUR: dict(pts=53, fgm=19, fga=69, p3m=4, p3a=30, ast=8, trb=36)}
NOTE = ('النتيجة والأرقام: ملف إحصائيات رسمي لمنطقة القاهرة — الأهلي ٩٧ – ٥٣ الزهور. '
        'المالك أكد (٢٨ ديسمبر ٢٠٢٦) إن الماتش ده تحت ١٦ مش تحت ١٨. أرقام فرق فقط، من غير أسماء لاعبين.')


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select team_a_id,team_b_id from matches where id=?', (U16_MATCH,)).fetchone()
    assert row == (AHLY, ZOHOUR), row
    c.execute("update matches set score_a=?, score_b=?, status='finished', sheet_verified=1, "
              "result_missing=0, notes=? where id=?", (SA, SB, NOTE, U16_MATCH))
    for tid, t in TOTALS.items():
        c.execute('delete from box_scores where match_id=? and team_id=? and row_type=?', (U16_MATCH, tid, 'totals'))
        c.execute('insert into box_scores(match_id,team_id,row_type,sort_order,name_ar,fgm,fga,p3m,p3a,trb,ast,pts) '
                  'values(?,?,?,?,?,?,?,?,?,?,?,?)',
                  (U16_MATCH, tid, 'totals', 99, 'المجموع', t['fgm'], t['fga'], t['p3m'], t['p3a'],
                   t['trb'], t['ast'], t['pts']))
    # the wrongly created U18 row and everything attached to it
    for tbl in ('box_scores', 'box_team_stats', 'box_match_meta'):
        try:
            c.execute('delete from %s where match_id=?' % tbl, (WRONG_MATCH,))
        except sqlite3.OperationalError:
            pass
    c.execute('delete from matches where id=?', (WRONG_MATCH,))
    # its standings row for the duplicate Ahly record must go too
    c.execute('delete from standings where group_id=313 and team_id not in '
              '(select team_id from group_teams where group_id=313)')
    c.commit()
    print('u16 fix: 5875 = Al Ahly %d-%d Zohour (U16); 5887 removed from U18' % (SA, SB))
    return 0


if __name__ == '__main__':
    sys.exit(main())
