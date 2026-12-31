# -*- coding: utf-8 -*-
"""Kafr El-Sheikh girls U16 table: the official harvest poster ranks نادي دسوق first and
مركز التنمية الشبابية بدسوق second, while the published table we stored had نادي بيلا first.

Owner via Main (31 Dec 2026): the poster decides the placings, so the two teams the poster names take
the top two rows. Every other row keeps the numbers the federation published and follows in the
published order; no played/won/lost/difference/point value is changed or invented.

Idempotent. Usage: kfs_u16_girls_table_2026_12_31.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
T = 69  # منطقة كفر الشيخ ناشئات تحت 16 سنة
SRC = 'البوستر الرسمي «حصاد الموسم» — فرع كفر الشيخ (٣١ ديسمبر ٢٠٢٦): البطل نادي دسوق والوصيف مركز التنمية الشبابية بدسوق؛ الأرقام من الجدول المنشور'
NOTE = 'الترتيب بحسب البوستر الرسمي للبطل والوصيف؛ باقي الفرق بترتيب الجدول المنشور وأرقامه كما نُشرت'
ROWS = [(1, 'نادي دسوق', 9, 7, 2, 47, 16),
        (2, 'مركز التنمية الشبابية بدسوق', 10, 5, 5, -2, 15),
        (3, 'نادي بيلا', 9, 9, 0, 172, 18),
        (4, 'أكاديمية زون', 10, 4, 6, -25, 13),
        (5, 'اتحاد دسوق', 10, 4, 6, -34, 13),
        (6, 'نادي ميت علوان', 10, 0, 10, -158, 7)]
c = sqlite3.connect('/tmp/central/multi_v3.db')
cur = [(r[0], r[1], r[2], r[3], r[4], r[5], r[6]) for r in
       c.execute('select rank,team_name,played,wins,losses,diff,pts from imported_standings where tournament_id=? order by rank', (T,))]
if cur == ROWS:
    print('already correct'); sys.exit()
print('old:', cur)
print('new:', ROWS)
if APPLY:
    c.execute('delete from imported_standings where tournament_id=?', (T,))
    for rank, name, p, w, l, d, pts in ROWS:
        c.execute("""insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,
                     pf,pa,diff,pts,escalation_pts,source,note) values(?,NULL,?,?,?,?,?,NULL,NULL,?,?,NULL,?,?)""",
                  (T, rank, name, p, w, l, d, pts, SRC, NOTE))
    c.commit()
    print('written')
print('applied' if APPLY else 'dry run')
