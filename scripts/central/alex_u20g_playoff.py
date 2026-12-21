# -*- coding: utf-8 -*-
"""Alexandria U20 girls — the deciding play-off (owner via Main, 21 Dec 2026).

«سموحة ٨١ – ٦٥ سبورتنج، يوم ٢٠ ديسمبر ٢٠٢٦». The match is not in the federation sheet on the
Drive (that sheet stops at 11 Dec), so it is stored with the owner as its source, on its own
stage «مباراة فاصلة (النهائي)» and with no group: the preliminary and the two round-robin tables
stay exactly as they are, because a match without a group never enters a group table.

No time and no hall are stored: neither was confirmed.

Usage: alex_u20g_playoff.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
TID = 16
APPLY = '--apply' in sys.argv
STAGE_NAME = 'مباراة فاصلة (النهائي)'
NOTE = ('مباراة فاصلة (النهائي): سموحة 81 – 65 سبورتنج، 20 ديسمبر 2026. '
        'المصدر: المستخدم (عبر Main، 21 ديسمبر 2026) — مش موجودة في شيت الدرايف الرسمي اللي بينتهي 11 ديسمبر.')

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
names = {r['name_ar']: r['id'] for r in db.execute("select id,name_ar from teams")}
if 'سموحة' not in names or 'سبورتنج' not in names:
    sys.exit('teams not found')
a, b = names['سموحة'], names['سبورتنج']

st = db.execute("select id from stages where tournament_id=? and name_ar=?", (TID, STAGE_NAME)).fetchone()
if st:
    sid = st['id']
    print('stage exists:', sid)
elif APPLY:
    nxt = (db.execute("select max(ordinal) from stages where tournament_id=?", (TID,)).fetchone()[0] or 0) + 1
    cur = db.execute("""insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type)
                        values(?,?,?,0,'knockout')""", (TID, STAGE_NAME, nxt))
    sid = cur.lastrowid
    print('stage created:', sid, STAGE_NAME)
else:
    sid = None
    print('dry run: would create stage', STAGE_NAME)

dup = db.execute("select id from matches where tournament_id=? and match_date='2026-12-20' "
                 "and team_a_id=? and team_b_id=?", (TID, a, b)).fetchone()
if dup:
    print('match already stored:', dup['id'])
elif APPLY:
    cur = db.execute("""insert into matches(tournament_id,stage_id,match_date,team_a_id,team_b_id,
                        score_a,score_b,status,notes,version) values(?,?,?,?,?,?,?,'finished',?,1)""",
                     (TID, sid, '2026-12-20', a, b, 81, 65, NOTE))
    print('match inserted:', cur.lastrowid, 'سموحة 81 – 65 سبورتنج')
else:
    print('dry run: would insert سموحة 81 – 65 سبورتنج on 2026-12-20')
if APPLY:
    db.commit()
