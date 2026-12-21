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

# The title was settled by the play-off the owner confirmed for 20 Dec (سموحة 81 – 65 سبورتنج).
# It sits on its own stage with no group, so the round-robin tables are untouched.
po = db.execute("""select m.id, ta.name_ar a, m.score_a sa, tb.name_ar b, m.score_b sb
                   from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                   join stages s on s.id=m.stage_id
                   where s.tournament_id=16 and s.name_ar like 'مباراة فاصلة%'
                     and m.status='finished' and m.score_a is not null
                   order by m.match_date desc limit 1""").fetchone()

P = ('background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;font-weight:800;'
     'font-size:16px;text-align:center;margin:0 0 12px')
if po:
    champ, runner = (po['a'], po['b']) if po['sa'] > po['sb'] else (po['b'], po['a'])
    third = [r['name_ar'] for r in finals if r['name_ar'] not in (champ, runner)]
    third = third[0] if third else finals[2]['name_ar']
    line = ('<p style="%s">🏆 البطل: %s · الوصيف: %s · الثالث: %s</p>'
            % (P, E(champ), E(runner), E(third)))
    note = ('<p style="font-size:13px;color:#5A6A80;margin:0 0 12px">الترتيب النهائي محسوم بمباراة فاصلة '
            'يوم ٢٠ ديسمبر ٢٠٢٦ (%s %s – %s %s). نتيجة الفاصلة مصدرها المستخدم، ومش موجودة في شيت الاتحاد.</p>'
            % (E(champ), po['sa'] if po['sa'] > po['sb'] else po['sb'],
               po['sb'] if po['sa'] > po['sb'] else po['sa'], E(runner)))
else:
    line = ('<p style="%s">متصدر النهائيات: %s · الثاني: %s · الثالث: %s</p>'
            '<p style="font-size:13px;color:#5A6A80;margin:0 0 12px">الترتيب من مباريات النهائيات '
            'المسجلة عندنا (٣ مباريات لكل فريق).</p>'
            % (P, E(finals[0]['name_ar']), E(finals[1]['name_ar']), E(finals[2]['name_ar'])))
    note = ''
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
s = s[:m1.start()] + '<!--ALX20CH-->' + line + note + '<!--/ALX20CH-->' + s[m1.start():]
io.open(page, 'w', encoding='utf8').write(s)
print('champion line written')
