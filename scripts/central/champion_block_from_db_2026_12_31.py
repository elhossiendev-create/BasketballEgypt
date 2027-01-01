# -*- coding: utf-8 -*-
"""«بطل البطولة» block on a competition/stage page, read from tournament_champion.

Owner via Main (31 Dec 2026): the champion must show on the competition page / standings — Alexandria
U20 (الاتحاد السكندري) and Qena-Luxor-Red Sea U18 (نادي الغردقة الرياضي، ومتأهل لبطولة الجمهورية).
The text comes from the DB (tournament_champion) so nothing is typed twice. Idempotent: the block is
replaced between its markers. Usage: champion_block_from_db_2026_12_31.py ROOT [--apply]
"""
import html, io, os, re, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import champion_policy

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
# tournament_id -> (page, extra sentence)
MAP = {14: ('p/c-alex-u20-boys.html', 'بطل دوري منطقة الإسكندرية شباب تحت ٢٠ سنة ٢٠٢٦/٢٠٢٧'),
       140: ('p/st-332.html', 'بطل بطولة النخبة ناشئات تحت ١٦ سنة القاهرة ٢٠٢٦/٢٠٢٧'),
       80: ('p/st-146.html', 'بطل منطقة قنا والأقصر والبحر الأحمر ناشئين تحت ١٨ سنة ٢٠٢٦/٢٠٢٧ — ومتأهل لبطولة الجمهورية')}
START, END = '<!--CHAMP:start-->', '<!--CHAMP:end-->'
c = sqlite3.connect('/tmp/central/multi_v3.db')
done = 0
for tid, (page, label) in MAP.items():
    if champion_policy.blocked(tid):
        print('skip blocked by no-champion policy', tid); continue
    row = c.execute('select champion from tournament_champion where tournament_id=?', (tid,)).fetchone()
    p = os.path.join(ROOT, page)
    if not row or not os.path.exists(p):
        print('skip', tid, page, 'champ' if row else 'no champion'); continue
    s = io.open(p, encoding='utf8').read()
    block = (START + '<div style="background:#1B2A41;color:#FFF4E8;border-radius:14px;padding:14px 16px;margin:12px 0;'
             'font-size:17px;line-height:1.9">🏆 <b>%s:</b> %s</div>' % (html.escape(label), html.escape(row[0])) + END)
    if START in s and END in s:
        i = s.index(START); j = s.index(END) + len(END); new = s[:i] + block + s[j:]
    else:
        m = re.search(r"(<div class=['\"]nw[^'\"]*['\"][^>]*>)", s) or re.search(r"(<h1[^>]*>.*?</h1>)", s, re.S)
        if not m:
            print('no anchor in', page); continue
        new = s[:m.end()] + block + s[m.end():]
    if new != s:
        done += 1
        if APPLY:
            io.open(p, 'w', encoding='utf8').write(new)
print('champion blocks written:', done, '|', 'applied' if APPLY else 'dry run')
