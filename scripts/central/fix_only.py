# -*- coding: utf-8 -*-
import sqlite3
db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
cur = db.cursor()

def team_id(tid, name):
    r = cur.execute("select t.id from tournament_teams tt join teams t on t.id=tt.team_id where tt.tournament_id=? and t.name_ar=?", (tid, name)).fetchone()
    if not r: raise SystemExit("NO TEAM %s in t%s" % (name, tid))
    return r[0]

# ---- PART 1: swap flipped scores (audit vs re-read cards) ----
FIXES = [
 (98,'2026-10-19','الحوار','جزيرة الورد'),
 (94,'2026-10-08','نادي دمياط','الحوار أ'),
 (94,'2026-10-08','نادي المنصورة','م ش ستاد المنصورة أ'),
 (93,'2026-10-21','جزيرة الورد ب','جزيرة الورد أ'),
 (94,'2026-10-22','الحوار ب','ميت غمر'),
 (96,'2026-10-04','جامعة المنصورة','جزيرة الورد'),
 (94,'2026-10-01','جامعة المنصورة','الحوار أ'),
 (94,'2026-10-01','م ش ستاد المنصورة أ','وادي دجلة'),
 (94,'2026-10-01','الحوار ب','جزيرة الورد أ'),
 (94,'2026-10-01','نادي المنصورة','ميت غمر'),
 (93,'2026-09-30','وادي دجلة','جزيرة الورد أ'),
 (93,'2026-09-30','جزيرة الورد ب','الحوار ب'),
 (93,'2026-09-30','شباب بلقاس','م ش ستاد المنصورة'),
 (93,'2026-10-07','جزيرة الورد ب','م ش دمياط'),
 (96,'2026-09-27','شباب بلقاس','م ش دمياط'),
 (98,'2026-09-28','شباب بلقاس','جزيرة الورد'),
 (98,'2026-09-28','م ش ستاد المنصورة','الحوار'),
 (95,'2026-09-28','شباب بلقاس','جزيرة الورد'),
 (95,'2026-09-28','م ش ستاد المنصورة','الحوار'),
 (91,'2026-10-02','م ش دمياط','جزيرة الورد'),
]
nfix = 0
for tid, d, na, nb in FIXES:
    a, b = team_id(tid, na), team_id(tid, nb)
    m = cur.execute("select id,score_a,score_b,team_a_id from matches where tournament_id=? and match_date=? and status='finished' and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))", (tid, d, a, b, b, a)).fetchone()
    if not m:
        print("FIX-MISS t%s %s %s x %s" % (tid, d, na, nb)); continue
    wo = 1 if sorted([m['score_a'], m['score_b']]) == [0, 20] else 0
    cur.execute("update matches set score_a=?, score_b=?, is_walkover=? where id=?",
        (m['score_b'], m['score_a'], wo, m['id']))
    nfix += 1
    print("FIXED t%s %s %s %s-%s %s (swapped)" % (tid, d, na, m['score_b'], m['score_a'], nb))

db.commit()
print("fixes done:", nfix)
