# -*- coding: utf-8 -*-
"""Block «نجم المباراة / أفضل ٣ لاعبات» on a match page and its box page, from the stored box rows.

Owner (via Main, 25 Dec 2026): «MVP الماتش + أفضل ٣ لاعبات، بتقييم الموقع (الكفاءة لكل ٤٠ دقيقة،
أقل حاجة ١٠ دقايق لعب)» — so the ranking is efficiency per 40 minutes, and a player under ten
minutes is not ranked at all (she still appears in the sheet table above).

Nothing is invented: EF and minutes come from box_scores (the official FIBA sheet rows).
Usage: match_mvp_block.py ROOT MATCH_ID [MATCH_ID ...]
"""
import html
import os
import re
import sqlite3
import sys

ROOT = sys.argv[1]
IDS = [int(x) for x in sys.argv[2:]]
E = html.escape
c = sqlite3.connect('/tmp/central/multi_v3.db')
c.row_factory = sqlite3.Row
MIN_SEC = 10 * 60          # owner rule: at least ten minutes played


def secs(t):
    if not t:
        return 0
    p = str(t).split(':')
    try:
        return int(p[0]) * 60 + int(p[1]) if len(p) > 1 else int(p[0]) * 60
    except ValueError:
        return 0


def players(mid):
    out = {}
    for r in c.execute("select team_id,name_ar,pts,trb,ast,st,blk,eff,minutes from box_scores "
                       "where match_id=? and row_type='player' and name_ar is not null", (mid,)):
        s = secs(r['minutes'])
        if s < MIN_SEC:
            continue
        out.setdefault(r['team_id'], []).append(dict(r, rating=(r['eff'] or 0) * 40.0 * 60 / s))
    return out


def team_name(tid):
    r = c.execute("select name_ar from teams where id=?", (tid,)).fetchone()
    return r[0] if r else str(tid)


def block(mid):
    data = players(mid)
    if not data:
        return ''
    h = '<h2>نجم المباراة</h2>'
    best = None
    for tid, pl in data.items():
        for x in pl:
            if best is None or x['rating'] > best[1]['rating']:
                best = (tid, x)
    tid, x = best
    h += ('<p><b>%s</b> (%s): %s نقطة، %s متابعة، %s تمريرة — كفاءة %s في %s دقيقة، '
          'وتقييم الموقع %.1f.</p>') % (E(x['name_ar']), E(team_name(tid)), x['pts'], x['trb'], x['ast'],
                                        x['eff'], E(str(x['minutes']).split(':')[0]), x['rating'])
    for tid, pl in data.items():
        top = sorted(pl, key=lambda p: -p['rating'])[:3]
        h += '<p><b>%s — أفضل ٣ لاعبات:</b> ' % E(team_name(tid))
        h += ' · '.join('%s %.1f' % (E(p['name_ar']), p['rating']) for p in top)
        h += '</p>'
    h += ('<p class="src">التقييم = الكفاءة (EF) لكل ٤٠ دقيقة لعب؛ اللاعبات اللي لعبت أقل من ١٠ دقايق '
          'مش داخلة الترتيب. الأرقام من كشف FIBA الرسمي.</p>')
    return '<!--MVP-->' + h + '<!--/MVP-->'


for mid in IDS:
    blk = block(mid)
    if not blk:
        print('no box', mid)
        continue
    for p in ('p/m-%d.html' % mid, 'p/box-%d.html' % mid):
        fp = os.path.join(ROOT, p)
        if not os.path.exists(fp):
            continue
        s = open(fp, encoding='utf8').read()
        if '<!--MVP-->' in s:
            s = re.sub(r'<!--MVP-->.*?<!--/MVP-->', lambda m: blk, s, flags=re.S)
        else:
            i = s.find('<h2>')
            s = s[:i] + blk + s[i:] if i > 0 else s + blk
        open(fp, 'w', encoding='utf8').write(s)
        print('mvp block', p)
