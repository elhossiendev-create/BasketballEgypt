import sqlite3, re

def norm(s):
    if s is None: return ''
    s = str(s).strip().replace('ى','ي').replace('ئ','ي').replace('ؤ','و')
    s = re.sub('[أإآ]','ا',s).replace('ة','ه')
    s = re.sub(r'[.\s]+','',s)
    s = s.replace('الاتحادالسكندري','الاتحاد')
    return s

con = sqlite3.connect('/tmp/central/multi_v3.db')
con.row_factory = sqlite3.Row

# enroll teams
con.execute("INSERT OR IGNORE INTO tournament_teams(tournament_id, team_id) VALUES (12, 318)")
con.execute("INSERT OR IGNORE INTO tournament_teams(tournament_id, team_id) VALUES (14, 480)")
con.execute("INSERT OR IGNORE INTO group_teams(group_id, team_id) VALUES (169, 318)")
con.execute("INSERT OR IGNORE INTO group_teams(group_id, team_id) VALUES (186, 480)")

def stage_teams(stage_id):
    out = {}
    for r in con.execute("""SELECT ta.id aid, ta.name_ar an, tb.id bid, tb.name_ar bn FROM matches m
        JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id WHERE m.stage_id=?""", (stage_id,)):
        out[norm(r['an'])] = r['aid']; out[norm(r['bn'])] = r['bid']
    return out

lut74 = stage_teams(74); lut74[norm('أصحاب الجياد')] = 318
lut86 = stage_teams(86); lut86[norm('أصحاب الجياد')] = 480

ADD12 = [
 (12, 74, 169, '2026-09-14', 'م.ش.الحرمين', 'أصحاب الجياد', 15, 26),
 (12, 74, 169, '2026-09-21', 'أصحاب الجياد', 'الاتحاد ب', 36, 38),
 (12, 74, 169, '2026-09-24', 'أصحاب الجياد', 'سموحة', 24, 79),
 (12, 74, 169, '2026-09-28', 'توماس النوبى', 'أصحاب الجياد', 33, 40),
]
ADD14 = [
 (14, 86, 186, '2026-09-15', 'أصحاب الجياد', 'المسيحية', 49, 18),
 (14, 86, 186, '2026-09-19', 'أصحاب الجياد', 'الاوليمبى', 51, 66),
 (14, 86, 186, '2026-09-22', 'م ش الحرمين', 'أصحاب الجياد', 37, 65),
 (14, 86, 186, '2026-09-26', 'سان مارك', 'أصحاب الجياد', 82, 92),
 (14, 86, 186, '2026-10-03', 'المسيحية', 'أصحاب الجياد', 32, 57),
 (14, 86, 186, '2026-10-06', 'الاوليمبى', 'أصحاب الجياد', 73, 77),
 (14, 86, 186, '2026-10-10', 'أصحاب الجياد', 'م ش الحرمين', 87, 42),
 (14, 86, 186, '2026-10-13', 'أصحاب الجياد', 'سان مارك', 67, 57),
]
nid = con.execute('SELECT max(id) FROM matches').fetchone()[0]
for tid, sid, gid, dt, a, b, sa, sb in ADD12 + ADD14:
    lut = lut74 if sid == 74 else lut86
    aid, bid = lut.get(norm(a)), lut.get(norm(b))
    assert aid and bid, f"missing team {a}/{b}"
    nid += 1
    con.execute("""INSERT INTO matches(id, tournament_id, stage_id, group_id, match_date, team_a_id, team_b_id,
                   score_a, score_b, status, is_walkover, result_missing, version)
                   VALUES (?,?,?,?,?,?,?,?,?,'finished',0,0,1)""",
                (nid, tid, sid, gid, dt, aid, bid, sa, sb))
    print(f'added id={nid} t{tid} {dt} {a} {sa}-{sb} {b}')
con.commit()
print('done')
