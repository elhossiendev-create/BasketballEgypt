#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One source of truth for the الدرجة الأولى سيدات 2026/2027 group standings.

Data lives in fdw_women_2026_standings.json (transcribed from the EBF published
group cards). This script writes it where it belongs:

  p/c-first-women.html  -> canonical page: the six group tables are rendered here
  p/standings.html      -> no tables: one short block linking to the canonical page

Team links are harvested from the page itself (t-sr-first-women-*.html); a team
with no page on the site stays plain text (never a guessed link).

Run:  python3 scripts/central/fdw_women_standings_update.py [--check]
"""
import json
import os
import re
import sys
import html as H

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'fdw_women_2026_standings.json')
CANON = 'p/c-first-women.html'
INDEX = 'p/standings.html'
TD = '<td style="border:1px solid #bbb;padding:3px">%s</td>'
NOTE_MARK = '<!--FDW-G6-NOTE-->'
LINK_MARK = '<!--FDW-LINK-BLOCK-->'
H3_ANY = re.compile(r'<h3>الدرجة الأولى سيدات — المجموعة [^<]*</h3>')
TABLE_DIV = re.compile(r'<div class="tw"><table[^>]*><thead>.*?</thead><tbody>.*?</tbody></table></div>', re.S)


def load():
    with open(DATA, encoding='utf-8') as f:
        return json.load(f)


def link_map(s):
    m = {}
    for a in re.finditer(r'<a[^>]*href="([^"]*t-sr-first-women[^"]*)"[^>]*>(.*?)</a>', s, flags=re.S):
        name = H.unescape(re.sub(r'<[^>]+>', '', a.group(2))).strip()
        m.setdefault(name, a.group(1))
    return m


def fmt_diff(v):
    # LRM on both sides so RTL does not flip the sign to the far side of the number
    return ('\u200e+%d\u200e' % v) if v > 0 else ('\u200e%d\u200e' % v)


def tbody(rows, links):
    out = ['<tbody>']
    for i, r in enumerate(rows, 1):
        name, p, w, l, pf, pa, diff, pts = r
        href = links.get(name)
        cell = ('<a class="tl" href="%s">%s</a>' % (href, name)) if href else name
        out.append('<tr>' + TD % i + TD % cell + ''.join(TD % v for v in
                   (p, w, l, pf, pa, fmt_diff(diff), pts)) + '</tr>')
    out.append('</tbody>')
    return ''.join(out)


def write_tables(s, data, links):
    changes = []
    for g in data['groups']:
        n = g['n']
        m = re.search(r'<h3>الدرجة الأولى سيدات — المجموعة ' + n + r' \(([^)]*)\)</h3>', s)
        if not m:
            changes.append('MISSING heading: group ' + n)
            continue
        new_h3 = '<h3>الدرجة الأولى سيدات — المجموعة %s (آخر تحديث: %s)</h3>' % (n, data['updated_label'])
        tm = TABLE_DIV.search(s, m.end())
        if not tm:
            changes.append('MISSING table after heading: group ' + n)
            continue
        body_new = tbody(g['rows'], links)
        block_new = re.sub(r'<tbody>.*?</tbody>', lambda _: body_new, tm.group(0), flags=re.S)
        gap = s[m.end():tm.start()]
        if g.get('played_note'):
            gap = re.sub(r'<p>عدد المباريات غير متساوٍ[^<]*</p>',
                         '<p>' + g['played_note'] + '</p>', gap)
        s = s[:m.start()] + new_h3 + gap + block_new + s[tm.end():]
        changes.append('group %s: %d rows' % (n, len(g['rows'])))
        if g.get('note'):
            note = (NOTE_MARK + '<p style="background:#FFF4E8;border:1px solid #E8590C;'
                    'border-radius:8px;padding:8px 10px;line-height:1.9;font-size:14px">'
                    'ملاحظة: ' + g['note'] + '</p>')
            pos = s.find(block_new, m.start()) + len(block_new)
            after = s[pos:]
            if after.lstrip().startswith(NOTE_MARK):
                s = s[:pos] + note + after[after.index('</p>') + 4:]
            else:
                s = s[:pos] + note + s[pos:]
    return s, changes


def link_block(data):
    return (LINK_MARK +
            '<h3>الدرجة الأولى سيدات — المجموعات الست</h3>'
            '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:8px;'
            'padding:10px 12px;line-height:1.9;font-size:14px">'
            'جداول المجموعات الست (34 فريقاً) ونتائجها في صفحة واحدة: '
            '<a href="c-first-women.html"><b>الدرجة الأولى سيدات 2026/2027 — النتائج والترتيب</b></a>'
            '<br><small>آخر تحديث للجداول: ' + data['updated_label'] + '.</small></p>')


def collapse_tables(s, data):
    """standings.html: drop the six duplicated tables, leave one link block."""
    if LINK_MARK in s:
        return s, ['already collapsed']
    m = H3_ANY.search(s)
    if not m:
        return s, ['no women group headings found']
    last = None
    for last in H3_ANY.finditer(s):
        pass
    tm = TABLE_DIV.search(s, last.end())
    if not tm:
        return s, ['no table after last heading']
    end = tm.end()
    tail = s[end:]
    stripped = tail.lstrip()
    if stripped.startswith(NOTE_MARK):
        end = end + (len(tail) - len(stripped)) + stripped.index('</p>') + 4
    removed = end - m.start()
    return s[:m.start()] + link_block(data) + s[end:], ['collapsed %d bytes of tables into one link block' % removed]


def main():
    check = '--check' in sys.argv
    data = load()
    rc = 0
    for rel, mode in ((CANON, 'tables'), (INDEX, 'link')):
        path = os.path.join(ROOT, rel)
        with open(path, encoding='utf-8') as f:
            s = f.read()
        if mode == 'tables':
            links = link_map(s)
            missing = sorted({r[0] for g in data['groups'] for r in g['rows']} - set(links))
            s2, changes = write_tables(s, data, links)
        else:
            missing = []
            s2, changes = collapse_tables(s, data)
        print('== %s' % rel)
        for c in changes:
            print('  ', c)
        if missing:
            print('   plain text (no team page): ' + '، '.join(missing))
        if any(c.startswith('MISSING') or c.startswith('no ') for c in changes):
            rc = 1
        if s2 == s:
            print('   no change')
        elif not check:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(s2)
            print('   written, %d -> %d bytes' % (len(s), len(s2)))
        else:
            print('   would change, %d -> %d bytes' % (len(s), len(s2)))
    sys.exit(rc)


if __name__ == '__main__':
    main()
