# -*- coding: utf-8 -*-
"""Fail the build when a match page shows a score or a winner that does not match the database.

For every finished match in the DB this reads p/m-<id>.html and checks:
  * the score card carries dir="ltr" (so RTL cannot flip the two numbers),
  * the card score equals score_a - score_b in that order,
  * the two teams appear in the card in the DB order (home first),
  * the prose sentence carries the same numbers,
  * the winner named in the prose is the team with the higher score.

Exit 1 on any mismatch.
"""
import sqlite3, re, sys, html, os

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row


def norm(x):
    x = html.unescape(x or '')
    x = x.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    x = re.sub(r'[\u064B-\u065F\u200e\u200f\u2066-\u2069]', '', x)
    x = re.sub(r'[\(\)\[\]\{\}<>«»"\'\-–—\.]', ' ', x)
    # the site's own abbreviation for a youth centre (same map the zone sheets use)
    x = re.sub(r'\b\u0645\s+\u0634\b', '\u0645\u0631\u0643\u0632 \u0634\u0628\u0627\u0628', x)
    x = re.sub(r'[^\w\u0600-\u06FF]+', ' ', x)  # any accent or odd apostrophe (KPA Women\u00b4s vs Women's)
    return re.sub(r'\s+', ' ', x).strip()


def toks(x):
    return set(t[2:] if t.startswith('ال') and len(t) > 4 else t for t in norm(x).split())


def same(x, y):
    x, y = norm(x), norm(y)
    if x == y or x in y or y in x:
        return True
    a, b = toks(x), toks(y)
    return bool(a) and bool(b) and (a <= b or b <= a)


rows = db.execute("""select m.id,m.score_a,m.score_b,m.status,m.is_walkover,ta.name_ar a,tb.name_ar b
                     from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                     where m.status='finished' and m.score_a is not null and m.score_b is not null
                     order by m.id""").fetchall()

bad = []
checked = 0
missing = 0
for r in rows:
    p = '%s/p/m-%d.html' % (ROOT, r['id'])
    if not os.path.exists(p):
        missing += 1
        continue
    s = open(p, encoding='utf-8', errors='ignore').read()
    checked += 1
    m = re.search(r'<div class="vs">(.*?)</div>', s, re.S)
    if not m:
        bad.append((r['id'], 'no score card'))
        continue
    card = m.group(1)
    sm = re.search(r'<span class="sc"([^>]*)>(\d+)\s*-\s*(\d+)</span>', card)
    if sm:
        # legacy layout: one score span for the whole card, must be dir="ltr"
        if 'dir="ltr"' not in sm.group(1):
            bad.append((r['id'], 'card score has no dir="ltr"'))
        ca, cb = int(sm.group(2)), int(sm.group(3))
        tls = re.findall(r'<a class="tl"[^>]*>(.*?)</a>', card, re.S)
    else:
        # block layout (blocks_score_cards.py): each team's score sits inside its own
        # <span class="tb"> block, so the pairing and the order are structural and
        # cannot be flipped by RTL. Read the two blocks in document order.
        blocks = re.findall(r'<span class="tb[^"]*">(.*?)<b class="sv"[^>]*>(\d+)</b>', card, re.S)
        names = []
        for blk, _n in blocks:
            nm = re.search(r'<a class="tl"[^>]*>(.*?)</a>', blk, re.S)
            names.append(nm.group(1) if nm else blk)
        if len(blocks) != 2:
            bad.append((r['id'], 'no numeric score in card'))
            continue
        ca, cb = int(blocks[0][1]), int(blocks[1][1])
        tls = names
    if (ca, cb) != (r['score_a'], r['score_b']):
        bad.append((r['id'], 'card score %d-%d != DB %d-%d' % (ca, cb, r['score_a'], r['score_b'])))
    if len(tls) >= 2:
        if not same(tls[0], r['a']) or not same(tls[1], r['b']):
            bad.append((r['id'], 'card team order %s / %s != DB %s / %s' % (norm(tls[0]), norm(tls[1]), norm(r['a']), norm(r['b']))))
    pm = re.search(r'نتيجة المباراة:[^<]*<[^>]*>?([^<]*?)(\d+)\s*-\s*(\d+)([^<]*)', s)
    if pm:
        if (int(pm.group(2)), int(pm.group(3))) != (r['score_a'], r['score_b']):
            bad.append((r['id'], 'prose score %s-%s != DB %d-%d' % (pm.group(2), pm.group(3), r['score_a'], r['score_b'])))
    wm = re.search(r'بطل المباراة:\s*<b><a[^>]*>(.*?)</a>', s, re.S)
    if wm:
        winner = norm(wm.group(1))
        na, nb = norm(r['a']), norm(r['b'])
        if winner == na:
            side = 'a'
        elif winner == nb:
            side = 'b'
        elif same(winner, r['a']) and same(winner, r['b']):
            side = None          # ambiguous: the two team names are too close to tell apart
        elif same(winner, r['a']):
            side = 'a'
        elif same(winner, r['b']):
            side = 'b'
        else:
            bad.append((r['id'], 'winner "%s" matches neither team (%s / %s)' % (winner, norm(r['a']), norm(r['b']))))
            side = None
        if side == 'a' and not r['score_a'] > r['score_b']:
            bad.append((r['id'], 'winner "%s" but its score %d is not higher than %d' % (winner, r['score_a'], r['score_b'])))
        if side == 'b' and not r['score_b'] > r['score_a']:
            bad.append((r['id'], 'winner "%s" but its score %d is not higher than %d' % (winner, r['score_b'], r['score_a'])))

print('score check: %d finished matches, %d pages checked, %d without a page, %d problems' % (len(rows), checked, missing, len(bad)))
for b in bad[:20]:
    print('  m-%d: %s' % b)
sys.exit(1 if bad else 0)
