# -*- coding: utf-8 -*-
"""Owner's official Kafr El-Sheikh region tables (30 Dec 2026, via Main) for the boys U16, girls U14
and boys U20 leagues. Published exactly as the federation's sheet prints them — order and points as
published, even where the order does not follow the point difference — and no score is invented: the
source has no match list, so only the published table is stored.

Idempotent. Usage: kfs_tables_2026_12_30.py
"""
import sqlite3

DB = '/tmp/central/multi_v3.db'
SRC = 'جدول ترتيب رسمي — فرع كفر الشيخ (٣٠ ديسمبر ٢٠٢٦)'
NOTE = 'جدول ترتيب رسمي منشور؛ لا توجد قائمة مباريات في المصدر فلا يمكن إعادة حسابه من النتائج'
TABLES = {
    70: [(1, 'مركز التنمية الشبابية بدسوق', 10, 9, 1, 142, 19),
         (2, 'نادي كفر الشيخ', 10, 8, 2, 149, 18),
         (3, 'نادي ميت علوان', 10, 7, 3, 75, 16),
         (4, 'المشروع القومي', 10, 3, 7, -22, 13),
         (5, 'نادي دسوق (أ)', 9, 2, 7, -72, 10),
         (6, 'نادي دسوق (ب)', 9, 0, 9, -215, 7)],
    71: [(1, 'مركز شباب الشمارقة', 10, 10, 0, 360, 20),
         (2, 'نادي سيتي', 10, 7, 3, -23, 17),
         (3, 'نادي بيلا', 10, 7, 3, 26, 17),
         (4, 'مركز التنمية الشبابية بدسوق', 10, 3, 7, -57, 13),
         (5, 'أكاديمية زون', 10, 3, 7, -42, 12),
         (6, 'نادي دسوق', 10, 0, 10, -268, 9)],
    67: [(1, 'مركز التنمية الشبابية بدسوق', 4, 4, 0, 38, 8),
         (2, 'نادي كفر الشيخ', 4, 2, 2, 34, 6),
         (3, 'المشروع القومي', 4, 0, 4, -72, 4)],
}

c = sqlite3.connect(DB)
for tid, rows in TABLES.items():
    c.execute('delete from imported_standings where tournament_id=?', (tid,))
    for rank, name, p, w, l, diff, pts in rows:
        c.execute("""insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,losses,
                     pf,pa,diff,pts,escalation_pts,source,note) values(?,NULL,?,?,?,?,?,NULL,NULL,?,?,NULL,?,?)""",
                  (tid, rank, name, p, w, l, diff, pts, SRC, NOTE))
c.commit()
for tid in TABLES:
    print(tid, [tuple(r) for r in c.execute('select rank,team_name,played,wins,losses,diff,pts from imported_standings where tournament_id=? order by rank', (tid,))])
