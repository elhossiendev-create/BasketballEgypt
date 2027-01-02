# -*- coding: utf-8 -*-
"""ماتشات نهائي القاهرة ناشئات ١٦ على سجلي «الاهلي» (1) و«الزهور» (26) — قرار المالك ٢ يناير ٢٠٢٧.

«اللي صعد النهائيات فريق الاهلي والزهور المرتبط من غير أ او ب». الماتشين ٦٠٣٩ و٦٠٤٠ بس
بيتنقلوا على السجلين ١ و٢٦ (سجلات الدور الأول (أ)/(ب) مش بتتلمس)، والفريقين بيتضافوا لمجموعة
المراكز ١–٤ (325) عشان الجدول يبقى متماسك. idempotent.
Usage: cairo_finals_teams_2027_01_02.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
SWAP = {6039: (101, 1), 6040: (107, 26)}   # match id -> (old team_a, new team_a)
GROUP = 325

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
n = 0
for mid, (old, new) in SWAP.items():
    r = c.execute('select team_a_id, team_b_id from matches where id=?', (mid,)).fetchone()
    if not r:
        print('missing match', mid); continue
    if r['team_a_id'] == new:
        print('match %s already on team %s' % (mid, new)); continue
    if APPLY:
        c.execute('update matches set team_a_id=? where id=?', (new, mid))
    n += 1
    print('match %s: team_a %s -> %s' % (mid, r['team_a_id'], new))
for tid in (1, 26):
    if APPLY:
        c.execute('insert or ignore into group_teams(group_id,team_id) values(?,?)', (GROUP, tid))
    print('group', GROUP, 'team', tid, 'linked')
if APPLY:
    c.commit()
print('cairo finals teams: %d match(es) moved' % n)
