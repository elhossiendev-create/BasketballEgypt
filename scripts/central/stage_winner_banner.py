#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Champion line for a knockout stage, from the DB.

The site's round-robin banner (stage_champion_banner.py) reads a table; a knockout stage has no
table, so the winner comes from the stage's final match — and only when that match is finished and
has a score. The line is written above the stage's table/cards on the stage page and on the
competition page(s), wrapped in <!--STWIN--> markers so it is idempotent and disappears if the
result is removed. Owner rule: never a champion without a finished deciding match.

Usage: stage_winner_banner.py ROOT STAGE_ID [PAGE ...] [--apply]
"""
import html
import os
import re
import sqlite3
import sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
args = [a for a in sys.argv[1:] if not a.startswith('/') and not a.startswith('--')]
STAGE = int(args[0])
PAGES = args[1:]
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
START, END = '<!--STWIN-->', '<!--/STWIN-->'
E = lambda s: html.escape(str(s), quote=True)


def winner(con):
    rows = con.execute(
        'select m.id, m.round_ar, m.score_a, m.score_b, m.status, a.name_ar an, b.name_ar bn,'
        ' a.id ai, b.id bi from matches m left join teams a on a.id=m.team_a_id'
        ' left join teams b on b.id=m.team_b_id where m.stage_id=? order by m.id', (STAGE,)).fetchall()
    fin = [r for r in rows if (r['round_ar'] or '').strip() == 'النهائي']
    if not fin:
        return None, 'no final match in stage %d' % STAGE
    r = fin[-1]
    if r['status'] != 'finished' or r['score_a'] is None or r['score_b'] is None:
        return None, 'final %d not finished' % r['id']
    if r['score_a'] == r['score_b']:
        return None, 'final %d is a draw — no winner' % r['id']
    win = (r['an'], r['ai']) if r['score_a'] > r['score_b'] else (r['bn'], r['bi'])
    return dict(team=win[0], tid=win[1], match=r['id'],
                score='%d–%d' % (max(r['score_a'], r['score_b']), min(r['score_a'], r['score_b']))), None


def block(w, stname, tname):
    return (START +
            '<div class="stwin" style="margin:14px 0 4px;padding:12px 14px;border-radius:14px;'
            'background:#FFF4E8;border:1px solid #F6C08A">'
            '<b style="color:#E8590C;font-size:17px">🏆 %s — بطل مرحلة «%s» %s</b>'
            '<div style="font-size:13px;color:#5b6b82;margin-top:4px">بعد الفوز في النهائي %s على %s</div>'
            '</div>' % (E(w['team']), E(stname), E(tname), E(w['score']), E(w['other'])) +
            END)


def main():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    w, why = winner(con)
    if not w:
        print('SKIP:', why)
        return 1
    st = con.execute('select name_ar, tournament_id from stages where id=?', (STAGE,)).fetchone()
    tr = con.execute('select name_ar from tournaments where id=?', (st['tournament_id'],)).fetchone()
    fin = con.execute('select a.name_ar an, b.name_ar bn, score_a, score_b from matches m'
                      ' left join teams a on a.id=m.team_a_id left join teams b on b.id=m.team_b_id'
                      ' where m.id=?', (w['match'],)).fetchone()
    w['other'] = fin['bn'] if fin['an'] == w['team'] else fin['an']
    html_block = block(w, st['name_ar'], tr['name_ar'])
    for rel in PAGES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('MISSING', rel)
            continue
        s = open(p, encoding='utf-8').read()
        s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
        if rel.endswith('st-%d.html' % STAGE):
            anchor = s.find('<h2>')
        else:
            anchor = s.find('id="st%d"' % STAGE)
            anchor = s.find('<div class="gin">', anchor) if anchor > 0 else -1
        if anchor < 0:
            print('NO ANCHOR', rel)
            continue
        s = s[:anchor] + html_block + s[anchor:]
        if APPLY:
            open(p, 'w', encoding='utf-8').write(s)
        print('%s %s — champion %s (%s)' % ('WROTE' if APPLY else 'would write', rel, w['team'], w['score']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
