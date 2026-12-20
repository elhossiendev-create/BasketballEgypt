# -*- coding: utf-8 -*-
"""A finished match page whose card still shows «×» gets its result from the database.

Some match pages were built by generators that wrote a plain team-versus-team card with no
score slot. When the match is later finished, the page keeps «×» while the database holds the
result. This rewrites only that card, in the block layout the score gate reads
(<span class="tb"><a class="tl">name</a><b class="sv">score</b></span>), home team first,
so RTL can never flip the numbers.

Usage: finished_vs_cards.py [ROOT] [--apply] [match-id ...]
"""
import os, re, sqlite3, sys

ROOT = '/tmp/gm'
ids = []
for a in sys.argv[1:]:
    if a.startswith('--'):
        continue
    if a.startswith('/'):
        ROOT = a.rstrip('/')
    elif a.isdigit():
        ids.append(int(a))
APPLY = '--apply' in sys.argv

db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row
if ids:
    rows = [db.execute('select * from matches where id=?', (i,)).fetchone() for i in ids]
    rows = [r for r in rows if r]
else:
    rows = db.execute("""select * from matches where status='finished' and score_a is not null
                         and score_b is not null order by id""").fetchall()

fixed = skipped = missing = 0
for r in rows:
    p = os.path.join(ROOT, 'p', 'm-%d.html' % r['id'])
    if not os.path.exists(p):
        missing += 1
        continue
    s = open(p, encoding='utf-8').read()
    m = re.search(r'<div class="vs">(.*?)</div>', s, re.S)
    if not m:
        skipped += 1
        continue
    card = m.group(1)
    if '<b class="sv"' in card or 'class="sc"' in card:
        skipped += 1
        continue
    links = re.findall(r'<a class="tl"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', card, re.S)
    if len(links) != 2:
        skipped += 1
        continue
    (h1, n1), (h2, n2) = links
    sa, sb = r['score_a'], r['score_b']
    w1, w2 = sa > sb, sb > sa
    new = ('<span class="tb%s"><a class="tl" href="%s">%s</a><b class="sv">%d</b>%s</span>'
           '<span class="vsm">–</span>'
           '<span class="tb%s"><a class="tl" href="%s">%s</a><b class="sv">%d</b>%s</span>') % (
        ' win' if w1 else '', h1, n1, sa, '<i class="wchk">✓</i>' if w1 else '',
        ' win' if w2 else '', h2, n2, sb, '<i class="wchk">✓</i>' if w2 else '')
    s = s[:m.start(1)] + new + s[m.end(1):]
    if APPLY:
        open(p, 'w', encoding='utf-8').write(s)
    fixed += 1
    print('m-%d: card rebuilt %d-%d%s' % (r['id'], sa, sb, '' if APPLY else ' (dry)'))
print('finished_vs_cards: %d rebuilt, %d skipped, %d without a page%s'
      % (fixed, skipped, missing, '' if APPLY else ' (dry)'))
