# -*- coding: utf-8 -*-
"""Three official posters, 28 Dec 2026 (evening): U16 boys placement 5–8 and U16 girls elite round.

1) نهائيات القاهرة تحت ١٦ أولاد — تحديد المراكز ٥–٨: هليوبوليس ٧٢–٦٦ طلائع الجيش  → m-5897
2) نهائيات القاهرة تحت ١٦ ناشئات — دوري النخبة (تحديد البطل)، اليوم الأول:
   هليوبوليس ٢٩–٤٨ وادي دجلة  → m-5892 (البيت وادي دجلة النخيل)
   جرين هيلز ٢٨–٣٨ مدينة نصر  → m-5889 (البيت مدينة نصر ب)

Reading rule: a poster's printed orientation decides the score side — the team on the right of the
poster takes the score on the right. The DB's home/away order is the sheet's, so each score is mapped
to the team it belongs to, not to the column position.

Idempotent: keyed by (match id, date, the two teams, the score).

Usage: cairo_posters_2026_12_28_pm.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
NOTE = 'من بوستر لجنة مسابقات منطقة القاهرة الرسمي — أرسله المالك ٢٨ ديسمبر ٢٠٢٦.'

# (match id, date, score by team name as printed on the poster)
GAMES = [
    (5897, '2026-12-28', {'هليوبوليس (أ)': 72, 'طلائع الجيش (أ)': 66}),
    (5892, '2026-12-28', {'وادي دجلة النخيل': 48, 'هليوبوليس الشروق': 29}),
    (5889, '2026-12-28', {'مدينة نصر (ب)': 38, 'جرين هيلز (أ)': 28}),
]

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
for mid, date, scores in GAMES:
    m = db.execute('select id,match_date,team_a_id,team_b_id,score_a,score_b,status from matches where id=?',
                   (mid,)).fetchone()
    if not m:
        print('m-%d missing' % mid)
        continue
    if m['match_date'] != date:
        print('m-%d is on %s — skipped' % (mid, m['match_date']))
        continue
    a = db.execute('select name_ar from teams where id=?', (m['team_a_id'],)).fetchone()[0]
    b = db.execute('select name_ar from teams where id=?', (m['team_b_id'],)).fetchone()[0]
    if a not in scores or b not in scores:
        print('m-%d teams %s × %s do not match the poster — skipped' % (mid, a, b))
        continue
    sa, sb = scores[a], scores[b]
    print('m-%d %s %d-%d (%s × %s) was %s-%s %s' % (mid, date, sa, sb, a, b, m['score_a'], m['score_b'], m['status']))
    if APPLY:
        db.execute("update matches set score_a=?, score_b=?, status='finished', notes=? where id=?",
                   (sa, sb, NOTE, mid))
if APPLY:
    db.commit()
    print('applied')
else:
    print('dry-run (pass --apply to write)')
