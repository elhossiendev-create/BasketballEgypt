# -*- coding: utf-8 -*-
"""The Murtabit final series line on the U16 girls final's match page (AR + EN).

The Murtabit title is decided by the combined senior and U16 girls results (owner via Main, 27 Dec
2026), so the game page says where the series stands instead of reading like a one-off final. The
line is computed from the two final stages in the DB, never typed by hand, and never names a champion.

Idempotent via <!--MSER--> markers. Usage: murtabit_final_series_note.py ROOT
"""
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
MATCH = 5874
M, ME = '<!--MSER-->', '<!--/MSER-->'

c = sqlite3.connect(DB)
rows = c.execute("""select t.name_ar tname, sa.name_ar wn, m.score_a, m.score_b
      from matches m join stages s on s.id=m.stage_id join tournaments t on t.id=m.tournament_id
      join teams a on a.id=m.team_a_id join teams b on b.id=m.team_b_id
      join teams sa on sa.id=(case when m.score_a>m.score_b then m.team_a_id else m.team_b_id end)
      where s.tournament_id in (87,88) and s.name_ar='الدور النهائي' and m.status='finished'
        and m.score_a is not null order by m.match_date,m.id""").fetchall()
if not rows:
    print('no final results yet')
    sys.exit(0)

wins, ar_lines, en_lines = {}, [], []
EN_CLUB = {'الأهلي': 'Al Ahly', 'سبورتنج': 'Sporting'}
for tname, wn, sa, sb in rows:
    wins[wn] = wins.get(wn, 0) + 1
    senior = 'سيدات' in (tname or '')
    ar_lines.append('%s (%s) %d–%d' % (wn, 'الكبار' if senior else 'ناشئات تحت ١٦', max(sa, sb), min(sa, sb)))
    en_lines.append('%s (%s) %d-%d' % (EN_CLUB.get(wn, wn), 'seniors' if senior else 'U16 girls',
                                       max(sa, sb), min(sa, sb)))
score_ar = ' · '.join('%s %d' % (k, v) for k, v in sorted(wins.items(), key=lambda kv: -kv[1]))
score_en = ' · '.join('%s %d' % (EN_CLUB.get(k, k), v) for k, v in sorted(wins.items(), key=lambda kv: -kv[1]))

AR = (M + '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;'
      'margin:12px 0"><b>سلسلة نهائي دوري المرتبط:</b> اللقب بيتحسم بمجموع نتايج الكبار وناشئات تحت ١٦ مع بعض '
      '— كل لقاء بيتحسب للفريق الفايز في فئته. المسجل لحد دلوقتي: %s. <b>السلسلة %s</b>، ومفيش بطل لحد ما '
      'السلسلة تخلص.</p>' % (' · '.join(ar_lines), score_ar) + ME)
EN = (M + '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;'
      'margin:12px 0"><b>Murtabit final series:</b> the title is decided by the combined senior and U16 '
      'girls results, and each game counts for the winner of its own category. Recorded so far: %s. '
      '<b>Series %s</b>; no champion until the series is decided.</p>' % (' · '.join(en_lines), score_en) + ME)

for path, block in ((ROOT + '/p/m-%d.html' % MATCH, AR), (ROOT + '/en/p/m-%d.html' % MATCH, EN)):
    try:
        s = open(path, encoding='utf-8').read()
    except FileNotFoundError:
        print('missing page:', path)
        continue
    s = re.sub(re.escape(M) + r'.*?' + re.escape(ME), '', s, flags=re.S)
    m = re.search(r"<div class='post-body[^>]*>", s) or re.search(r'<div class="post-body[^>]*>', s)
    if not m:
        m = re.search(r'</h1\s*>', s, re.I)
    if not m:
        print('no anchor:', path)
        continue
    s = s[:m.end()] + block + s[m.end():]
    open(path, 'w', encoding='utf-8').write(s)
    print('series note written:', path)
