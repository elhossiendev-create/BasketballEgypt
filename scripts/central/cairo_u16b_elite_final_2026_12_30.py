# -*- coding: utf-8 -*-
"""Owner's result via Main (30 Dec 2026): the Cairo U16 boys elite final —
الزهور (ب) 73 – 65 مركز شباب الجزيرة, Wednesday 30 Dec 2026, hall not announced.

The final was not in the database: stage 333 (نهائي دوري النخبة, tournament 5) held the four-team
round robin 28–29 Dec but no الزهور × الجزيرة match. This creates it in that stage and group 322,
with venue_id left NULL (owner: «الصالة لسه مش معروفة — سيبها فاضية وماتخمنش»), and writes the
champion line on the stage page as a marked block so a rebuild never duplicates it.
Idempotent. Usage: cairo_u16b_elite_final_2026_12_30.py [--apply] [ROOT]
"""
import io, os, re, sqlite3, sys

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (ARGS[0] if ARGS else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
TOUR, STAGE, GROUP = 5, 333, 322
ZOHOUR, GAZIRA = 98, 29
DATE, SA, SB = '2026-12-30', 73, 65
START, END = '<!--champ-badge-start-->', '<!--champ-badge-end-->'
BADGE = (START +
         '<div class="champ" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
         'padding:12px 16px;margin:12px 0;font-weight:800;color:#1B2A41">'
         '🏆 بطل منطقة القاهرة ناشئين تحت ١٦ سنة — دوري النخبة 2026/2027: الزهور (ب)'
         '<div style="font-weight:600;margin-top:6px">النهائي: الزهور (ب) ٧٣ – ٦٥ مركز شباب الجزيرة — الأربعاء ٣٠ ديسمبر ٢٠٢٦</div>'
         '<div style="font-weight:600;margin-top:4px">الوصيف: مركز شباب الجزيرة</div>'
         '</div>' + END)
NOTE = ('المصدر: صاحب الموقع عبر Main، ٣٠ ديسمبر ٢٠٢٦ — نهائي نخبة القاهرة أولاد تحت ١٦ سنة. '
        'الصالة غير معلنة فمسيبة فاضية.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

row = c.execute("""select id from matches where tournament_id=? and stage_id=? and team_a_id=?
                   and team_b_id=? and match_date=?""", (TOUR, STAGE, ZOHOUR, GAZIRA, DATE)).fetchone()
print('match', row['id'] if row else None)
if APPLY:
    if row:
        mid = row['id']
        c.execute("""update matches set score_a=?,score_b=?,status='finished',is_walkover=0,
                     result_missing=0,venue_id=NULL,group_id=?,notes=? where id=?""",
                  (SA, SB, GROUP, NOTE, mid))
    else:
        mid = (c.execute('select max(id) from matches').fetchone()[0] or 0) + 1
        c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,match_time,venue_id,
                     team_a_id,team_b_id,score_a,score_b,status,is_walkover,result_missing,version,
                     sheet_verified,notes) values(?,?,?,?,?,NULL,NULL,?,?,?,?,'finished',0,0,1,1,?)""",
                  (mid, TOUR, STAGE, GROUP, DATE, ZOHOUR, GAZIRA, SA, SB, NOTE))
    c.commit()
    print('written — match', mid)

p = os.path.join(ROOT, 'p/st-%d.html' % STAGE)
if os.path.exists(p):
    s = io.open(p, encoding='utf8').read()
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
    m = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', s, re.S)
    if not m:
        print('no anchor in st-%d' % STAGE)
    else:
        s = s[:m.end()] + BADGE + s[m.end():]
        if APPLY:
            io.open(p, 'w', encoding='utf8').write(s)
        print('badge on p/st-%d.html' % STAGE)
else:
    print('page missing', p)
print('applied' if APPLY else 'dry run')
