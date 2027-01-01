# -*- coding: utf-8 -*-
"""القاهرة ناشئات تحت ١٦ — نتيجة مرحلة تحديد المراكز ٥–٨: هليوبوليس (أ) ٩٠ – ٦٩ مصر للبترول.

المصدر: بوستر لجنة مسابقات منطقة القاهرة (نهائيات الموسم ٢٠٢٦/٢٠٢٧) — وصله المالك عبر Main
٢ يناير ٢٠٢٧. البوستر: يمين = هليوبوليس ٩٠، شمال = مصر للبترول ٦٩ (اليمين بياخد نتيجة اليمين).

الماتش m-5859 في المرحلة 328 «تحديد المراكز من الخامس إلى الثامن» (t7)، صالة مصر للبترول (16)،
تاريخ ١ يناير ٢٠٢٧ ٦:٠٠ م. idempotent — لو النتيجة مسجلة بنفس الأرقام مبيعملش حاجة، ولو مسجلة
بأرقام تانية بيوقف ويبلّغ (مفيش تعديل من الدماغ).

Usage: cairo_u16g_5to8_result_2027_01_02.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
ST, MID = 328, 5859
A, B, SA, SB = 103, 17, 90, 69
NOTE = 'بوستر لجنة مسابقات منطقة القاهرة — نهائيات ٢٠٢٦/٢٠٢٧ (وصله المالك عبر Main ٢ يناير ٢٠٢٧)'

c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
r = c.execute('select * from matches where id=?', (MID,)).fetchone()
if not r:
    sys.exit('m-%d مش موجود في الداتابيز' % MID)
if (r['team_a_id'], r['team_b_id']) != (A, B):
    sys.exit('m-%d مش هليوبوليس × مصر للبترول (%s × %s)' % (MID, r['team_a_id'], r['team_b_id']))
if r['score_a'] is not None or r['score_b'] is not None:
    if (r['score_a'], r['score_b']) == (SA, SB):
        print('m-%d مسجل خلاص %d–%d' % (MID, SA, SB))
    else:
        sys.exit('وقفة: m-%d مسجل %s–%s مش %d–%d — مش بعدّل من دماغي' % (MID, r['score_a'], r['score_b'], SA, SB))
else:
    print('m-%d: هليوبوليس (أ) %d – %d مصر للبترول (١ يناير ٢٠٢٧ ٦:٠٠ م، صالة مصر للبترول)' % (MID, SA, SB))
    if APPLY:
        c.execute('''update matches set score_a=?, score_b=?, status='finished',
                     notes=coalesce(notes,'')||char(10)||? where id=?''', (SA, SB, NOTE, MID))
        c.commit()
        print('اتسجلت')

if APPLY:
    for cmd in ([sys.executable, '/tmp/central/stage_hub.py', ROOT, str(ST)],
                [sys.executable, '/tmp/central/match_result_inject.py', ROOT, '--apply', '--stage', str(ST)],
                [sys.executable, '/tmp/central/day_pages.py', ROOT, '2027-01-01'],
                [sys.executable, '/tmp/central/matches_strip_row.py', ROOT],
                [sys.executable, '/tmp/central/home_latest_results.py', ROOT],
                [sys.executable, '/tmp/central/patch_card_scores_by_team.py', ROOT, str(MID),
                 ROOT + '/p/t-tm-00103.html', ROOT + '/p/t-tm-00017.html']):
        res = subprocess.run(cmd, capture_output=True, text=True)
        print(' ', cmd[1].split('/')[-1], (res.stdout or res.stderr or '').strip()[-140:])
c.close()
