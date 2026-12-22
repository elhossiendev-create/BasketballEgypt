# -*- coding: utf-8 -*-
"""نهائيات القاهرة تحت ١٨ (بنين وبنات): جدولان — «الدورة المجمعة الأولى» و«الدورة المجمعة الثانية».

Owner rule 14 Dec via Main (restated 22 Dec): when a placement phase is played over two round
robins, the page shows two tables, one under the other, each with its own title and ranked from
its own matches only. This makes that structural in the database:

  * tournament 9  (ناشئين ١٨): stage 252 -> «الدورة المجمعة الأولى», new stage «الدورة المجمعة الثانية»
    (already created by cairo_u18b_rr2_2026_12_22.py with today's four fixtures)
  * tournament 11 (ناشئات ١٨): stage 258 -> «الدورة المجمعة الأولى», new stage «الدورة المجمعة الثانية»
    and the 21 Dec matches move into it

Idempotent. Usage: u18_round_robins_split.py [--apply]
"""
import os, sqlite3, sys

DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
APPLY = '--apply' in sys.argv
FIRST, SECOND = 'الدورة المجمعة الأولى', 'الدورة المجمعة الثانية'
# (tournament, current stage id, second-round start date)
PLAN = [(9, 252, '2026-12-22'), (11, 258, '2026-12-21')]

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
log = []

for tid, sid, start in PLAN:
    st = c.execute("SELECT id,name_ar,ordinal FROM stages WHERE id=?", (sid,)).fetchone()
    if st['name_ar'] != FIRST:
        c.execute("UPDATE stages SET name_ar=? WHERE id=?", (FIRST, sid))
        log.append('t%d: stage %d renamed %r -> %r' % (tid, sid, st['name_ar'], FIRST))
    s2 = c.execute("SELECT id FROM stages WHERE tournament_id=? AND name_ar=?", (tid, SECOND)).fetchone()
    if s2:
        sid2 = s2['id']
    else:
        ordn = (c.execute("SELECT MAX(ordinal) FROM stages WHERE tournament_id=?", (tid,)).fetchone()[0] or 0) + 1
        sid2 = c.execute("INSERT INTO stages(tournament_id,name_ar,ordinal,has_standings,stage_type) VALUES(?,?,?,1,'league')",
                         (tid, SECOND, ordn)).lastrowid
        log.append('t%d: stage %d created (%s, ordinal %d)' % (tid, sid2, SECOND, ordn))
    # move the second round's matches (they still sit in the first stage) and mirror the groups
    gmap = {}
    for g in c.execute("SELECT * FROM groups WHERE stage_id=?", (sid,)):
        g2 = c.execute("SELECT id FROM groups WHERE stage_id=? AND name_ar=?", (sid2, g['name_ar'])).fetchone()
        if g2:
            gid2 = g2['id']
        else:
            gid2 = c.execute("INSERT INTO groups(stage_id,name_ar,ordinal,is_official) VALUES(?,?,?,?)",
                             (sid2, g['name_ar'], g['ordinal'], g['is_official'])).lastrowid
            for t in c.execute("SELECT team_id FROM group_teams WHERE group_id=?", (g['id'],)):
                c.execute("INSERT OR IGNORE INTO group_teams(group_id,team_id) VALUES(?,?)", (gid2, t['team_id']))
        gmap[g['id']] = gid2
    moved = c.execute("SELECT id,group_id,match_date FROM matches WHERE stage_id=? AND match_date>=?", (sid, start)).fetchall()
    for m in moved:
        c.execute("UPDATE matches SET stage_id=?, group_id=? WHERE id=?",
                  (sid2, gmap.get(m['group_id'], m['group_id']), m['id']))
    log.append('t%d: %d matches moved to stage %d (%s)' % (tid, len(moved), sid2,
               ', '.join(str(m['id']) for m in moved) or '-'))

if APPLY:
    c.commit(); print('\n'.join(log)); print('committed')
else:
    print('\n'.join(log)); print('dry run')
