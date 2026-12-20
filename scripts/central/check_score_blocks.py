# -*- coding: utf-8 -*-
"""Fail when a team's score is not inside that team's own block.

Structure checked on every finished match page: the card holds two blocks
(<span class="tb">name<b class="sv">number</b></span>), the first block's number is the
stored score_a and the second's is score_b, and no score is left as a bare run of text
between the names (the shape that the page direction can flip).

Usage: check_score_blocks.py ROOT
Exit code 1 on any mismatch.
"""
import os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

# the winning block also carries class "win" and a check marker between </b> and </span>
BLOCK = re.compile(r'<span class="tb[^"]*">(.*?)<b class="sv"[^>]*>(\d+)</b>(?:<i class="wchk"[^>]*>[^<]*</i>)?</span>', re.S)
BARE = re.compile(r'<span class="sc"[^>]*>\s*\d+\s*[-–]\s*\d+\s*</span>')
CARD = re.compile(r'<div class="vs[^"]*">(.*?)</div>', re.S)

bad = []
pages = cards = 0
for r in db.execute("""select id, score_a, score_b from matches
                       where status='finished' and score_a is not null and score_b is not null"""):
    f = '%s/p/m-%d.html' % (ROOT, r['id'])
    if not os.path.exists(f):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    m = CARD.search(s)
    if not m:
        bad.append(('p/m-%d.html' % r['id'], 'no match card found'))
        continue
    pages += 1
    card = m.group(1)
    if BARE.search(card):
        bad.append(('p/m-%d.html' % r['id'], 'a score is still a bare run of text between the names'))
        continue
    blocks = BLOCK.findall(card)
    if len(blocks) != 2:
        bad.append(('p/m-%d.html' % r['id'], 'card has %d score blocks, expected 2' % len(blocks)))
        continue
    cards += 1
    got = (blocks[0][1], blocks[1][1])
    want = (str(r['score_a']), str(r['score_b']))
    if got != want:
        bad.append(('p/m-%d.html' % r['id'], 'block scores %s - %s but the database has %s - %s'
                    % (got[0], got[1], want[0], want[1])))

# card lists: no score may be left as one run between two names
lists = 0
for name in sorted(os.listdir(ROOT + '/p')):
    if not (name.startswith('day-') and name.endswith('.html')):
        continue
    s = open(ROOT + '/p/' + name, encoding='utf-8', errors='ignore').read()
    lists += 1
    left = len(BARE.findall(s))
    if left:
        bad.append(('p/' + name, '%d score(s) still written as one run between the names' % left))

print('score block check: %d match page(s), %d card(s) verified, %d day page(s), %d problem(s)'
      % (pages, cards, lists, len(bad)))
for b in bad[:40]:
    print('  %s | %s' % b)
sys.exit(0 if not bad else 1)
