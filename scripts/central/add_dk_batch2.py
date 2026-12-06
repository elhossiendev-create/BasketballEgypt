# -*- coding: utf-8 -*-
import sqlite3
db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
cur = db.cursor()
def team_id(tid, name):
    r = cur.execute("select t.id from tournament_teams tt join teams t on t.id=tt.team_id where tt.tournament_id=? and t.name_ar=?", (tid, name)).fetchone()
    if not r: raise SystemExit("NO TEAM %s in t%s" % (name, tid))
    return r[0]
R = [
 (91,'2026-09-25','شباب بلقاس',19,10,'ميت غمر'),
 (91,'2026-09-25','الحوار',38,10,'م ش دمياط'),
 (91,'2026-09-25','م ش ستاد المنصورة',16,12,'أكاديمية فيبا ستارز'),
 (92,'2026-09-25','ميت غمر',39,10,'شباب بلقاس'),
 (92,'2026-09-25','الحوار',33,10,'م ش دمياط'),
 (92,'2026-09-25','أكاديمية فيبا ستارز',29,28,'م ش ستاد المنصورة'),
 (92,'2026-09-25','جزيرة الورد',36,2,'نادي دمياط'),
 (93,'2026-09-23','جزيرة الورد أ',46,13,'الحوار ب'),
 (93,'2026-09-23','الحوار أ',50,18,'جزيرة الورد ب'),
 (93,'2026-09-23','م ش ستاد المنصورة',72,24,'وادي دجلة'),
 (93,'2026-09-23','م ش دمياط',58,18,'شباب بلقاس'),
 (94,'2026-09-24','وادي دجلة',41,15,'ميت غمر'),
 (94,'2026-09-24','نادي دمياط',34,9,'نادي المنصورة'),
 (94,'2026-09-24','جزيرة الورد أ',64,3,'م ش ستاد المنصورة ب'),
 (94,'2026-09-24','الحوار أ',38,22,'الحوار ب'),
 (94,'2026-09-24','م ش ستاد المنصورة أ',37,21,'جزيرة الورد ب'),
 (94,'2026-09-24','جامعة المنصورة',22,20,'شباب بلقاس'),
]

nadd = nalready = 0
for tid, d, na, sa, sb, nb in R:
    a, b = team_id(tid, na), team_id(tid, nb)
    rows = cur.execute("select id,match_date,status,score_a,score_b,team_a_id from matches where tournament_id=? and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?)) order by match_date", (tid, a, b, b, a)).fetchall()
    if not rows:
        print("UNMATCHED t%s %s %s x %s" % (tid, d, na, nb)); continue
    open_rows = [m for m in rows if m['status'] == 'scheduled']
    exact_open = [m for m in open_rows if m['match_date'] == d]
    if exact_open:
        m = exact_open[0]
    elif open_rows:
        m = open_rows[0]
    else:
        m = rows[0]
        got = (m['score_a'], m['score_b']) if m['team_a_id'] == a else (m['score_b'], m['score_a'])
        if m['status'] == 'finished' and got == (sa, sb):
            nalready += 1; print("already t%s %s %s %s-%s %s" % (tid, d, na, sa, sb, nb))
        else:
            print("CONFLICT t%s %s %s x %s: card %s-%s vs db %s-%s (%s)" % (tid, d, na, nb, sa, sb, got[0], got[1], m['match_date']))
        continue
    wa, wb = (sa, sb) if m['team_a_id'] == a else (sb, sa)
    wo = 1 if sorted([wa, wb]) == [0, 20] else 0
    try:
        cur.execute("update matches set score_a=?, score_b=?, status='finished', is_walkover=?, match_date=? where id=?",
            (wa, wb, wo, d, m['id']))
    except sqlite3.IntegrityError:
        print("DUPBLOCK t%s %s %s x %s (fixture id %s date %s)" % (tid, d, na, nb, m['id'], m['match_date'])); continue
    nadd += 1
    flag = "" if m['match_date'] == d else "  [DATE %s->%s]" % (m['match_date'], d)
    print("entered t%s %s %s %s-%s %s%s" % (tid, d, na, sa, sb, nb, flag))

db.commit()
print("== fixes:%d added:%d already:%d" % (nfix, nadd, nalready))
