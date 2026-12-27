# -*- coding: utf-8 -*-
"""Cairo region U18 boys, placement 1-4 — Al Ahly 97-53 Zohour, Sunday 27 Dec 2026.

Sources (official Cairo-region posters the owner sent via Main, 28 Dec 2026):
  * result/stat file «نهائيات منطقة القاهرة لكرة السلة — ملف إحصائيات المباراة — بطولة 18 سنة ناشئين»:
    POINTS 97/53, FIELD GOALS 37/71 vs 19/69, ASSISTS 24/8, REBOUNDS 51/36, 3 POINTS 9/24 vs 4/30.
    Layout: Zohour's logo on the left with 53, Al Ahly on the right with 97, so Al Ahly 97 – Zohour 53.
  * date: the owner confirmed both Cairo finals were played 27 Dec 2026.

Stage 322 is «تحديد المراكز من الأول إلى الرابع» for tournament 9 (Cairo U18 boys) and both teams
are in that placement group (24 Dec: Ahly 65-53 Telecom, Gezira 90-88 Zohour), so the match belongs
there. No player rows are written — team totals only, as printed on the file.

Idempotent: keyed by stage + date + the two teams.
Usage: cairo_u18b_placement_result_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR, STAGE = 9, 322
DATE = '2026-12-27'
AHLY, ZOHOUR = 1, 26  # team 1 is the record stage 322 already uses (match 5807); 333 is a duplicate Ahly row
SA, SB = 97, 53
# team totals as printed: pts, fgm, fga, p3m, p3a, ast, trb
TOTALS = {AHLY: dict(pts=97, fgm=37, fga=71, p3m=9, p3a=24, ast=24, trb=51),
          ZOHOUR: dict(pts=53, fgm=19, fga=69, p3m=4, p3a=30, ast=8, trb=36)}
NOTE = ('النتيجة والأرقام: ملف إحصائيات رسمي لمنطقة القاهرة (نهائيات منطقة القاهرة — بطولة ١٨ سنة ناشئين) '
        'الأهلي ٩٧ – ٥٣ الزهور، والتاريخ ٢٧ ديسمبر ٢٠٢٦ أكده المالك. أرقام فرق فقط، من غير أسماء لاعبين.')


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select id from matches where stage_id=? and match_date=? and '
                    '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                    (STAGE, DATE, AHLY, ZOHOUR, ZOHOUR, AHLY)).fetchone()
    if row:
        mid = row[0]
        c.execute('update matches set team_a_id=?, team_b_id=?, score_a=?, score_b=?, status=?, '
                  'sheet_verified=1, result_missing=0 where id=?',
                  (AHLY, ZOHOUR, SA, SB, 'finished', mid))
        state = 'updated'
    else:
        cur = c.execute('insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,'
                        'score_a,score_b,status,sheet_verified) values(?,?,?,?,?,?,?,?,1)',
                        (TOUR, STAGE, DATE, AHLY, ZOHOUR, SA, SB, 'finished'))
        mid = cur.lastrowid
        state = 'inserted'
    old = c.execute('select notes from matches where id=?', (mid,)).fetchone()[0] or ''
    if 'ملف إحصائيات رسمي لمنطقة القاهرة' not in old:
        c.execute('update matches set notes=? where id=?', ((old + ' | ' if old else '') + NOTE, mid))
    c.execute('create table if not exists box_scores(id integer primary key autoincrement, match_id integer, '
              'team_id integer, player_id integer, row_type text, sort_order integer, jersey text, name_ar text, '
              'name_en text, is_starter integer, is_captain integer, is_dnp integer, minutes real, fgm integer, '
              'fga integer, fg_pct real, p2m integer, p2a integer, p2_pct real, p3m integer, p3a integer, '
              'p3_pct real, ftm integer, fta integer, ft_pct real, orb integer, drb integer, trb integer, '
              'ast integer, tov integer, st integer, blk integer, pf integer, fd integer, plus_minus integer, '
              'eff integer, pts integer)')
    for tid, t in TOTALS.items():
        c.execute('delete from box_scores where match_id=? and team_id=? and row_type=?', (mid, tid, 'totals'))
        c.execute('insert into box_scores(match_id,team_id,row_type,sort_order,name_ar,fgm,fga,p3m,p3a,trb,ast,pts) '
                  'values(?,?,?,?,?,?,?,?,?,?,?,?)',
                  (mid, tid, 'totals', 99, 'المجموع', t['fgm'], t['fga'], t['p3m'], t['p3a'], t['trb'], t['ast'], t['pts']))
    c.commit()
    print('cairo u18 boys %d %s: Al Ahly %d-%d Zohour (totals rows written)' % (mid, state, SA, SB))
    return 0


if __name__ == '__main__':
    sys.exit(main())
