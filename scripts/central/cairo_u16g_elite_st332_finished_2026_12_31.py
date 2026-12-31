# -*- coding: utf-8 -*-
"""st-332 (نهائي دوري النخبة — ناشئات تحت ١٦ القاهرة): the round-robin results were stored with their
scores but the rows stayed «scheduled», so the pages kept them as upcoming matches.

Owner (31 Dec 2026, via Main): the 30 Dec result جرين هيلز (أ) ٤٥–٣٣ هليوبوليس الشروق is a played
result. This marks every match in the stage that carries both scores as finished (cancelled rows are
left alone) and leaves the numbers untouched. Idempotent.

Usage: cairo_u16g_elite_st332_finished_2026_12_31.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
STAGE = 332
c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
rows = list(c.execute("""select id, match_date, score_a, score_b, status, is_walkover
    from matches where stage_id=? and score_a is not null and score_b is not null
      and (status is null or status<>'cancelled') order by match_date, id""", (STAGE,)))
print('matches with scores:', len(rows))
n = 0
for r in rows:
    if r['status'] == 'finished':
        continue
    n += 1
    print('  finish m-%d (%s) %s-%s  [was %s]' % (r['id'], r['match_date'], r['score_a'], r['score_b'], r['status']))
    if APPLY:
        c.execute("update matches set status='finished' where id=?", (r['id'],))
if APPLY:
    c.commit()
print('updated', n, '|', 'applied' if APPLY else 'dry run')
