# -*- coding: utf-8 -*-
"""Placement groups played over two round robins: two tables under each other, one per round.

Owner rule via Main (21 Dec 2026): a placement group that is played as two round robins shows
«الدورة المجمعة الأولى» and «الدورة المجمعة الثانية» as separate tables on the same page, so a
table from the first round is never read as the final standing.

Rounds are read from the matches themselves: the dates are walked in order and a new round starts
when a pairing repeats. Every number comes from the database; a match without a recorded score
counts as played and decided only when its winner is declared, never with a made-up score.

Usage: placement_two_rounds.py ROOT PAGE STAGE_ID
"""
import html
import os
import re
import sqlite3
import sys
from collections import defaultdict

DB = '/tmp/central/multi_v3.db'
TD = 'padding:7px 6px;border-bottom:1px solid #eee;text-align:center'
TH = 'padding:7px 6px;border-bottom:1px solid #e6ded4;text-align:center;font-weight:700;background:#FFF4E8'
HDRS = ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط')


def rounds_of(matches):
    """split a group's matches into round robins by walking the dates in order"""
    by_date = defaultdict(list)
    for m in matches:
        by_date[m['match_date']].append(m)
    legs, seen = [], set()
    for d in sorted(by_date):
        pairs = {frozenset((m['a'], m['b'])) for m in by_date[d]}
        if pairs & seen:
            legs.append([])
            seen = set()
        if not legs:
            legs.append([])
        legs[-1].extend(by_date[d])
        seen |= pairs
    return legs


def table(ms, teams):
    S = defaultdict(lambda: dict(p=0, w=0, l=0, pf=0, pa=0, pts=0))
    for m in ms:
        S[m['a']]; S[m['b']]
        if m['sa'] is None or m['sb'] is None:
            if m['winner']:
                win = m['winner']; los = m['b'] if win == m['a'] else m['a']
                S[win]['p'] += 1; S[los]['p'] += 1
                S[win]['w'] += 1; S[win]['pts'] += 2
                S[los]['l'] += 1; S[los]['pts'] += 1
            continue
        a, b, sa, sb = m['a'], m['b'], m['sa'], m['sb']
        for t in (a, b):
            S[t]['p'] += 1
        S[a]['pf'] += sa; S[a]['pa'] += sb; S[b]['pf'] += sb; S[b]['pa'] += sa
        if sa > sb:
            S[a]['w'] += 1; S[b]['l'] += 1; S[a]['pts'] += 2; S[b]['pts'] += 1
        else:
            S[b]['w'] += 1; S[a]['l'] += 1; S[b]['pts'] += 2; S[a]['pts'] += 1
    order = sorted(S, key=lambda t: (-S[t]['pts'], -(S[t]['pf'] - S[t]['pa']), -S[t]['pf']))
    out = ['<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px;margin:6px 0 16px"><thead><tr>']
    for h in HDRS:
        out.append('<th style="%s">%s</th>' % (TH, h))
    out.append('</tr></thead><tbody>')
    for i, t in enumerate(order, 1):
        s = S[t]; d = s['pf'] - s['pa']
        cells = [str(i), teams.get(t, ''), s['p'], s['w'], s['l'], s['pf'], s['pa'],
                 ('+' if d > 0 else '') + str(d), s['pts']]
        out.append('<tr>' + ''.join('<td style="%s">%s</td>' % (TD, c) for c in cells) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    root = '/tmp/gm'
    if args and args[0].startswith('/'):
        root = args[0].rstrip('/'); args = args[1:]
    page, sid = args[0], int(args[1])
    con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
    teams = {r['id']: r['name_ar'] for r in con.execute('select id,name_ar from teams')}
    wins = {r['match_id']: r['winner_team_id'] for r in con.execute('select match_id,winner_team_id from match_declared_win')}
    gs = [dict(r) for r in con.execute('select id,name_ar from groups where stage_id=? order by id', (sid,))]
    if len(gs) < 2:
        print('stage %d has %d group(s)' % (sid, len(gs))); return
    AR = ['١', '٢', '٣', '٤', '٥', '٦', '٧', '٨']
    out = []
    for gi, g in enumerate(gs):
        ms = [dict(r) for r in con.execute(
            'select id,team_a_id a,team_b_id b,score_a sa,score_b sb,match_date from matches where group_id=? order by match_date,match_time,id',
            (g['id'],))]
        if not ms:
            continue
        legs = rounds_of(ms)
        label = 'المراكز %s–%s' % (AR[gi * 4], AR[gi * 4 + 3])
        for li, leg in enumerate(legs):
            name = 'الدورة المجمعة الأولى' if li == 0 else ('الدورة المجمعة الثانية' if li == 1 else 'الدورة المجمعة %s' % AR[li])
            for m in leg:
                m['winner'] = wins.get(m['id'])
            out.append('<h3 style="font-size:17px;color:#1B2A41;margin:16px 0 6px">%s — %s</h3>' % (label, name))
            out.append(table(leg, teams))
    block = '<!--two-rounds-start-->' + ''.join(out) + '<!--two-rounds-end-->'
    path = os.path.join(root, page)
    s = open(path, encoding='utf-8').read()
    a = s.find('<!--two-rounds-start-->')
    if a >= 0:
        b = s.find('<!--two-rounds-end-->', a)
        new = s[:a] + block + s[b + len('<!--two-rounds-end-->'):]
    else:
        anchor = 'id="st%d"' % sid
        i = s.find(anchor)
        if i >= 0:
            j = s.find('</summary>', i)
            if j < 0:
                print('no summary'); return
            j += len('</summary>')
        else:
            m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
            if not m:
                print('anchor not found'); return
            j = m.end()
        new = s[:j] + block + s[j:]
    if new != s:
        open(path, 'w', encoding='utf-8').write(new)
    print('%s: stage %d → %d tables' % (page, sid, len(out) // 2))


if __name__ == '__main__':
    main()
