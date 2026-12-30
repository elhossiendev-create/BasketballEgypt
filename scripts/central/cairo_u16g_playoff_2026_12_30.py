# -*- coding: utf-8 -*-
"""Owner's word via Main (30 Dec 2026): the Cairo U16 girls elite finals are a round-robin and then a
deciding match between the top two — Green Hills (أ) and Degla El-Nakheel. This publishes the final
table of the round-robin (its four teams, computed from the recorded results) and adds the deciding
match to the same stage as a card waiting for its date, time and hall.

Idempotent. Usage: cairo_u16g_playoff_2026_12_30.py [ROOT]
"""
import io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
STAGE, TOUR = 332, 140
GROUP_NAME = 'المجموعة 1'
TEAMS = [73, 14, 58, 144]        # جرين هيلز (أ) · وادي دجلة النخيل · هليوبوليس الشروق · مدينة نصر (ب)
FINAL_A, FINAL_B = 73, 14        # جرين هيلز (أ) × وادي دجلة النخيل
START, END = '<!--playoff-note-start-->', '<!--playoff-note-end-->'

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
g = c.execute('select id from groups where stage_id=?', (STAGE,)).fetchone()
if g:
    gid = g['id']
else:
    gid = c.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,1,1)", (STAGE, GROUP_NAME)).lastrowid
    for t in TEAMS:
        c.execute('insert or ignore into group_teams(group_id,team_id) values(?,?)', (gid, t))
    print('group created', gid)
c.execute("update matches set group_id=? where stage_id=? and score_a is not null and status='finished'", (gid, STAGE))
row = c.execute("select id from matches where stage_id=? and team_a_id=? and team_b_id=? and status='scheduled' and match_date is null",
                (STAGE, FINAL_A, FINAL_B)).fetchone()
if row:
    mid = row['id']
else:
    mid = c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,team_a_id,team_b_id,status)
                       values(?,?,NULL,NULL,NULL,NULL,?,?,'scheduled')""", (TOUR, STAGE, FINAL_A, FINAL_B)).lastrowid
    print('deciding match created', mid)
c.commit()
print('group', gid, '| deciding match', mid)

p = os.path.join(ROOT, 'p/st-%d.html' % STAGE)
s = io.open(p, encoding='utf8').read()
s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
NOTE = (START + '<div style="background:#F2F5FF;border:1px solid #1B2A41;border-radius:12px;padding:10px 14px;'
        'margin:10px 0;font-weight:800;color:#1B2A41">المباراة الفاصلة على اللقب: جرين هيلز (أ) × وادي دجلة النخيل'
        '<div style="font-weight:600;margin-top:4px;font-size:14px;color:#5a4632">الموعد والمكان هيتنشروا أول ما يعتمدهم الاتحاد.</div>'
        '</div>' + END)
m = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', s, re.S)
if m:
    s = s[:m.end()] + NOTE + s[m.end():]
    io.open(p, 'w', encoding='utf8').write(s)
    print('note written on st-%d' % STAGE)
