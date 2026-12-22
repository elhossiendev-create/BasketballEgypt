# -*- coding: utf-8 -*-
"""نهائيات منطقة القاهرة — ناشئين تحت ١٨ سنة: الدورة المجمعة الثانية (٢٢ ديسمبر ٢٠٢٦).

Owner 22 Dec 2026: the two official «مباريات اليوم» posters are the SECOND round robin of the
Cairo U18 boys finals — two groups (الترتيب من الأول إلى الرابع / من الخامس إلى الثامن), and the
first round robin's table stays where it is above them.

Creates (idempotent):
  * stage «الدورة المجمعة الثانية» in tournament 9, with the same two groups as stage 252
  * the four fixtures of the poster: date, time, hall, and the group each belongs to

Usage: cairo_u18b_rr2_2026_12_22.py [--apply]
"""
import os, sqlite3, sys

DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
APPLY = '--apply' in sys.argv
TID, PREV_STAGE = 9, 252
DATE = '2026-12-22'
STAGE = 'الدورة المجمعة الثانية'
GROUPS = [('الترتيب من الأول إلى الرابع', 1), ('الترتيب من الخامس إلى الثامن', 2)]
HALL_CAIRO, HALL_AIN = 162, 175          # صالة 4 باستاد القاهرة الدولي / صالة جامعة عين شمس
# (team_a, team_b, time, venue, group ordinal) — exactly the poster order, right-hand team = team_b
FIXTURES = [(1, 26, '14:00', HALL_CAIRO, 1),    # الأهلي × الزهور
            (6, 22, '16:00', HALL_CAIRO, 1),    # الجزيرة × المصرية للاتصالات
            (16, 5, '13:00', HALL_AIN, 2),      # الشمس × مصر للتامين
            (25, 21, '15:00', HALL_AIN, 2)]     # بتروجيت × وادي دجلة المعادي
NOTE = ('المصدر: بوسترا اتحاد السلة الرسميان لمباريات اليوم — نهائيات منطقة القاهرة لكرة السلة، '
        'ناشئين تحت ١٨ سنة، موسم ٢٠٢٦/٢٠٢٧، الدورة المجمعة الثانية (٢٢ ديسمبر ٢٠٢٦) — '
        'الترتيب من الأول إلى الرابع: استاد القاهرة صالة ٤ | من الخامس إلى الثامن: جامعة عين شمس. '
        'المواعيد والصالات مطابقة للبوستر.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
out = []

st = c.execute("SELECT id FROM stages WHERE tournament_id=? AND name_ar=?", (TID, STAGE)).fetchone()
if st:
    sid = st['id']; out.append('stage exists %d' % sid)
else:
    ordn = (c.execute("SELECT MAX(ordinal) FROM stages WHERE tournament_id=?", (TID,)).fetchone()[0] or 0) + 1
    sid = c.execute("INSERT INTO stages(tournament_id,name_ar,ordinal,has_standings,stage_type) VALUES(?,?,?,1,'league')",
                    (TID, STAGE, ordn)).lastrowid
    out.append('stage created %d (ordinal %d)' % (sid, ordn))

gids = {}
prev = {r['ordinal']: r['id'] for r in c.execute("SELECT id,ordinal FROM groups WHERE stage_id=?", (PREV_STAGE,))}
for name, ordn in GROUPS:
    g = c.execute("SELECT id FROM groups WHERE stage_id=? AND name_ar=?", (sid, name)).fetchone()
    if g:
        gid = g['id']
    else:
        gid = c.execute("INSERT INTO groups(stage_id,name_ar,ordinal,is_official) VALUES(?,?,?,1)", (sid, name, ordn)).lastrowid
        for t in c.execute("SELECT team_id FROM group_teams WHERE group_id=?", (prev.get(ordn),)):
            c.execute("INSERT OR IGNORE INTO group_teams(group_id,team_id) VALUES(?,?)", (gid, t['team_id']))
        out.append('group %s -> %d' % (name, gid))
    gids[ordn] = gid

for a, b, tm, ven, go in FIXTURES:
    hit = c.execute("""SELECT id FROM matches WHERE match_date=? AND team_a_id=? AND team_b_id=?""",
                    (DATE, a, b)).fetchone()
    if hit:
        out.append('fixture exists %d (%s × %s)' % (hit['id'], a, b)); continue
    mid = c.execute("""INSERT INTO matches(tournament_id,stage_id,group_id,match_date,match_time,court,venue_id,
        team_a_id,team_b_id,status,round_no,notes) VALUES(?,?,?,?,?,NULL,?,?,?, 'scheduled',1,?)""",
        (TID, sid, gids[go], DATE, tm, ven, a, b, NOTE)).lastrowid
    out.append('match %d: %s × %s %s venue %d group %d' % (mid, a, b, tm, ven, gids[go]))

if APPLY:
    c.commit(); print('\n'.join(out)); print('committed')
else:
    print('\n'.join(out)); print('dry run (nothing written)')
