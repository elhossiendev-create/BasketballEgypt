#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Season-stats tables: efficiency per game (EF ÷ games) leads, the season total EF stays beside it.

Owner (25 Dec 2026, via Main): «مستحيل كفاءة ٨٢» — the total was read as a per-game number, so the
per-game figure becomes the headline column and each team's table is sorted by it, with the total
kept as a secondary column. Idempotent: a table that already carries the per-game column is skipped.

Usage: stats_ef_per_game.py ROOT PAGE [PAGE...] [--apply]
"""
import os
import re
import sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
PAGES = [a for a in sys.argv[1:] if not a.startswith('/') and not a.startswith('--')]

MIN_GP = 5
TR = re.compile(r'<tr>.*?</tr>', re.S)
EF_CELL = re.compile(r'<td class="ef">([^<]*)</td>')
TDS = re.compile(r'<td[^>]*>(.*?)</td>', re.S)


def txt(t):
    return re.sub(r'<[^>]+>', '', t).strip()


def fix_tbody(body, ar):
    rows = TR.findall(body)
    parsed = []
    for r in rows:
        cells = TDS.findall(r)
        if len(cells) < 13:
            return body, 0
        gp = txt(cells[3])
        m = EF_CELL.search(r)
        ef_raw = txt(m.group(1)) if m else txt(cells[12])
        try:
            gp_i, ef_i = int(gp), int(float(ef_raw))
        except ValueError:
            return body, 0
        parsed.append([ef_i / gp_i if gp_i else 0.0, gp_i, ef_i, r])
    if not parsed:
        return body, 0
    qual = sorted([x for x in parsed if x[1] >= MIN_GP], key=lambda x: -x[0])
    rest = sorted([x for x in parsed if x[1] < MIN_GP], key=lambda x: -x[0])
    out = []
    for i, (efg, gp_i, ef_i, r) in enumerate(qual, 1):
        r2 = EF_CELL.sub('<td class="efg">%.1f</td><td class="ef">%d</td>' % (efg, ef_i), r, count=1)
        r2 = re.sub(r'<td class="rk">\d+</td>', '<td class="rk">%d</td>' % i, r2)
        out.append(r2)
    if rest:
        span = len(TDS.findall(qual[0][3])) + 1 if qual else 15
        out.append('<tr><td colspan="%d" style="background:#EEF3FA;font-size:12px;color:#5b6b82">'
                   '%s</td></tr>' % (span, 'أقل من %d مباريات — مش داخلة في الترتيب' % MIN_GP
                                     if ar else 'Fewer than %d games — not ranked' % MIN_GP))
        for efg, gp_i, ef_i, r in rest:
            r2 = EF_CELL.sub('<td class="efg">%.1f</td><td class="ef">%d</td>' % (efg, ef_i), r, count=1)
            r2 = re.sub(r'<td class="rk">\d+</td>', '<td class="rk">—</td>', r2)
            out.append(r2)
    return ''.join(out), len(out)


def transform(html, ar):
    if 'EF/ماتش' in html or 'EF/game' in html:
        return html, 0
    label = 'كفاءة/ماتش' if ar else 'EF/game'
    html = re.sub(r'<th([^>]*)>EF</th>',
                  lambda m: '<th%s>%s</th><th%s>EF</th>' % (m.group(1), label, m.group(1)), html)
    total = 0

    def rep(m):
        nonlocal total
        body, n = fix_tbody(m.group(1), ar)
        total += n
        return '<tbody>' + body + '</tbody>'

    html = re.sub(r'<tbody>(.*?)</tbody>', rep, html, flags=re.S)
    html = html.replace('مرتّبة بالكفاءة (EF) داخل فريقها',
                        'مرتّبة بالكفاءة لكل مباراة (EF ÷ عدد المباريات) داخل فريقها')
    html = html.replace('sorted by efficiency (EF) within each team',
                        'sorted by efficiency per game (EF ÷ games) within each team')
    return html, total


def main():
    changed = 0
    for rel in PAGES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('MISSING', rel)
            continue
        s = open(p, encoding='utf-8').read()
        out, n = transform(s, not rel.startswith('en/'))
        if n:
            changed += 1
            if APPLY:
                open(p, 'w', encoding='utf-8').write(out)
            print('FIXED', rel, n, 'rows')
        else:
            print('SKIP ', rel)
    print('pages changed', changed)


if __name__ == '__main__':
    main()
