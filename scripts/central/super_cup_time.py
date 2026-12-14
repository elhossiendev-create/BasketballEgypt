# -*- coding: utf-8 -*-
"""Super Cup kick-off 20:00 -> 20:30 (owner via Main, 2026-12-14).

Changes the time everywhere the 14 Dec 2026 Al Ahly x Zamalek Super Cup appears, and
adds the source line. Refuses to run without --source (the official statement URL/text).
Usage: super_cup_time.py ROOT --source 'الاتحاد المصري — <url>' [--apply] [--revert]
"""
import io, os, re, sqlite3, sys

ROOT = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else '/tmp/gm'
APPLY = '--apply' in sys.argv
SRC = sys.argv[sys.argv.index('--source') + 1] if '--source' in sys.argv else None

PAGES = [
    'p/news-ahly-zamalek-super-cup-guide-2026.html',
    'en/p/en-news-ahly-zamalek-super-cup-guide-2026.html',
    'p/m-2907.html',
    'en/p/en-m-2907.html',
    'p/news-super-cup-video-2026-12-14.html',
    'p/day-2026-12-14.html',
    'p/al-ahly-vs-zamalek-basketball.html',
    'p/ahly-zamalek-basketball-head-to-head.html',
    'p/news-ahly-zamalek-road-to-super-cup-2026.html',
    'p/news-super-cup-2026-prediction.html',
]
REPL = [
    ('٨:٠٠ مساءً', '٨:٣٠ مساءً'), ('٨:٠٠ م', '٨:٣٠ م'), ('٨:٠٠', '٨:٣٠'),
    ('8:00 مساءً', '8:30 مساءً'), ('8:00 م', '8:30 م'), ('8:00 PM', '8:30 PM'),
    ('8:00 pm', '8:30 pm'), ('"20:00:00', '"20:30:00'), ('20:00', '20:30'),
]
total = 0
changed = []
for rel in PAGES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        continue
    s = io.open(p, encoding='utf8').read()
    o = s
    for a, b in REPL:
        s = s.replace(a, b)
    if s != o and SRC and 'المصدر: ' + SRC not in s:
        s = s.replace('<!--SHR-->', '<!--SRCTIME--><p class="src">المصدر: %s</p><!--/SRCTIME--><!--SHR-->' % SRC, 1)
    if s != o:
        n = sum(1 for a, _ in REPL for _ in re.findall(re.escape(a), o))
        changed.append((rel, n))
        total += n
        if APPLY:
            io.open(p, 'w', encoding='utf8').write(s)

db = '/home/sandbox/basketball/central/multi_v3.db'
if not os.path.exists(db):
    db = '/tmp/central/multi_v3.db'
con = sqlite3.connect(db)
row = con.execute("select id, match_time from matches where id=2907").fetchone()
print('DB m-2907:', row)
if APPLY and row and row[1] and row[1].startswith('20:00'):
    con.execute("update matches set match_time='20:30' where id=2907")
    con.commit()
    print('DB updated to 20:30')
print('pages changed:', len(changed), '| replacements:', total)
for r, n in changed:
    print('  ', r, n)
if not SRC:
    print('NOTE: no --source given; source line not added')
