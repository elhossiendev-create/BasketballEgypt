import sqlite3, json, re

def norm(s):
    if s is None: return ''
    s = str(s).strip().replace('ى','ي').replace('ئ','ي').replace('ؤ','و')
    s = re.sub('[أإآ]','ا',s).replace('ة','ه')
    s = re.sub(r'[.\s]+','',s)
    s = s.replace('الاتحادالسكندري','الاتحاد')
    s = s.replace('الجهادالرياضي','الجهاد').replace('رايهالاسكندريه','رايه').replace('سبووتنج','سبورتنج')
    return s

con = sqlite3.connect('/tmp/central/multi_v3.db')
con.row_factory = sqlite3.Row

# team lookup per stage from existing matches
def stage_teams(stage_id):
    out = {}
    for r in con.execute("""SELECT ta.id aid, ta.name_ar an, tb.id bid, tb.name_ar bn FROM matches m
        JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id WHERE m.stage_id=?""", (stage_id,)):
        out[norm(r['an'])] = r['aid']; out[norm(r['bn'])] = r['bid']
    return out

updates = [u for u in json.load(open('/tmp/alex/updates.json')) if u['sa'] != u['sb']]
print('updates to apply:', len(updates))
n = 0
for u in updates:
    cur = con.execute("UPDATE matches SET score_a=?, score_b=?, status='finished', is_walkover=?, result_missing=0, version=version+1 WHERE id=? AND status='scheduled'",
                      (u['sa'], u['sb'], u['wo'], u['id']))
    assert cur.rowcount == 1, f"update failed for {u['id']}"
    n += 1
print('applied updates:', n)

ADD = [
 (6, 36, 85, '2026-09-16', 'الجيش ب', 'الاوليمبى ب', 36, 48),
 (6, 36, 85, '2026-09-16', 'الصيد', 'وادى دجلة', 8, 37),
 (6, 36, 85, '2026-09-16', 'سان مارك ب', 'النوبى العام', 30, 31),
 (6, 36, 85, '2026-09-16', 'الجياد أ', 'الجياد ب', 64, 27),
 (6, 36, 85, '2026-09-16', 'سموحة ب', 'اليخت', 43, 40),
 (6, 36, 85, '2026-09-16', 'المنتصر ب', 'سبورتنج ب', 16, 44),
 (6, 36, 85, '2026-09-16', 'الترام', 'سموحة ج', 34, 25),
 (8, 53, 131, '2026-11-03', 'نجوم النصر ب', 'سبورتنج ج', 21, 25),
 (8, 53, 131, '2026-11-03', 'نجوم النصر أ', 'م.ش.الشلالات', 24, 14),
]
caches = {}
nid = con.execute('SELECT max(id) FROM matches').fetchone()[0]
m = 0
for tid, sid, gid, dt, a, b, sa, sb in ADD:
    if sid not in caches: caches[sid] = stage_teams(sid)
    lut = caches[sid]
    aid, bid = lut.get(norm(a)), lut.get(norm(b))
    assert aid and bid, f"team missing: {a}/{b}"
    nid += 1
    con.execute("""INSERT INTO matches(id, tournament_id, stage_id, group_id, match_date, team_a_id, team_b_id,
                   score_a, score_b, status, is_walkover, result_missing, version)
                   VALUES (?,?,?,?,?,?,?,?,?,'finished',0,0,1)""",
                (nid, tid, sid, gid, dt, aid, bid, sa, sb))
    print(f'added id={nid} t{tid} {dt} {a} {sa}-{sb} {b}')
    m += 1
con.commit()
print('applied additions:', m)
