# -*- coding: utf-8 -*-
"""الجيزة ناشئين تحت ١٦ — الدور النهائي ١ يناير ٢٠٢٧ من البوستر الرسمي (المالك عبر Main، ٢ يناير).

صالة جامعة مصر، الجمعة ١ يناير ٢٠٢٧:
  الزمالك (أ) ٨٢ – ٥٣ حدائق الأهرام
  صيد الدقي (أ) ٦٢ – ٦١ ٦ أكتوبر (أ)
idempotent: مرحلة «الدور النهائي» بتتعمل مرة، والماتش بيتضاف مرة وبيتصحح لو النتيجة مختلفة.
Usage: giza_u16_finals_2027_01_01.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
TID, VENUE, DATE = 30, 176, '2027-01-01'
ZAMALEK_A, AHRAM, SAID_A, OCT_A = 257, 217, 208, 261
GAMES = [(ZAMALEK_A, AHRAM, 82, 53), (SAID_A, OCT_A, 62, 61)]
NOTE = 'بوستر منطقة الجيزة الرسمي — الدور النهائي، صالة جامعة مصر'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
row = c.execute("select id from stages where tournament_id=? and name_ar='الدور النهائي'", (TID,)).fetchone()
if row:
    sid = row['id']
else:
    if APPLY:
        sid = c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,?)",
                        (TID, 'الدور النهائي', 90, 0, 'knockout')).lastrowid
        print('stage created', sid)
    else:
        sid = None

added = updated = 0
for a, b, sa, sb in GAMES:
    ex = c.execute('select id,score_a,score_b from matches where tournament_id=? and match_date=? and team_a_id=? and team_b_id=?',
                   (TID, DATE, a, b)).fetchone()
    if ex:
        if (ex['score_a'], ex['score_b']) != (sa, sb):
            if APPLY:
                c.execute('update matches set score_a=?,score_b=?,status=? where id=?', (sa, sb, 'finished', ex['id']))
            updated += 1
            print('updated', ex['id'], sa, sb)
        continue
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,match_date,venue_id,team_a_id,team_b_id,score_a,score_b,
                     status,is_walkover,result_missing,notes) values(?,?,?,?,?,?,?,?,?,0,0,?)''',
                  (TID, sid, DATE, VENUE, a, b, sa, sb, 'finished', NOTE))
    added += 1
    print('added %s %s-%s %s' % (a, sa, sb, b))
if APPLY:
    c.commit()
print('giza u16 finals: added %d, updated %d, stage %s' % (added, updated, sid))

# --- لينك المرحلة على صفحة البطولة (الصفحة مولّدة ومحمية من الكتابة التلقائية، فالتعديل هنا idempotent)
import io, os
ROOT = '/tmp/gm'
PAGE = os.path.join(ROOT, 'p/c-giza-u16-boys.html')
if APPLY and os.path.exists(PAGE):
    s = io.open(PAGE, encoding='utf8').read()
    if 'st-%d.html' % sid not in s:
        anchor = '<li><a class="tl" href="st-231.html">الدور قبل النهائي</a> — 9 مباريات</li>'
        if anchor in s:
            s = s.replace(anchor, anchor + '<li><a class="tl" href="st-%d.html">الدور النهائي</a> — 2 مباراة</li>' % sid, 1)
            io.open(PAGE, 'w', encoding='utf8').write(s)
            print('linked st-%d on c-giza-u16-boys.html' % sid)
