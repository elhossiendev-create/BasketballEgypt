# -*- coding: utf-8 -*-
"""Owner's decisions (29 Dec 2026) on the Qena / Luxor / Red Sea results:

  1. create the two missing competitions for the branch (U20 boys, U18 girls) with a final-round stage,
     and a final-round stage under the U16 girls competition (79);
  2. create the three team names the posts use and link them to the right branch;
  3. create the Suhag hall and attach it to the first-division women's match 5926;
  4. enter the seven fixtures those decisions unblock.

Idempotent: every row is looked up by name first. Usage: qena_redsea_competitions_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
REGION = 12          # قنا والأقصر والبحر الأحمر
SRC = ('نتيجة من بوست عام على صفحة أسامة الشيخ (اللجنة الإعلامية لاتحاد السلة فرع قنا والأقصر '
       'والبحر الأحمر)، قرأها المالك ٢٩ ديسمبر ٢٠٢٦')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def club(name, region=REGION):
    r = c.execute('select id from clubs where name_ar=?', (name,)).fetchone()
    if r:
        return r['id']
    print('CLUB  +', name)
    if APPLY:
        cur = c.execute('insert into clubs(name_ar,region_id,governorate) values(?,?,?)', (name, region, 'قنا'))
        return cur.lastrowid
    return None


def team(name, club_name=None, region=REGION):
    r = c.execute('select id from teams where name_ar=?', (name,)).fetchone()
    if r:
        return r['id']
    cid = club(club_name or name, region)
    print('TEAM  +', name, '(club', cid, ')')
    if APPLY:
        cur = c.execute('insert into teams(club_id,name_ar) values(?,?)', (cid, name))
        return cur.lastrowid
    return None


def tournament(name, age_group):
    r = c.execute('select id from tournaments where name_ar=?', (name,)).fetchone()
    if r:
        return r['id']
    print('TOURN +', name)
    if APPLY:
        cur = c.execute("""insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status)
                           values(1,?,?,1,?,'active')""", (REGION, age_group, name))
        return cur.lastrowid
    return None


def stage(tid, name, ordinal, stype='knockout', has_standings=0):
    r = c.execute('select id from stages where tournament_id=? and name_ar=?', (tid, name)).fetchone()
    if r:
        return r['id']
    print('STAGE +', name, '(tournament', tid, ')')
    if APPLY:
        cur = c.execute("""insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type)
                           values(?,?,?,?,?)""", (tid, name, ordinal, has_standings, stype))
        return cur.lastrowid
    return None


# 1) competitions + stages
T20 = tournament('منطقة قنا والأقصر والبحر الأحمر ناشئين تحت 20 سنة', 7)
S20 = stage(T20, 'الدور النهائي', 1)
T18G = tournament('منطقة قنا والأقصر والبحر الأحمر ناشئات تحت 18 سنة', 6)
S18G = stage(T18G, 'الدور النهائي', 1)
S79F = stage(79, 'الدور النهائي', 2)

# 2) teams the posts name
TMADINA = team('م ش مدينة قنا', 'م ش مدينة قنا')
TSTAD = team('استاد قنا', 'استاد قنا')
TSAHA = team('الساحة', 'الساحة')

# 3) the two halls the posts name
r = c.execute('select id from venues where name_ar=?', ('ملعب استاد قنا',)).fetchone()
if r:
    VSTAD = r['id']
else:
    print('VENUE + ملعب استاد قنا')
    VSTAD = None
    if APPLY:
        VSTAD = c.execute('insert into venues(name_ar,region_id) values(?,?)', ('ملعب استاد قنا', REGION)).lastrowid
if APPLY and VSTAD:
    c.execute('update matches set venue_id=? where id in (5927,5928) and venue_id is null', (VSTAD,))

# 3b) Suhag hall
r = c.execute('select id from venues where name_ar=?', ('ملعب سوهاج',)).fetchone()
if r:
    VSUHAG = r['id']
else:
    print('VENUE + ملعب سوهاج')
    VSUHAG = None
    if APPLY:
        VSUHAG = c.execute('insert into venues(name_ar,region_id) values(?,?)', ('ملعب سوهاج', 8)).lastrowid
if APPLY and VSUHAG:
    c.execute('update matches set venue_id=? where id=5926 and venue_id is null', (VSUHAG,))

# 4) fixtures
FIX = [
    (T20, S20, '2026-12-28', 385, 394, 44, 29, 'VSTAD', 'بطولة منطقة قنا ناشئين ٢٠ سنة — ملعب استاد قنا'),
    (T20, S20, '2026-12-27', TMADINA, 394, 52, 28, 'VSTAD', 'بطولة منطقة قنا ناشئين ٢٠ سنة'),
    (T18G, S18G, '2026-12-20', 387, 398, 34, 33, None, 'نهائي ناشئات ١٨ سنة (قنا/الأقصر/البحر الأحمر) — ملعب الغردقة'),
    (79, S79F, '2026-12-10', 398, 394, 36, 30, None, 'قبل نهائي ناشئات ١٦'),
    (79, S79F, '2026-12-10', 390, 387, 41, 14, None, 'قبل نهائي ناشئات ١٦'),
    (79, S79F, '2026-12-11', 390, 398, 50, 53, None, 'نهائي ناشئات ١٦ — الرياضات البحرية بطلة'),
    (79, S79F, '2026-12-11', 394, 387, 44, 23, None, 'ناشئات ١٦ — مباراة المركز الثالث'),
]
added = 0
for tid, sid, d, a, b, sa, sb, ven, note in FIX:
    if ven == 'VSTAD':
        ven = VSTAD
    if not (tid and sid and a and b):
        print('SKIP  (unresolved ids)', d, a, b)
        continue
    row = c.execute('select id from matches where match_date=? and team_a_id=? and team_b_id=?', (d, a, b)).fetchone()
    if row:
        print('EXISTS', d, row['id'])
        continue
    print('ADD   ', d, a, b, '%d-%d' % (sa, sb))
    added += 1
    if APPLY:
        c.execute("""insert into matches(tournament_id,stage_id,match_date,venue_id,team_a_id,team_b_id,score_a,score_b,
                     status,is_walkover,result_missing,version,notes,sheet_verified)
                     values(?,?,?,?,?,?,?,?,'finished',0,0,1,?,1)""",
                  (tid, sid, d, ven, a, b, sa, sb, note + ' — ' + SRC))
if APPLY:
    c.commit()
print('fixtures added:', added, '' if APPLY else '(dry run)')
