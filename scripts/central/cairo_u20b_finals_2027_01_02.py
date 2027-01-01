# -*- coding: utf-8 -*-
"""القاهرة شباب تحت ٢٠ — آخر ماتشات الدورة المجمعة الثانية (المراكز ١–٤)، ٢ يناير ٢٠٢٧.

قرار المالك (عبر Main، ١ يناير ٢٠٢٧ ١٠:٣٧ م): المصرية للاتصالات × مصر للتأمين ٦:٠٠ م (تحديد
المركز الثالث والبرونزية)، والأهلي × الجزيرة ٨:٠٠ م (البطل والوصيف) — صالة ٣ مجمع الصالات
المغطاة باستاد القاهرة (venue 200)، مرحلة 342 «الدورة المجمعة الثانية»، مجموعة 318.
وبيهم يتحدد البطل/التاني/التالت من نتيجة الماتشين (مش من الجدول لوحده).

نفس التشغيل بيشيل الصفين المكررين m-5980 و m-5981 (نسختين «scheduled» من ماتشين
مسجلين خلاص في مرحلة 342 بنفس التاريخ والوقت) — بيتأكد الأول إن المكرر موجود ومسجل.
idempotent. Usage: cairo_u20b_finals_2027_01_02.py [ROOT] [--apply]
"""
import sqlite3, sys, subprocess

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
T, ST, G, V, D = 13, 342, 318, 200, '2027-01-02'
NEW = [
    (22, 5, '18:00', 'تحديد المركز الثالث والبرونزية — قرار المالك (عبر Main) ١ يناير ٢٠٢٧'),
    (1, 6, '20:00', 'نهائي الدورة المجمعة الثانية — البطل والوصيف — قرار المالك (عبر Main) ١ يناير ٢٠٢٧'),
]
DUP = [5980, 5981]

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
n = 0
for a, b, tm, note in NEW:
    ex = c.execute('''select id from matches where tournament_id=? and stage_id=? and match_date=? and
                      ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))''',
                   (T, ST, D, a, b, b, a)).fetchone()
    if ex:
        print('exists m-%d' % ex['id']); continue
    print('add %s %s %s × %s' % (D, tm, a, b))
    if APPLY:
        c.execute('''insert into matches(tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                     team_a_id,team_b_id,status,notes) values(?,?,?,?,?,?,?,?,'scheduled',?)''',
                  (T, ST, G, D, tm, V, a, b, note))
        n += 1
if APPLY:
    c.commit()
    print('added', n)
    for mid in DUP:
        r = c.execute('select * from matches where id=?', (mid,)).fetchone()
        if not r:
            print('dup m-%d already gone' % mid); continue
        same = c.execute('''select id from matches where id!=? and tournament_id=? and match_date=? and match_time=?
                            and status='finished' and score_a is not null and
                            ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))''',
                         (mid, r['tournament_id'], r['match_date'], r['match_time'],
                          r['team_a_id'], r['team_b_id'], r['team_b_id'], r['team_a_id'])).fetchone()
        if not same:
            print('KEEP m-%d: no finished twin found' % mid); continue
        c.execute('delete from matches where id=?', (mid,)); print('deleted duplicate m-%d (twin m-%d)' % (mid, same['id']))
    c.commit()
    for cmd in ([sys.executable, '/tmp/central/recompute_group_standings.py', str(G)],
                [sys.executable, '/tmp/central/group_table_refresh.py', ROOT, str(G)],
                [sys.executable, '/tmp/central/stage_hub.py', ROOT, str(ST)],
                [sys.executable, '/tmp/central/stage_hub.py', ROOT, '259'],
                [sys.executable, '/tmp/central/day_pages.py', ROOT, D],
                [sys.executable, '/tmp/central/matches_strip_row.py', ROOT]):
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(' ', ' '.join(cmd[1:]).split('/')[-1], (r.stdout or '').strip()[-160:])
c.close()
