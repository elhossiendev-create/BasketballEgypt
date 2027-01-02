# -*- coding: utf-8 -*-
"""مرحلة «الدور النهائي» في بطولات منطقة البحيرة ٢٠٢٦/٢٠٢٧ من بوسترات المنطقة الرسمية.

المالك عبر Main (٢ يناير ٢٠٢٧): «الدور النهائي» في بوسترات البحيرة دورة مجمعة نهائية — كل ماتشاتها
باسم «الدور النهائي» والبطل من جدولها، مش ماتش نهائي واحد. الماتشات دي اتقرأت من البوسترات
(١ و٣ و٨ و١٥ و١٦ و١٩ و٢١ و٢٢ و٢٣ و٢٦ ديسمبر) والفريق الشمال هو صاحب الملعب.

idempotent: بيدوّر على الماتش بنفس (البطولة + المرحلة + التاريخ + الفريقين) وبيحدّث النتيجة لو مختلفة،
وإلا بيضيفه. المرحلة بتتعمل مرة واحدة لكل بطولة.

Usage: beheira_finals_2027_01_02.py [--apply]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
STAGE_NAME = 'الدور النهائي'

# team ids
RAYA, DAM, HOR, ABU, NAS = 324, 237, 235, 236, 274

# (tournament_id, date, time, home, away, score_home, score_away)
MATCHES = [
    # تحت ١٤ ناشئين
    (25, '2026-12-01', '18:00', RAYA, DAM, 42, 24),
    (25, '2026-12-01', '19:00', HOR, ABU, 57, 33),   # تحديد مراكز
    (25, '2026-12-15', '18:00', ABU, DAM, 34, 31),
    (25, '2026-12-21', '19:30', HOR, RAYA, 37, 26),
    # تحت ١٤ ناشئات
    (29, '2026-12-21', '17:00', DAM, RAYA, 17, 42),
    # تحت ١٦ ناشئين
    (33, '2026-12-16', '18:00', ABU, RAYA, 38, 41),
    (33, '2026-12-16', '18:00', HOR, DAM, 24, 100),
    (33, '2026-12-19', '18:00', HOR, ABU, 50, 35),
    (33, '2026-12-19', '18:00', RAYA, DAM, 31, 72),
    (33, '2026-12-23', '18:00', DAM, ABU, 75, 36),
    (33, '2026-12-23', '18:00', RAYA, HOR, 50, 57),
    (33, '2026-12-26', '17:00', DAM, HOR, None, None),   # ميعاد بانتظار النتيجة
    # تحت ١٨ ناشئين
    (41, '2026-12-08', '19:30', HOR, ABU, 59, 25),
    (41, '2026-12-15', '19:30', ABU, DAM, 28, 60),
    (41, '2026-12-22', '19:30', DAM, HOR, 58, 38),
    # شباب تحت ٢٠
    (49, '2026-12-19', '18:00', NAS, RAYA, 66, 65),
    (49, '2026-12-21', '21:00', DAM, NAS, 52, 41),
    (49, '2026-12-26', '19:30', HOR, DAM, None, None),   # ميعاد بانتظار النتيجة
]

NOTE = 'بوستر منطقة البحيرة الرسمي — الدور النهائي (دورة مجمعة)'

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
stage_of = {}
for tid in sorted({m[0] for m in MATCHES}):
    row = c.execute('select id from stages where tournament_id=? and name_ar=?', (tid, STAGE_NAME)).fetchone()
    if row:
        stage_of[tid] = row['id']
    elif APPLY:
        cur = c.execute('insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,?,?)',
                        (tid, STAGE_NAME, 90, 1, 'league'))
        stage_of[tid] = cur.lastrowid
        print('stage created t%s -> %s' % (tid, cur.lastrowid))
    else:
        stage_of[tid] = None

added = updated = skipped = 0
for tid, d, t, a, b, sa, sb in MATCHES:
    sid = stage_of[tid]
    row = c.execute('select id,score_a,score_b,status from matches where tournament_id=? and match_date=? and team_a_id=? and team_b_id=?',
                    (tid, d, a, b)).fetchone()
    status = 'finished' if sa is not None else 'scheduled'
    if row:
        if (row['score_a'], row['score_b']) != (sa, sb) and APPLY:
            c.execute('update matches set score_a=?,score_b=?,status=?,match_time=coalesce(match_time,?) where id=?',
                      (sa, sb, status, t, row['id']))
            updated += 1
        else:
            skipped += 1
        continue
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,match_date,match_time,team_a_id,team_b_id,
                     score_a,score_b,status,is_walkover,result_missing,notes)
                     values(?,?,?,?,?,?,?,?,?,0,0,?)''',
                  (tid, sid, d, t, a, b, sa, sb, status, NOTE))
        added += 1
    else:
        print('would add t%s %s %s %s-%s' % (tid, d, t, sa, sb))

if APPLY:
    c.commit()
print('beheira finals: added %d, updated %d, already there %d, stages %s' % (added, updated, skipped, stage_of))
