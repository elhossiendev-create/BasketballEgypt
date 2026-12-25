#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جدول ترتيب مرحلة: بيتحسب من نتايج المرحلة نفسها في القاعدة، بيتخزن في `standings`،
وبيتحط في صفحة المرحلة.

Owner via Main, 25 Dec 2026: «أعد حساب جدول st-316» بعد تصحيح نتيجتين (سموحة ٨٦–٣٣ الجيش،
سبورتنج ٨٤–٦٥ الاتحاد) — الترتيب بقى: سموحة +٥٣، سبورتنج +١٩، الاتحاد −١٩، الجيش −٥٣.

Rules honoured:
  * only finished matches of that stage count; nothing is invented;
  * the table is stored in `standings` (a group is created for the stage when it has none), so every
    page that reads standings sees the same numbers;
  * points: 2 for a win, 1 for a loss (the zone's own system, as on the final-round poster);
  * order: points, then difference, then points scored; a tie on top is never resolved here.

Usage: stage_table.py STAGE_ID [ROOT] [--apply]
"""
import html
import os
import re
import sqlite3
import sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
STAGE = int(args[0])
ROOT = next((a for a in args[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
E = html.escape
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
ar = lambda v: str(v).translate(AR)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

st = c.execute('SELECT s.*, t.name_ar tn FROM stages s JOIN tournaments t ON t.id=s.tournament_id WHERE s.id=?',
               (STAGE,)).fetchone()
if not st:
    raise SystemExit('stage %s not found' % STAGE)

teams, played = {}, []
for m in c.execute("SELECT * FROM matches WHERE stage_id=? AND status='finished' AND is_walkover=0 "
                   "AND score_a IS NOT NULL AND score_b IS NOT NULL", (STAGE,)):
    for tid, pf, pa in ((m['team_a_id'], m['score_a'], m['score_b']), (m['team_b_id'], m['score_b'], m['score_a'])):
        t = teams.setdefault(tid, dict(played=0, wins=0, losses=0, pf=0, pa=0, pts=0))
        t['played'] += 1
        t['pf'] += pf
        t['pa'] += pa
        if pf > pa:
            t['wins'] += 1
            t['pts'] += 2
        else:
            t['losses'] += 1
            t['pts'] += 1
    played.append((m['id'], m['team_a_id'], m['score_a'], m['score_b'], m['team_b_id']))

if not teams:
    print('no finished matches in stage', STAGE)
    raise SystemExit(0)

for tid in list(teams):
    if tid not in [r[1] for r in played] and tid not in [r[4] for r in played]:
        continue
names = {r['id']: r['name_ar'] for r in c.execute('SELECT id,name_ar FROM teams')}
order = sorted(teams.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['pf'] - kv[1]['pa']), -kv[1]['pf']))
for i, (tid, t) in enumerate(order, 1):
    print('%d. %-22s P%d W%d L%d %d-%d (%+d) pts %d' % (i, names.get(tid, tid), t['played'], t['wins'],
          t['losses'], t['pf'], t['pa'], t['pf'] - t['pa'], t['pts']))
if not APPLY:
    print('dry run — pass --apply')
    raise SystemExit(0)

g = c.execute('SELECT id FROM groups WHERE stage_id=?', (STAGE,)).fetchone()
if g:
    gid = g['id']
else:
    c.execute("INSERT INTO groups(stage_id,name_ar,ordinal) VALUES(?,?,1)", (STAGE, st['name_ar']))
    gid = c.execute('SELECT id FROM groups WHERE stage_id=?', (STAGE,)).fetchone()['id']
    print('group created', gid)
c.execute('UPDATE stages SET has_standings=1 WHERE id=?', (STAGE,))
for i, (tid, t) in enumerate(order, 1):
    c.execute('INSERT OR REPLACE INTO standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,'
              'computed_at,withdrawn) VALUES(?,?,?,?,?,?,?,?,?,?,datetime("now"),0)',
              (gid, tid, t['played'], t['wins'], t['losses'], t['pf'], t['pa'], t['pf'] - t['pa'], t['pts'], i))
c.commit()

rows = ''.join('<tr><td>%s</td><td class="n"><a href="%s">%s</a></td><td>%s</td><td>%s</td><td>%s</td>'
               '<td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
               % (ar(i), 't-tm-%05d.html' % tid, E(names.get(tid, str(tid))), ar(t['played']), ar(t['wins']),
                  ar(t['losses']), ar(t['pf']), ar(t['pa']), ar('%+d' % (t['pf'] - t['pa'])), ar(t['pts']))
               for i, (tid, t) in enumerate(order, 1))
block = ('<!--STTABLE--><h2>جدول الترتيب</h2><table><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فوز</th>'
         '<th>خسارة</th><th>له</th><th>عليه</th><th>الفارق</th><th>نقاط</th></tr>' + rows +
         '</table><p class="src">الجدول محسوب من نتايج المرحلة نفسها في القاعدة (فوز بنقطتين وخسارة بنقطة).'
         '</p><!--/STTABLE-->')

page = os.path.join(ROOT, 'p', 'st-%d.html' % STAGE)
if os.path.exists(page):
    s = open(page, encoding='utf-8').read()
    if '<!--STTABLE-->' in s:
        s = re.sub(r'<!--STTABLE-->.*?<!--/STTABLE-->', lambda m: block, s, flags=re.S)
    else:
        i = s.find('<h2>المباريات</h2>')
        s = s[:i] + block + s[i:] if i > 0 else s + block
    open(page, 'w', encoding='utf-8').write(s)
    print('table written into p/st-%d.html' % STAGE)
