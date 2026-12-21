# -*- coding: utf-8 -*-
"""Cairo region U18 girls: the four placement fixtures of the second combined round (21 Dec 2026).

Source: the two official federation posters the owner sent (Cairo region finals, U18 girls, second
combined round, Monday 21 December 2026):
  Cairo Stadium, Hall 4 (places 1-4):  14:00 Al Ahly v Heliopolis, 16:00 Gezira v Misr Petrol
  Ain Shams University (places 5-8):   13:00 Shams v Misr Insurance, 15:00 Zohour v Madinat Nasr

The posters' own placement labels are not trusted (a label can belong to the line above or below),
so each match is filed under the group its two teams belong to in the database, from the first
combined round: group 287 (places 1-4) = Al Ahly, Heliopolis, Gezira, Misr Petrol;
group 288 (places 5-8) = Madinat Nasr, Zohour, Misr Insurance, Shams. Both pairs agree with that
split; only the label printed under Al Ahly v Heliopolis is wrong, and the database wins.

Idempotent: a fixture already in the database (same date and teams) is left alone.

Usage: cairo_u18g_round2.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TOUR = 11
STAGE = 258
GROUP_14 = 287
GROUP_58 = 288
DATE = '2026-12-21'
VENUE_STADIUM = 162   # صالة 4 باستاد القاهرة الدولي
VENUE_AINSHAMS = 175  # صالة جامعة عين شمس
NOTE = 'موعد ومكان من بوستر الاتحاد الرسمي (الدورة المجمعة الثانية 21 ديسمبر 2026)'

FIXTURES = [
    # (time, team_a, team_b, group, venue)
    ('14:00', 1, 11, GROUP_14, VENUE_STADIUM),    # الاهلي × هليوبوليس
    ('16:00', 6, 17, GROUP_14, VENUE_STADIUM),    # الجزيرة × مصر للبترول
    ('13:00', 16, 5, GROUP_58, VENUE_AINSHAMS),   # الشمس × مصر للتامين
    ('15:00', 26, 3, GROUP_58, VENUE_AINSHAMS),   # الزهور × مدينة نصر
]

APPLY = '--apply' in sys.argv
c = sqlite3.connect(DB)
q = c.execute

added = 0
for tm, a, b, grp, ven in FIXTURES:
    nm = {i: n for i, n in q("select id,name_ar from teams where id in (?,?)", (a, b))}
    have = q("""select id from matches where match_date=? and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))""",
             (DATE, a, b, b, a)).fetchall()
    if have:
        print('  exists  %s  %s × %s  (match %s)' % (tm, nm[a], nm[b], ','.join(str(h[0]) for h in have)))
        continue
    print('  add     %s  %s × %s  -> group %d, venue %d' % (tm, nm[a], nm[b], grp, ven))
    if APPLY:
        q("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                team_a_id,team_b_id,status,is_walkover,result_missing,version,notes)
             values(?,?,?,?,?,?,?,?,'scheduled',0,0,1,?)""",
          (TOUR, STAGE, grp, DATE, tm, ven, a, b, NOTE))
    added += 1

if APPLY:
    c.commit()
    print('inserted: %d' % added)
    for r in q("""select m.id,m.match_time,m.group_id,ta.name_ar,tb.name_ar,m.venue_id
                  from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                  where m.stage_id=? and m.match_date=? order by m.match_time""", (STAGE, DATE)):
        print('   now:', r)
else:
    print('dry run: %d would be inserted (run with --apply)' % added)
