# -*- coding: utf-8 -*-
"""Builds data/euroleague-history.json from the fetched Wikipedia pages.
usage: euroleague_data.py ROOT"""
import json, os, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
SRC = {'finals': '/tmp/el_EuroLeague_Finals.txt', 'mvp': '/tmp/el_EuroLeague_MVP.txt',
       'ffmvp': '/tmp/el_EuroLeague_Final_Four_MVP.txt', 'league': '/tmp/el_EuroLeague.txt'}
T = {k: open(v, encoding='utf-8', errors='ignore').read() for k, v in SRC.items()}
IMG = re.compile(r'!\[([^\]]*)\]\([^)]*\)')


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def table_after(text, header_start):
    """Yield the data rows of the first markdown table whose header line contains header_start."""
    lines = text.split('\n')
    out, on = [], False
    for ln in lines:
        if not on:
            if ln.startswith('|') and header_start in ln:
                on = 'head'
            continue
        if ln.startswith('|'):
            if on == 'head':
                on = 'body'
                continue
            if re.match(r'^\|\s*-', ln):
                continue
            out.append(cells(ln))
        elif on == 'body' and out:
            break
    return out


def clean(s):
    s = IMG.sub('', s)
    s = re.sub(r'\[[^\]]*\]', '', s)          # footnote refs like [3]
    s = s.replace('†', '').replace('‡', '').replace('*', '').replace('–\u200e', '–')
    return re.sub(r'\s+', ' ', s).strip(' ,')


def country(s):
    m = IMG.search(s)
    return m.group(1).strip() if m else ''


def season(s):
    s = clean(s)
    s = re.sub(r'\s*Details$', '', s)
    return s.strip()


champions = []
for r in table_after(T['finals'], '| Season | Host city | Champion |'):
    if len(r) < 5:
        continue
    games = [clean(x) for x in r[4:] if clean(x) and clean(x) != '–']
    champions.append({'season': season(r[0]), 'host': clean(r[1]), 'champion': clean(r[2]),
                      'champion_country': country(r[2]), 'runner_up': clean(r[3]),
                      'runner_up_country': country(r[3]), 'score': ', '.join(games)})

mvp = []
for r in table_after(T['mvp'], '| Season | Player |'):
    if len(r) < 5:
        continue
    mvp.append({'season': season(r[0]), 'player': clean(r[1]), 'pos': clean(r[2]),
                'country': country(r[3]) or clean(r[3]), 'club': clean(r[4])})

ffmvp = []
for r in table_after(T['ffmvp'], '| Season | Final Four MVP |'):
    if len(r) < 3:
        continue
    ffmvp.append({'season': season(r[0]), 'player': clean(r[1]), 'club': clean(r[2])})

titles = []
for r in table_after(T['finals'], '| Rank | Club | Titles |'):
    if len(r) < 5:
        continue
    titles.append({'rank': clean(r[0]), 'club': clean(r[1]), 'titles': clean(r[2]),
                   'runner_up': clean(r[3]), 'years': clean(r[4])})

D = {'meta': {'sources': ['https://en.wikipedia.org/wiki/EuroLeague_Finals',
                          'https://en.wikipedia.org/wiki/EuroLeague_MVP',
                          'https://en.wikipedia.org/wiki/EuroLeague_Final_Four_MVP',
                          'https://en.wikipedia.org/wiki/EuroLeague'],
              'built': '2026-12-07'},
     'champions': champions, 'mvp': mvp, 'final_four_mvp': ffmvp, 'titles_by_club': titles}
json.dump(D, open(os.path.join(ROOT, 'data/euroleague-history.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('champions', len(champions), 'mvp', len(mvp), 'ffmvp', len(ffmvp), 'titles', len(titles))
print('first', champions[0]['season'], champions[0]['champion'], '| last', champions[-1]['season'], champions[-1]['champion'])
print('CLUBS:', sorted({c['champion'] for c in champions} | {c['runner_up'] for c in champions}))
print('MVP clubs:', sorted({m['club'] for m in mvp}))
print('FFMVP clubs:', sorted({m['club'] for m in ffmvp}))
