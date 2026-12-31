# -*- coding: utf-8 -*-
"""نتيجتا نهائي ٣١ ديسمبر ٢٠٢٦: الإسكندرية شباب ٢٠ (فاصلة اللقب) + قنا والأقصر والبحر الأحمر ناشئين ١٨.

المصدر: المالك عن طريق Main، ٣١ ديسمبر ٢٠٢٦ (نص البوستر):
  • الإتحاد السكندري ٩٠ – ٨٠ أصحاب الجياد — المباراة الفاصلة على لقب دوري منطقة الإسكندرية تحت ٢٠.
  • نادي الغردقة الرياضي ٣٤ – ٣٣ نادي الرياضات البحرية — نهائي منطقة قنا والأقصر والبحر الأحمر تحت ١٨،
    والغردقة بطل المركز الأول ومتأهل لبطولة الجمهورية.

التاريخ مش في المصدر، فالماتش بيتسجل من غير تاريخ لحد ما المالك يقول التاريخ (مفيش تخمين).
Idempotent: بيدوّر على الماتش بنفس المرحلة والفريقين قبل ما يضيف.
Usage: alex_u20_qena_u18_finals_2026_12_31.py [--apply]
"""
import sqlite3, sys

APPLY = '--apply' in sys.argv
c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row

def find(stage, a, b):
    return c.execute('select id from matches where stage_id=? and team_a_id=? and team_b_id=?', (stage, a, b)).fetchone()

# ١) الإسكندرية تحت ٢٠ — فاصلة اللقب (المرحلة ٢٩٣ موجودة والماتش متسجل من غير تاريخ)
r = find(293, 161, 163) or find(293, 332, 480) or find(293, 666, 318)
if r is None:
    r = c.execute("select id from matches where stage_id=293").fetchone()
print('alex playoff match:', r['id'] if r else None)
if r and APPLY:
    c.execute("update matches set score_a=90, score_b=80, status='finished', notes=coalesce(notes,'فاصلة على اللقب') where id=?", (r['id'],))
if APPLY:
    c.execute("insert into tournament_champion(tournament_id,champion) values(14,'الاتحاد السكندري') "
              "on conflict(tournament_id) do update set champion=excluded.champion")

# ٢) قنا والأقصر والبحر الأحمر تحت ١٨ — النهائي (بطولة ٨٠، مرحلة ١٤٦)
GH, SEA = 401, 398
r2 = find(146, GH, SEA)
if r2 is None and APPLY:
    cur = c.execute("""insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,
                       score_a,score_b,status,notes) values(80,146,null,null,null,?,?,34,33,'finished',?)""",
                    (GH, SEA, 'النهائي — بطل المنطقة ومتأهل لبطولة الجمهورية (المالك ٣١ ديسمبر ٢٠٢٦)'))
    print('qena final created: m-%d' % cur.lastrowid)
elif r2:
    print('qena final exists: m-%d' % r2['id'])
    if APPLY:
        c.execute("update matches set score_a=34, score_b=33, status='finished' where id=?", (r2['id'],))
if APPLY:
    c.execute("insert into tournament_champion(tournament_id,champion) values(80,'نادي الغردقة الرياضي') "
              "on conflict(tournament_id) do update set champion=excluded.champion")
    c.commit()
print('applied' if APPLY else 'dry run')
