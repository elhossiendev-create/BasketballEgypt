# -*- coding: utf-8 -*-
"""Champion line on the Alexandria U20 girls page (owner via Main, 21 Dec 2026).

The competition is finished: the finals group (group 279) decides the title, and the earlier
«الدورة المجمعة الأولى» (group 199) had its own winner. The line names only what the stored
standings show, in rank order, and never declares a champion before the group is complete.

Idempotent via <!--ALX20CH--> / <!--ALX20CH2-->.

Usage: alex_u20g_champion.py [ROOT]
"""
import html
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row


def table(group_id):
    return db.execute("""select s.rank, t.name_ar, s.played, s.wins, s.losses, s.pf, s.pa, s.diff, s.pts
                         from standings s join teams t on t.id=s.team_id
                         where s.group_id=? order by s.rank""", (group_id,)).fetchall()


finals = table(279)
first = table(199)
if len(finals) < 4:
    sys.exit('finals group incomplete (%d rows) — nothing written' % len(finals))

P = ('background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
     'font-size:16px;text-align:center;margin:0 0 12px')
# The finals round stored here is the second round-robin only (3 games each). The owner says the
# season closed with a deciding game on 20 Dec that is not in the database or in the federation
# sheet, so the page states the round's order and does not crown a champion until that is confirmed.
line = ('<p style="%s">متصدر النهائيات: %s · الثاني: %s · الثالث: %s</p>'
        '<p style="font-size:13px;color:#5A6A80;margin:0 0 12px">الترتيب من مباريات النهائيات '
        'المسجلة عندنا (٣ مباريات لكل فريق).</p>'
        % (P, E(finals[0]['name_ar']), E(finals[1]['name_ar']), E(finals[2]['name_ar'])))
line2 = ('<p style="background:#FFF4E8;color:#1B2A41;border:1px solid #E8590C;border-radius:10px;'
         'padding:8px 12px;font-weight:700;font-size:14px;margin:0 0 12px">بطل الدورة المجمعة الأولى: %s</p>'
         % E(first[0]['name_ar']))

page = os.path.join(ROOT, 'p', 'c-alex-u20-girls.html')
s = io.open(page, encoding='utf8').read()
s = re.sub(r'<!--ALX20CH-->.*?<!--/ALX20CH-->', '', s, flags=re.S)
s = re.sub(r'<!--ALX20CH2-->.*?<!--/ALX20CH2-->', '', s, flags=re.S)

m2 = re.search(r'<h3[^>]*>\s*الدور النهائي\s*-\s*الدورة المجمعة الأولى', s)
if m2:
    s = s[:m2.start()] + '<!--ALX20CH2-->' + line2 + '<!--/ALX20CH2-->' + s[m2.start():]
    print('first-round winner line placed before the الدورة المجمعة heading')

m1 = re.search(r'<h3[^>]*>\s*الدور النهائي\s*—', s)
if not m1:
    m1 = re.search(r'<h3[^>]*>\s*الدور النهائي\s*-', s)
if not m1:
    sys.exit('finals heading not found')
s = s[:m1.start()] + '<!--ALX20CH-->' + line + '<!--/ALX20CH-->' + s[m1.start():]
io.open(page, 'w', encoding='utf8').write(s)
print('champion line: %s · %s · %s' % (finals[0]['name_ar'], finals[1]['name_ar'], finals[2]['name_ar']))
