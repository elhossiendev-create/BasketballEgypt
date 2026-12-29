# -*- coding: utf-8 -*-
"""«البطل» line on a competition page for the Murtabit league.

Owner's rule (29 Dec 2026, via Main): the Murtabit title is NOT decided inside each final on its own.
It is decided by the club across its first team AND its under-16 team together: count the matches each
club won out of the four legs (home and away for each of the two finals). The club with more wins is
the champion; the aggregate points are shown as the evidence but they do not decide it.

Nothing is typed by hand: every number and the champion itself are computed from the matches stored in
the database, and the script refuses to write a line when a leg is missing, when the two sides are the
same club, or when the win count is level (no champion is invented).

Usage: champion_line.py ROOT            # write the block into the local build
       champion_line.py ROOT --check    # print what would be written, touch nothing
"""
import html
import io
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
CHECK = '--check' in sys.argv
DB = '/tmp/central/multi_v3.db'
START, END = '<!--champ-start-->', '<!--champ-end-->'
E = html.escape

# page -> one entry per competition: title, the legs to count (tournament id, match ids)
TARGETS = {
    'p/z-ebf-murtabit-r8.html': [
        ('دوري المرتبط — سيدات', [(87, (5306, 5307)), (88, (5874, 5917))]),
    ],
}

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
club = {r['id']: r['name_ar'] for r in db.execute('select id,name_ar from clubs')}
# Display only: the database stores «الاهلي» without the hamza, the site writes «الأهلي».
DISPLAY = {'الاهلي': 'الأهلي'}
club = {k: DISPLAY.get(v, v) for k, v in club.items()}


def load(group):
    rows = []
    for tid, mids in group:
        for mid in mids:
            r = db.execute("""select m.id, m.tournament_id, m.score_a, m.score_b, m.status,
                                     ta.club_id ca, tb.club_id cb
                              from matches m join teams ta on ta.id=m.team_a_id
                                             join teams tb on tb.id=m.team_b_id
                              where m.id=?""", (mid,)).fetchone()
            assert r and r['tournament_id'] == tid, ('match not in tournament', mid, tid)
            assert r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None, \
                ('leg not finished', mid)
            assert r['ca'] != r['cb'], ('same club on both sides', mid)
            rows.append(r)
    return rows


def build(title, group):
    rows = load(group)
    wins, pts = {}, {}
    for r in rows:
        a, b = r['ca'], r['cb']
        pts[a] = pts.get(a, 0) + r['score_a']
        pts[b] = pts.get(b, 0) + r['score_b']
        if r['score_a'] > r['score_b']:
            wins[a] = wins.get(a, 0) + 1
        elif r['score_b'] > r['score_a']:
            wins[b] = wins.get(b, 0) + 1
        else:
            raise SystemExit('a leg ended level, the rule says nothing about that: match %d' % r['id'])
    assert len(wins) == 2, wins
    (c1, w1), (c2, w2) = sorted(wins.items(), key=lambda kv: -kv[1])
    assert w1 != w2, ('title level on wins, no champion from the table', wins)
    detail = '%s %d – %d %s (مباريات: %d – %d)' % (club[c1], pts[c1], pts[c2], club[c2], w1, w2)
    return ('<div dir="rtl" style="margin:14px 0;padding:10px 14px;background:#FFF4E8;'
            'border:2px solid #E8590C;border-radius:12px">'
            '<b style="color:#1B2A41">%s — البطل: %s</b>'
            '<div style="font-size:14px;margin-top:4px">%s</div></div>'
            % (E(title), E(club[c1]), E(detail)))


for rel, items in TARGETS.items():
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print('missing', path)
        continue
    blocks = [build(title, group) for title, group in items]
    text = START + '<div class="champions">' + ''.join(blocks) + '</div>' + END
    if CHECK:
        print(re.sub(r'<[^>]+>', ' ', text))
        continue
    s = io.open(path, encoding='utf8').read()
    s = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
    m = re.search(r'</h1>', s)
    at = m.end() if m else s.find('<body')
    s = s[:at] + '\n' + text + s[at:]
    io.open(path, 'w', encoding='utf8').write(s)
    print('champion line written on', rel)
