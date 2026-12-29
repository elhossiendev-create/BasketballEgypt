# -*- coding: utf-8 -*-
"""Results from the Qena / Luxor / Red Sea media-committee page (public posts, read 29 Dec 2026).

Each item carries what the caption says. The script checks the DB first and never overwrites a stored
score: an item already stored with the same score is left alone, one stored with a different score or a
different opponent is reported as a conflict, and an item whose tournament or stage does not exist yet is
reported as blocked instead of being forced into the wrong place.

Usage: qena_redsea_results_2026_12_29.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
SRC = ('نتيجة من بوست عام على صفحة أسامة الشيخ (اللجنة الإعلامية لاتحاد السلة فرع قنا والأقصر '
       'والبحر الأحمر)، قرأها المالك ٢٩ ديسمبر ٢٠٢٦')

# (label, date played, tournament, stage, group, team_a, team_b, score_a, score_b, venue, note, status)
# status: ready = insert; done = already stored identically; conflict / blocked = needs the owner's word
ITEMS = [
    ('28 Dec U20 boys Qena', '2026-12-28', None, None, None, 385, 394, 44, 29, None,
     'بطولة منطقة قنا ناشئين ٢٠ سنة — ملعب استاد قنا', 'blocked'),
    ('27 Dec U20 boys Qena', '2026-12-27', None, None, None, None, 394, 52, 28, None,
     'بطولة منطقة قنا ناشئين ٢٠ سنة — م ش مدينة قنا × الألومنيوم', 'blocked'),
    ('25 Dec premier men', '2026-12-25', 132, 279, None, 1, 318, 90, 67, 182,
     'الممتاز رجال — صالة الأهلي', 'conflict'),
    ('U18 girls final', '2026-12-20', None, None, None, 387, 398, 34, 33, None,
     'نهائي ناشئات ١٨ سنة (قنا/الأقصر/البحر الأحمر) — ملعب الغردقة', 'blocked'),
    ('First division women', '2026-12-19', 119, 244, 296, 396, 315, 57, 56, None,
     'الدرجة الأولى سيدات — ملعب سوهاج — انتهت بعد وقت إضافي', 'ready'),
    ('Egyptian Super Cup final', '2026-12-14', 56, 126, None, 163, 1, 100, 77, None,
     'نهائي السوبر المصري', 'done'),
    ('U16 girls final + third place', '2026-12-11', 79, None, None, None, None, 50, 53, None,
     'نهائي ناشئات ١٦ — م ش الأقصر × الرياضات البحرية (البحرية بطلة) + الألومنيوم ٤٤–٢٣ الغردقة', 'blocked'),
    ('First division men', '2026-12-10', 51, None, None, 312, 313, 72, 61, None,
     'الدرجة الأولى رجال — مجموعة الصعيد', 'conflict'),
    ('U16 girls semi-finals', '2026-12-10', 79, None, None, None, None, 36, 30, None,
     'قبل نهائي ناشئات ١٦ — الرياضات البحرية × الألومنيوم، وم ش الأقصر ٤١–١٤ الغردقة', 'blocked'),
    ('U16 girls 3 Dec', '2026-12-03', 79, 145, None, 390, 394, 46, 31, 105,
     'ناشئات ١٦', 'done'),
    ('U16 girls 2 Dec', '2026-12-02', 79, 145, None, 394, 390, 19, 16, 105,
     'ناشئات ١٦', 'conflict'),
    ('U16 girls 1 Dec', '2026-12-01', 79, 145, None, 394, 396, 42, 16, 105,
     'ناشئات ١٦', 'conflict'),
]

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
added = existing = conflicts = blocked = 0
for label, d, tid, sid, gid, a, b, sa, sb, ven, note, st in ITEMS:
    if st == 'done':
        existing += 1
        continue
    if st == 'blocked':
        blocked += 1
        print('BLOCKED  %-30s %s — %s' % (label, d, note))
        continue
    if st == 'conflict':
        conflicts += 1
        print('CONFLICT %-30s %s — %s' % (label, d, note))
        continue
    row = c.execute("""select id, score_a, score_b from matches
                       where match_date=? and team_a_id=? and team_b_id=?""", (d, a, b)).fetchone()
    if row:
        same = (row['score_a'], row['score_b']) == (sa, sb)
        existing += 1
        print('%s %-30s already stored as match %d (%s–%s)' %
              ('OK      ' if same else 'CONFLICT', label, row['id'], row['score_a'], row['score_b']))
        if not same:
            conflicts += 1
        continue
    print('ADD      %-30s %s  %d–%d' % (label, d, sa, sb))
    added += 1
    if APPLY:
        c.execute("""insert into matches(tournament_id,stage_id,group_id,match_date,venue_id,team_a_id,team_b_id,
                     score_a,score_b,status,is_walkover,result_missing,version,notes,sheet_verified)
                     values(?,?,?,?,?,?,?,?,?,'finished',0,0,1,?,1)""",
                  (tid, sid, gid, d, ven, a, b, sa, sb, note + ' — ' + SRC))
if APPLY:
    c.commit()
print('added %d | already there %d | conflicts %d | blocked %d%s' %
      (added, existing, conflicts, blocked, '' if APPLY else '  (dry run)'))
