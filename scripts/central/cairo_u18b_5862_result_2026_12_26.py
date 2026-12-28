# -*- coding: utf-8 -*-
"""Cairo region U18 boys — الدورة المجمعة الثانية (stage 314): الزهور 79–68 المصرية للاتصالات.

Source: the owner passed the missing result through Main on 28 Dec 2026 for match m-5862
(السبت ٢٦ ديسمبر ٢٠٢٦، ١:٠٠ م، صالة ٤ باستاد القاهرة): الزهور ٧٩ – ٦٨ المصرية للاتصالات.
Home team is الزهور (team 26), so the score is written 79 / 68 on the a / b sides.

Idempotent: keyed by stage + date + the two teams. Also recomputes the standings of the
match's group (306) from its finished matches, so the published table never lags a result.

Usage: cairo_u18b_5862_result_2026_12_26.py
"""
import sqlite3
import subprocess
import sys

DB = '/tmp/central/multi_v3.db'
TOUR, STAGE = 9, 314
DATE = '2026-12-26'
ZOHOUR, TELECOM = 26, 22
SA, SB = 79, 68
NOTE = ('النتيجة من المالك (٢٨ ديسمبر ٢٠٢٦): الزهور ٧٩ – ٦٨ المصرية للاتصالات، السبت ٢٦ ديسمبر ٢٠٢٦، '
        '١:٠٠ م، صالة ٤ باستاد القاهرة.')


def main():
    c = sqlite3.connect(DB)
    row = c.execute('select id, group_id from matches where stage_id=? and match_date=? and '
                    '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                    (STAGE, DATE, ZOHOUR, TELECOM, TELECOM, ZOHOUR)).fetchone()
    if row:
        mid, gid = row
        c.execute('update matches set team_a_id=?, team_b_id=?, score_a=?, score_b=?, status=?, '
                  'result_missing=0, group_id=coalesce(group_id, 306) where id=?',
                  (ZOHOUR, TELECOM, SA, SB, 'finished', mid))
        state = 'updated'
    else:
        cur = c.execute('insert into matches(tournament_id,stage_id,group_id,match_date,team_a_id,'
                        'team_b_id,score_a,score_b,status) values(?,?,?,?,?,?,?,?,?)',
                        (TOUR, STAGE, 306, DATE, ZOHOUR, TELECOM, SA, SB, 'finished'))
        mid, gid = cur.lastrowid, 306
        state = 'inserted'
    old = c.execute('select notes from matches where id=?', (mid,)).fetchone()[0] or ''
    if 'النتيجة من المالك' not in old:
        c.execute('update matches set notes=? where id=?', ((old + ' | ' if old else '') + NOTE, mid))
    c.commit()
    gid = gid or c.execute('select group_id from matches where id=?', (mid,)).fetchone()[0]
    if gid:
        subprocess.run([sys.executable, '/tmp/gm/scripts/central/recompute_group_standings.py', str(gid)],
                       check=False)
    print('m-%d %s: الزهور %d - %d المصرية للاتصالات (group %s)' % (mid, state, SA, SB, gid))


if __name__ == '__main__':
    main()
