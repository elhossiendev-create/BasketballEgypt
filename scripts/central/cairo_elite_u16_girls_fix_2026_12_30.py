# -*- coding: utf-8 -*-
"""Owner's correction (30 Dec 2026, via Main): Green Hills and Wadi Degla El Nakheel are the GIRLS
U16 elite group, so the two results that sat in «بطولة النخبة — ناشئين تحت ١٦» (stage 341) are the
results of the girls' round-robin fixtures that were already in the DB.

- 29 Dec: Green Hills 43-42 Wadi Degla El Nakheel -> goes on match 5893 (دجلة النخيل × جرين هيلز)
- 29 Dec: Madinat Nasr B 36-48 Heliopolis        -> goes on match 5890 (هليوبوليس الشروق × مدينة نصر ب)
The two rows that carried them (5934, 5936) are retired as cancelled duplicates in the girls' stage
(never deleted), and the now-empty boys stage 341 / tournament 143 is removed.

Usage: cairo_elite_u16_girls_fix_2026_12_30.py [--apply]
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
GIRLS_T, GIRLS_S = 140, 332
SCORES = {5893: (42, 43), 5890: (48, 36)}     # score of team_a, score of team_b
RETIRE = (5934, 5936)
NOTE = ('اتسجلت هنا بالغلط كأولاد في بطولة النخبة؛ المالك (عبر Main، ٣٠ ديسمبر) أكد إن جرين هيلز '
        'ووادي دجلة النخيل مجموعة ناشئات تحت ١٦. النتيجة محفوظة على الماتش الأصلي في مرحلة نهائي '
        'دوري النخبة ناشئات، والصف ده متلغي كمكرر.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

for mid, (sa, sb) in SCORES.items():
    r = c.execute('select id,score_a,score_b,status from matches where id=?', (mid,)).fetchone()
    print('match %d %s-%s -> %s-%s' % (mid, r['score_a'], r['score_b'], sa, sb))
    if APPLY:
        c.execute("update matches set score_a=?,score_b=?,status='finished' where id=?", (sa, sb, mid))

for mid in RETIRE:
    r = c.execute('select id,tournament_id,stage_id,status,notes from matches where id=?', (mid,)).fetchone()
    if not r:
        print('missing', mid)
        continue
    if r['stage_id'] == GIRLS_S and r['status'] == 'cancelled':
        print('already retired', mid)
        continue
    print('RETIRE %d from t%s/s%s -> t%d/s%d cancelled' % (mid, r['tournament_id'], r['stage_id'], GIRLS_T, GIRLS_S))
    if APPLY:
        c.execute("""update matches set tournament_id=?,stage_id=?,group_id=NULL,status='cancelled',
                     notes=coalesce(notes,'')||' | '||? where id=?""", (GIRLS_T, GIRLS_S, NOTE, mid))

if APPLY:
    c.commit()

for sid in (341,):
    n = c.execute("select count(*) from matches where stage_id=? and status!='cancelled'", (sid,)).fetchone()[0]
    print('stage %d active matches %d' % (sid, n))
    if APPLY and n == 0:
        c.execute('delete from stages where id=?', (sid,))
        print('stage %d deleted' % sid)

for tid in (143,):
    n = c.execute('select count(*) from stages where tournament_id=?', (tid,)).fetchone()[0]
    print('tournament %d stages left %d' % (tid, n))
    if APPLY and n == 0:
        c.execute('delete from tournaments where id=?', (tid,))
        print('tournament %d deleted' % tid)

if APPLY:
    c.commit()
    print('done')
