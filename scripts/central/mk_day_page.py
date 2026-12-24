# -*- coding: utf-8 -*-
"""Create a missing day page p/day-YYYY-MM-DD.html and keep the prev/next links of its
neighbours right.

Clones the shell of the nearest existing day page, swaps the date, then hands the page to
day_pages.py so the cards and the visible count come from the database.
Usage: mk_day_page.py ROOT 2026-12-24 [2026-12-25 ...]
"""
import os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day_pages as D
import match_page_extras as M

ROOT = '/tmp/gm'
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس',
             'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_date(day):
    y, m, d = [int(x) for x in day.split('-')]
    return '%d %s %d' % (d, AR_MONTHS[m - 1], y)


def existing():
    p = os.path.join(ROOT, 'p')
    out = []
    for f in os.listdir(p):
        m = re.match(r'day-(\d{4}-\d{2}-\d{2})\.html$', f)
        if m:
            out.append(m.group(1))
    return sorted(out)


def nav_par(prev, nxt):
    bits = []
    if prev:
        bits.append('<a href="day-%s.html">اليوم السابق: %s</a>' % (prev, ar_date(prev)))
    if nxt:
        bits.append('<a href="day-%s.html">اليوم التالي: %s</a>' % (nxt, ar_date(nxt)))
    return '<p style="margin:14px 0">%s</p>' % ' · '.join(bits)


def set_nav(day, prev, nxt):
    p = os.path.join(ROOT, 'p', 'day-%s.html' % day)
    s = open(p, encoding='utf-8').read()
    j = s.find('اليوم السابق')
    if j < 0:
        j = s.find('اليوم التالي')
    if j < 0:
        return 'day-%s: no nav paragraph' % day
    k = s.rfind('<p', 0, j)
    e = s.find('</p>', j)
    if k < 0 or e < 0:
        return 'day-%s: nav paragraph malformed' % day
    s2 = s[:k] + nav_par(prev, nxt) + s[e + 4:]
    if s2 != s:
        open(p, 'w', encoding='utf-8').write(s2)
    return 'day-%s: nav %s / %s' % (day, prev or '-', nxt or '-')


def sync_meta(day):
    p = os.path.join(ROOT, 'p', 'day-%s.html' % day)
    s = open(p, encoding='utf-8').read()
    db2 = sqlite3.connect(M.DB)
    db2.row_factory = sqlite3.Row
    n = len(D.cards_for(db2, day))
    s2 = re.sub(r'\d+ مباراة بمواعيدها', '%d مباراة بمواعيدها' % n, s)
    if s2 != s:
        open(p, 'w', encoding='utf-8').write(s2)
    return 'day-%s: meta count %d' % (day, n)


def create(day):
    p = os.path.join(ROOT, 'p', 'day-%s.html' % day)
    have = existing()
    if not have:
        return 'day-%s: no template page' % day
    if os.path.exists(p):
        return 'day-%s: already exists' % day
    tpl = min(have, key=lambda d: abs(int(d.replace('-', '')) - int(day.replace('-', ''))))
    s = open(os.path.join(ROOT, 'p', 'day-%s.html' % tpl), encoding='utf-8').read()
    s = s.replace('day-%s.html' % tpl, 'day-%s.html' % day)
    s = s.replace(ar_date(tpl), ar_date(day))
    # drop the template's cards so day_pages.py fills the real ones
    i = s.find('<div class="mc')
    j = s.find('اليوم السابق')
    k = s.rfind('<p', 0, j) if j > 0 else -1
    if i < 0 or k < 0 or k < i:
        return 'day-%s: template card block not found' % day
    stub = ('<div class="mc" data-mu="m-0.html"><small><a href="m-0.html">—</a></small>'
            '<div class="vs">— <span class="vsm">×</span> —</div><small>—</small></div>')
    s = s[:i] + stub + s[k:]
    open(p, 'w', encoding='utf-8').write(s)
    return 'day-%s: created from day-%s' % (day, tpl)


def main():
    global ROOT
    a = sys.argv[1:]
    if a and not a[0].startswith('-'):
        ROOT = a.pop(0).rstrip('/')
    M.ROOT = ROOT
    D.ROOT = ROOT
    db = sqlite3.connect(M.DB)
    db.row_factory = sqlite3.Row
    for day in [x for x in a if not x.startswith('-')]:
        print(create(day))
        print(D.one(db, day, False))
        sync_meta(day)
        days = existing()
        i = days.index(day)
        prev = days[i - 1] if i > 0 else None
        nxt = days[i + 1] if i + 1 < len(days) else None
        print(set_nav(day, prev, nxt))
        if prev:
            print(set_nav(prev, days[i - 2] if i >= 2 else None, day))
        if nxt:
            print(set_nav(nxt, day, days[i + 2] if i + 2 < len(days) else None))
    return 0


if __name__ == '__main__':
    sys.exit(main())
