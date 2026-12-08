# -*- coding: utf-8 -*-
"""Push the round-12 Premier B (men) standings numbers into every page that prints them:
the English competition page and the 18 men's team pages (each carries its group table).

Numbers come from the two official tables the user sent (08/12/2026). Rows are matched by team
name, so the women's pages and anything else are left alone.

Usage: premb_r12_numbers_2026_12_08.py [ROOT]
"""
import re
import sys
import html

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')

G1 = {'العبور': (10, 7, 3, 707, 584, 17), 'اتحاد الشرطة': (10, 7, 3, 675, 587, 17),
      'مدينة نصر': (10, 7, 3, 677, 642, 17), 'الشمس': (9, 7, 2, 659, 549, 16),
      'الترسانة': (10, 5, 5, 610, 633, 15), 'سان مارك': (9, 5, 4, 585, 575, 14),
      '6 أكتوبر': (10, 3, 7, 569, 618, 13), 'الترام': (10, 2, 8, 585, 677, 12),
      'طنطا': (10, 1, 9, 512, 714, 11)}
G2 = {'مصر للتأمين': (11, 11, 0, 790, 576, 22), 'السكة الحديد': (11, 9, 2, 691, 634, 20),
      'راية': (11, 8, 3, 642, 562, 19), 'مصر للبترول': (11, 7, 4, 672, 641, 18),
      'جزيرة الورد': (11, 4, 7, 678, 690, 15), 'الداخلية': (10, 4, 6, 565, 608, 14),
      'الطيران': (10, 3, 7, 558, 588, 13), 'بنها': (10, 2, 8, 632, 727, 12),
      'الكهرباء': (11, 0, 11, 563, 765, 11)}
EN2AR = {'El Obour': 'العبور', 'Ittihad El Shorta': 'اتحاد الشرطة', 'Nasr City': 'مدينة نصر',
         'El Shams': 'الشمس', 'El Tersana': 'الترسانة', 'San Marc': 'سان مارك',
         '6th of October': '6 أكتوبر', 'El Tram': 'الترام', 'Tanta': 'طنطا',
         'Misr Lel Tameen': 'مصر للتأمين', 'El Sekka El Hadid': 'السكة الحديد', 'Raya': 'راية',
         'Misr Lel Betrol': 'مصر للبترول', 'Gezirat El Ward': 'جزيرة الورد',
         'El Dakhleya': 'الداخلية', 'El Tayaran': 'الطيران', 'Banha': 'بنها',
         'El Kahraba': 'الكهرباء', 'Banha': 'بنها', 'Benha': 'بنها', 'Saint Mark': 'سان مارك',
         'Gezirat El Ward U14 Girls': 'جزيرة الورد', 'Gezirat El Ward': 'جزيرة الورد'}
TEAM_PAGES = ['t-sr-premier-b-6th-of-october', 't-sr-premier-b-banha', 't-sr-premier-b-el-dakhleya',
              't-sr-premier-b-el-kahraba', 't-sr-premier-b-el-obour',
              't-sr-premier-b-el-sekka-el-hadid-el-sekka-el-hadid', 't-sr-premier-b-el-shams',
              't-sr-premier-b-el-tayaran', 't-sr-premier-b-el-tersana', 't-sr-premier-b-el-tram',
              't-sr-premier-b-gezirat-el-ward', 't-sr-premier-b-ittihad-el-shorta',
              't-sr-premier-b-misr-lel-betrol', 't-sr-premier-b-misr-lel-tameen',
              't-sr-premier-b-nasr-city', 't-sr-premier-b-raya', 't-sr-premier-b-san-marc',
              't-sr-premier-b-tanta']


def diff_txt(d):
    return ('%d' % d) if d >= 0 else ('\u200e-%d\u200e' % abs(d))


def fix_row(row, data):
    """row: one <tr>...</tr> of a standings table. Returns (new_row, changed)."""
    ms = list(re.finditer(r'<td[^>]*>.*?</td>', row, re.S))
    if len(ms) < 9:
        return row, False
    nm = html.unescape(re.sub(r'<[^>]+>', '', ms[1].group(0))).strip()
    key = EN2AR.get(nm, nm)
    d = data.get(key)
    if not d:
        return row, False
    p, w, l, f, a, pt = d
    vals = [str(p), str(w), str(l), str(f), str(a), diff_txt(f - a), '<b>%d</b>' % pt]
    out, last = [], 0
    for k, m in enumerate(ms):
        out.append(row[last:m.start()])
        if 2 <= k <= 8:
            g = re.match(r'(<td[^>]*>)(.*)(</td>)$', m.group(0), re.S)
            out.append(g.group(1) + vals[k - 2] + g.group(3))
        else:
            out.append(m.group(0))
        last = m.end()
    out.append(row[last:])
    new_row = ''.join(out)
    return new_row, new_row != row


def process(path, data):
    s = open(path, encoding='utf-8').read()
    total = 0
    for t in re.finditer(r'<table.*?</table>', s, re.S):
        tab = t.group(0)
        if 'الفريق' not in tab and 'Team' not in tab:
            continue
        # only tables that are really this league: at least 5 of its team names in the table
        hit = 0
        for r in re.findall(r'<tr>.*?</tr>', tab, re.S):
            cells = re.findall(r'<td[^>]*>.*?</td>', r, re.S)
            if len(cells) >= 9:
                nm = html.unescape(re.sub(r'<[^>]+>', '', cells[1])).strip()
                if EN2AR.get(nm, nm) in data:
                    hit += 1
        if hit < 5:
            continue
        new_tab = tab
        ch = 0
        for r in re.findall(r'<tr>.*?</tr>', tab, re.S):
            if '<td' not in r:
                continue
            nr, changed = fix_row(r, data)
            if changed:
                new_tab = new_tab.replace(r, nr, 1)
                ch += 1
        if ch:
            s = s.replace(tab, new_tab, 1)
            total += ch
    s = re.sub(r'الأرقام حتى \d\d-\d\d-\d{4}', 'الأرقام حتى 08-12-2026', s)
    if total:
        open(path, 'w', encoding='utf-8').write(s)
    return total


both = dict(G1)
both.update(G2)
n = process(ROOT + '/p/c-premier-b-men.html', both)
print('AR competition page rows changed:', n)
n = process(ROOT + '/en/p/c-premier-b-men.html', both)
print('EN competition page rows changed:', n)
for extra in ('/p/standings.html', '/en/p/en-standings.html'):
    try:
        n = process(ROOT + extra, both)
        print(extra, n)
    except FileNotFoundError:
        print('missing', extra)
for t in TEAM_PAGES:
    p = ROOT + '/p/' + t + '.html'
    try:
        n = process(p, both)
    except FileNotFoundError:
        print('missing', t)
        continue
    print(t, n)
