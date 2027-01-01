# -*- coding: utf-8 -*-
"""جيزة — سجلات ماتشات الدورات المجمعة الناقصة (قرار المالك عبر Main، ١ يناير ٢٠٢٧).

٦ ماتشات مش موجودة خالص، بتتسجل كسجلات نتايج بس (مفيش صفحات ماتشات — التوليد مقفول):
شابات ٢٠: ٢٦ ديسمبر صيد الدقي ٥٩–٧٦ نيو جيزة · ٣٠ ديسمبر صيد الدقي ٧٠–٢٧ الزمالك · ١ يناير صيد الدقي ٦٨–٧٣ نيو جيزة
ناشئين ١٨: ١٥ ديسمبر الزمالك ٦٩–٥٠ صيد الدقي · ٢٢ ديسمبر صيد الدقي ٤٨–٦٨ الزمالك
ناشئات ١٤: ١٦ ديسمبر الزمالك ٦٥–٥١ وادي دجلة ٢
قرارات مصاحبة: m-5714 نتيجتها تفضل ٥٨–٧٥ (البث بيقول ٥٨–٨٣) — ملاحظة بس، مفيش تغيير.
وتواريخ m-5443 / m-5673 / m-5672 تفضل زي ما هي.
idempotent: بيدور على (بطولة + تاريخ + نفس الفريقين) قبل ما يضيف.
Usage: giza_combined_missing_matches_2027_01_01.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess, os

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'

# (tournament, stage, date, time, team_a, team_b, score_a, score_b)
ROWS = [
    (50, 326, '2026-12-26', None, 289, 210, 59, 76),   # صيد الدقي × نيو جيزة
    (50, 326, '2026-12-30', None, 289, 209, 70, 27),   # صيد الدقي × الزمالك
    (50, 326, '2027-01-01', None, 289, 210, 68, 73),   # صيد الدقي × نيو جيزة
    (38, 313, '2026-12-15', None, 209, 289, 69, 50),   # الزمالك × صيد الدقي
    (38, 313, '2026-12-22', None, 289, 209, 48, 68),   # صيد الدقي × الزمالك
    (26, 271, '2026-12-16', None, 209, 219, 65, 51),   # الزمالك × وادي دجلة (الجيزة) 2
]
NOTE_5714 = 'البث (قناة جيزة باسكت زون) بيقول ٥٨–٨٣ لصالح ٦ أكتوبر؛ الداتابيز ٥٨–٧٥ — القرار (Main، ١ يناير): النتيجة تفضل زي ما هي لحد تأكيد المالك.'

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
added = 0
for t, st, d, tm, a, b, sa, sb in ROWS:
    ex = c.execute('''select id from matches where tournament_id=? and match_date=? and
                      ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))''',
                   (t, d, a, b, b, a)).fetchone()
    if ex:
        print('exists m-%d %s' % (ex['id'], d)); continue
    print('add t%d %s %d %d–%d %d' % (t, d, a, sa, sb, b))
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,score_a,score_b,status)
                     values(?,?,?,?,?,?,?,?, 'finished')''', (t, st, d, tm, a, b, sa, sb))
        added += 1
if APPLY:
    r = c.execute('select id,notes from matches where id=5714').fetchone()
    if r and NOTE_5714 not in (r['notes'] or ''):
        c.execute('update matches set notes=? where id=5714', ((r['notes'] + ' | ' if r['notes'] else '') + NOTE_5714,))
        print('note added to m-5714')
    c.commit()
    print('added', added)
    for st in (326, 313, 271):
        subprocess.run([sys.executable, '/tmp/central/stage_hub.py', ROOT, str(st)])
    for d in sorted({r[2] for r in ROWS}):
        subprocess.run([sys.executable, '/tmp/central/mk_day_page.py', ROOT, d])
c.close()
