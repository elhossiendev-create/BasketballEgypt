# -*- coding: utf-8 -*-
"""Last column «الترتيب» (Rank) on a player stats table: each player's place by efficiency (EF).

Owner request via Main, 22 Dec 2026 (Telegram): «زود في جدول الاحصائيات عمود في اخر الجدول
بترتيب اللاعبات وفقا للكفاءة» — 1 for the highest EF, then down. Main confirmed the same day
that the match box-score tables get it too (Arabic and English pages).

Scope: every page under p/, en/p/, alex-en/p/ whose box-score table has an EF header cell. The
rank is computed inside each table (a match box score ranks that match's players), from the EF
values already printed on the page — nothing new is calculated, no name is added, and the team
totals row is left with a dash. Western digits, the table's own markup, idempotent (a table that
already ends with the rank column is left alone).

Usage: stats_rank_column.py [ROOT] [--apply]
"""
import glob, io, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm')
APPLY = '--apply' in sys.argv

TABLE = re.compile(r'<table.*?</table>', re.S)
THEAD = re.compile(r'<thead>.*?</thead>', re.S)
TROW = re.compile(r'<tr[^>]*>.*?</tr>', re.S)
CELL = re.compile(r'<t[dh]([^>]*)>(.*?)</t[dh]>', re.S)
LABEL = {'ar': 'الترتيب', 'en': 'Rank'}
TOTALS = ('الفريق', 'Team', 'المجموع', 'Total', 'الإجمالي')


def text(x):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', x)).strip()


def fix_table(tbl, lang):
    head_m = THEAD.search(tbl)
    if not head_m:
        return tbl, 'no thead'
    head = head_m.group(0)
    hcells = CELL.findall(head)
    labels = [text(c[1]) for c in hcells]
    if 'EF' not in labels:
        return tbl, 'no EF column'
    if labels and labels[-1] == LABEL[lang]:
        return tbl, 'already ranked'
    ef_i = labels.index('EF')
    body_start = head_m.end()
    body_end = tbl.lower().rfind('</table>')
    body = tbl[body_start:body_end]
    rows = list(TROW.finditer(body))
    parsed = []
    for m in rows:
        cells = CELL.findall(m.group(0))
        if len(cells) <= ef_i:
            parsed.append((m, None))
            continue
        vals = [text(c[1]) for c in cells]
        if vals[0] == '' and len(vals) > 1 and vals[1] in TOTALS:
            parsed.append((m, None))          # the team totals row is not a player
            continue
        try:
            ef = int(vals[ef_i])
        except ValueError:
            parsed.append((m, None))
            continue
        parsed.append((m, ef))
    players = [(m, ef) for m, ef in parsed if ef is not None]
    if not players:
        return tbl, 'no EF values'
    order = sorted(range(len(players)), key=lambda i: -players[i][1])
    rank = {}
    for place, i in enumerate(order, 1):
        rank[i] = place
    # rebuild the body row by row, appending the rank cell
    pi = 0
    out, last = [], 0
    for m, ef in parsed:
        out.append(body[last:m.start()])
        row = m.group(0)
        if ef is None:
            cell = '<td>-</td>'
        else:
            cell = '<td>%d</td>' % rank[pi]
            pi += 1
        out.append(row[:row.rfind('</tr>')] + cell + '</tr>')
        last = m.end()
    out.append(body[last:])
    new_body = ''.join(out)
    new_head = head[:head.rfind('</tr>')] + '<th>%s</th>' % LABEL[lang] + '</tr></thead>'
    new_tbl = tbl[:head_m.start()] + new_head + new_body + tbl[body_end:]
    return new_tbl, ('changed' if new_tbl != tbl else 'unchanged')


def main():
    pages = []
    for pat in ('p/m-*.html', 'en/p/m-*.html', 'alex-en/p/m-*.html'):
        pages += sorted(glob.glob(os.path.join(ROOT, pat)))
    changed_pages = changed_tables = 0
    for p in pages:
        s = io.open(p, encoding='utf8', errors='ignore').read()
        if '>EF<' not in s:
            continue
        lang = 'ar' if os.path.relpath(p, ROOT).startswith('p/') else 'en'
        orig = s
        out, last = [], 0
        for m in TABLE.finditer(s):
            new, why = fix_table(m.group(0), lang)
            if why == 'changed':
                out.append(s[last:m.start()])
                out.append(new)
                last = m.end()
                changed_tables += 1
        out.append(s[last:])
        s = ''.join(out)
        if s != orig:
            changed_pages += 1
            print('  page %s' % os.path.relpath(p, ROOT))
            if APPLY:
                io.open(p, 'w', encoding='utf8').write(s)
    print('stats_rank_column: %d pages, %d tables %s'
          % (changed_pages, changed_tables, '' if APPLY else '(dry)'))


if __name__ == '__main__':
    main()
