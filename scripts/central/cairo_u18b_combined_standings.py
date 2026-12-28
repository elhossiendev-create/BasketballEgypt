# -*- coding: utf-8 -*-
"""Cairo region U18 boys (tournament 9) — الترتيب النهائي بإجمالي الدورتين المجمعتين.

The Super League finals are played as two round-robin stages: «نهائيات دوري السوبر» (stage 252,
10–14 Dec 2026) and «الدورة المجمعة الثانية» (stage 314, 22–26 Dec 2026). Each stage page shows
only its own table, so a team that is third in the second stage can look third overall.

This builds the combined table from the finished matches of BOTH stages (points 2 for a win,
1 for a loss, walkover loss 0) and writes it as a marked block on the two stage pages and on the
tournament page, above the single-stage tables. Tie-break: points, then the head-to-head point
difference between the tied teams across the two stages, then the overall point difference —
the owner's rule (المواجهة المباشرة الأول ثم الفارق).

Owner correction 28 Dec 2026: the final order is الأهلي · الجزيرة · المصرية للاتصالات · الزهور;
الاتصالات فوق الزهور.

Idempotent: the block is wrapped in <!--comb-totals-start--> … <!--comb-totals-end--> and
replaced on every run.

Usage: cairo_u18b_combined_standings.py [ROOT]
"""
import collections
import html
import io
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
STAGES = (252, 314)
BANDS = [
    ('الترتيب من الأول إلى الرابع', 'الأول إلى الرابع', (280, 306)),
    ('الترتيب من الخامس إلى الثامن', 'الخامس إلى الثامن', (281, 307)),
]
AHlY_NOTE = ('سجل الأهلي في النهائيات: ٦ فوز من ٦ (شامل ماتش تحديد المراكز ٢٤ ديسمبر)')
START = '<!--comb-totals-start-->'
END = '<!--comb-totals-end-->'
E = html.escape
TD = '<td style="padding:6px;border-bottom:1px solid #ddd">%s</td>'
COLS = ('played', 'wins', 'losses', 'pf', 'pa', 'diff', 'pts')
HDR = ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط')


def band_table(db, groups):
    teams = [r[0] for r in db.execute(
        'select team_id from group_teams where group_id in (%s)' % ','.join('?' * len(groups)), groups)]
    teams = list(dict.fromkeys(teams))
    q = ','.join('?' * len(STAGES))
    calc = collections.defaultdict(lambda: collections.Counter())
    h2h = collections.defaultdict(int)
    for a, b, x, y, wo in db.execute(
            "select team_a_id, team_b_id, score_a, score_b, is_walkover from matches "
            "where stage_id in (%s) and status='finished' and score_a is not null "
            "and score_b is not null" % q, STAGES):
        if a not in teams or b not in teams:
            continue
        for t, f, ag in ((a, x, y), (b, y, x)):
            calc[t]['played'] += 1
            calc[t]['pf'] += f
            calc[t]['pa'] += ag
        h2h[(a, b)] += x - y
        h2h[(b, a)] += y - x
        if x == y:
            continue
        win, los = (a, b) if x > y else (b, a)
        calc[win]['wins'] += 1
        calc[win]['pts'] += 2
        calc[los]['losses'] += 1
        calc[los]['pts'] += 0 if wo else 1
    for t in calc:
        calc[t]['diff'] = calc[t]['pf'] - calc[t]['pa']
    rows = []
    for t in teams:
        v = calc.get(t)
        if not v or not v['played']:
            continue
        rows.append(dict(team_id=t, played=v['played'], wins=v['wins'], losses=v['losses'],
                         pf=v['pf'], pa=v['pa'], diff=v['diff'], pts=v['pts']))
    # points, then head-to-head among the teams level on points, then overall difference
    rows.sort(key=lambda r: (-r['pts'], -r['diff'], -r['pf']))
    out = []
    i = 0
    while i < len(rows):
        j = i
        while j < len(rows) and rows[j]['pts'] == rows[i]['pts']:
            j += 1
        tied = rows[i:j]
        if len(tied) > 1:
            tied.sort(key=lambda r: (-sum(h2h[(r['team_id'], o['team_id'])] for o in tied
                                          if o['team_id'] != r['team_id']),
                                     -r['diff'], -r['pf']))
        out += tied
        i = j
    names = {r[0]: r[1] for r in db.execute('select id, name_ar from teams')}
    for r in out:
        r['name'] = names.get(r['team_id'], '')
    return out


def fmt(col, r):
    v = r[col]
    if col == 'diff':
        return ('⁦+%d⁩' % v) if v > 0 else ('⁦%d⁩' % v)
    return str(v if v is not None else 0)


def render(rows):
    parts = ['<table class="stt" style="width:100%;border-collapse:collapse"><thead><tr>']
    parts += ['<th scope="col" style="padding:6px">%s</th>' % h for h in HDR]
    parts.append('</tr></thead><tbody>')
    for k, r in enumerate(rows, 1):
        nm = '<a href="t-tm-%05d.html">%s</a>' % (r['team_id'], E(r['name']))
        parts.append('<tr>' + TD % k + TD % nm + ''.join(TD % fmt(c, r) for c in COLS) + '</tr>')
    parts.append('</tbody></table>')
    return ''.join(parts)


def block(db, note=None):
    out = [START,
           '<h2 id="comb" style="font-size:22px;color:#1B2A41">الترتيب النهائي — إجمالي الدورتين المجمعتين</h2>',
           '<div class="nw"><p>مجموع نتائج الدورة المجمعة الأولى والدورة المجمعة التانية لنهائيات دوري '
           'السوبر، النقاط والفارق من كل مباريات الدورتين مع بعض. التعادل بيتحسب بالمواجهة المباشرة '
           'الأول ثم فارق النقاط.</p>']
    for title, short, groups in BANDS:
        out.append('<h3 style="color:#1B2A41;margin:14px 0 6px">المراكز %s</h3>' % short)
        out.append(render(band_table(db, groups)))
    if note:
        out.append('<p style="font-weight:700;color:#1B2A41">%s</p>' % E(note))
    out.append('</div>')
    out.append(END)
    return '\n'.join(out)


def put(path, anchor_re, text):
    if not os.path.exists(path):
        print('missing', path)
        return
    s = io.open(path, encoding='utf8').read()
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
    m = re.search(anchor_re, s)
    if not m:
        print('no anchor in', path)
        return
    s = s[:m.start()] + text + '\n' + s[m.start():]
    io.open(path, 'w', encoding='utf8').write(s)
    print('blocked ->', path)


def main():
    db = sqlite3.connect(DB)
    text = block(db)
    put(os.path.join(ROOT, 'p/st-314.html'), r'<h2 id="g\d+">', text)
    put(os.path.join(ROOT, 'p/st-252.html'), r'<h2 id="g\d+">', text)
    put(os.path.join(ROOT, 'p/c-u18-boys.html'),
        r'<h3[^>]*>\s*نهائيات دوري السوبر — الترتيب من الأول إلى الرابع', block(db, AHlY_NOTE))


if __name__ == '__main__':
    main()
