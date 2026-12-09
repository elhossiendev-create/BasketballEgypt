# -*- coding: utf-8 -*-
"""Premier B men 2026/2027, round 12 (Tuesday 08/12/2026), from the three official tables the user
sent: group 2 results + group 2 standings + group 1 standings.

This league's page is a static legacy page (no rows in the central DB), so the page is edited
in place: both standings tables, the "numbers up to" line, and the round-12 match cards.

Group 1: the four round-12 matches were postponed to Tuesday 15 December 2026 (bad weather) and are
shown as postponed, not played.

The only number not printed on any poster is the الطيران 66 - 56 الكهرباء result: the group-2 table
forces it (الطيران +137/+130 over two games, الكهرباء +117/+148, and today's other games account for
the rest), and the page already carried that fixture as unplayed.

Usage: premb_r12_2026_12_08.py [ROOT]
"""
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGE = ROOT + '/p/c-premier-b-men.html'
S = 'border:1px solid #bbb;padding:3px'

# (rank, team, played, won, lost, scored, conceded, points) — exactly as printed on the two tables
G1 = [(1, 'العبور', 10, 7, 3, 707, 584, 17),
      (2, 'اتحاد الشرطة', 10, 7, 3, 675, 587, 17),
      (3, 'مدينة نصر', 10, 7, 3, 677, 642, 17),
      (4, 'الشمس', 9, 7, 2, 659, 549, 16),
      (5, 'الترسانة', 10, 5, 5, 610, 633, 15),
      (6, 'سان مارك', 9, 5, 4, 585, 575, 14),
      (7, '6 أكتوبر', 10, 3, 7, 569, 618, 13),
      (8, 'الترام', 10, 2, 8, 585, 677, 12),
      (9, 'طنطا', 10, 1, 9, 512, 714, 11)]
G2 = [(1, 'مصر للتأمين', 11, 11, 0, 790, 576, 22),
      (2, 'السكة الحديد', 11, 9, 2, 691, 634, 20),
      (3, 'راية', 11, 8, 3, 642, 562, 19),
      (4, 'مصر للبترول', 11, 7, 4, 672, 641, 18),
      (5, 'جزيرة الورد', 11, 4, 7, 678, 690, 15),
      (6, 'الداخلية', 10, 4, 6, 565, 608, 14),
      (7, 'الطيران', 10, 3, 7, 558, 588, 13),
      (8, 'بنها', 10, 2, 8, 632, 727, 12),
      (9, 'الكهرباء', 11, 0, 11, 563, 765, 11)]

RES = [('بنها', 74, 'الطيران', 71), ('مصر للبترول', 82, 'الكهرباء', 61),
       ('جزيرة الورد', 55, 'مصر للتأمين', 75), ('راية', 72, 'السكة الحديد', 69)]
POST = [('سان مارك', 'الشمس'), ('الترام', 'اتحاد الشرطة'),
        ('الترسانة', 'مدينة نصر'), ('6 أكتوبر', 'العبور')]

s = open(PAGE, encoding='utf-8').read()

# team name -> existing team page link
LINKS = dict((m.group(2).strip(), m.group(1))
             for m in re.finditer(r'<a class="tl" href="([^"]+)">([^<]+)</a>', s))


def name_html(nm):
    if nm in LINKS:
        return '<a class="tl" href="%s">%s</a>' % (LINKS[nm], nm)
    return nm


def rows_html(rows):
    out = ''
    for rk, nm, p, w, l, f, a, pt in rows:
        d = f - a
        dtxt = ('%d' % d) if d >= 0 else ('\u200e-%d\u200e' % abs(d))
        cells = [rk, name_html(nm), p, w, l, f, a, dtxt, '<b>%d</b>' % pt]
        out += '<tr>' + ''.join('<td style="%s">%s</td>' % (S, c) for c in cells) + '</tr>'
    return out


# ---- standings: first tbody = group 1, second = group 2
i1 = s.find('الممتاز (ب) رجال — المجموعة الأولى')
i2 = s.find('الممتاز (ب) رجال — المجموعة الثانية')
assert 0 < i1 < i2, (i1, i2)


def replace_tbody(text, start, rows):
    m = re.search(r'<tbody>(.*?)</tbody>', text[start:], re.S)
    a0, a1 = start + m.start(1), start + m.end(1)
    return text[:a0] + rows_html(rows) + text[a1:]


s = replace_tbody(s, i2, G2)
s = replace_tbody(s, i1, G1)

# ---- "numbers up to" line
s = re.sub(r'الأرقام حتى \d\d-\d\d-\d{4} \(بعد الجولة الثانية إياب\)',
           'الأرقام حتى 08-12-2026 (بعد الجولة الثانية إياب)', s)

# ---- postponed note under the matches heading
note = ('<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;'
        'margin:10px 0"><b>الجولة 12 (الثلاثاء 8 ديسمبر 2026):</b> مباريات المجموعة الأولى الأربع '
        '(45-48) اتأجلت للثلاثاء 15 ديسمبر 2026 بسبب سوء الأحوال الجوية، ومباريات المجموعة الثانية '
        'الأربع اتلعبت في نفس اليوم.</p>')
if 'الجولة 12 (الثلاثاء 8 ديسمبر 2026)' not in s:
    m = re.search(r'(<h2[^>]*>مباريات الممتاز \(ب\) رجال</h2>)', s)
    assert m, 'matches heading not found'
    s = s[:m.end()] + note + s[m.end():]

# ---- the الطيران × الكهرباء fixture that the table proves was played
old_ty = re.search(r'<div class="mc" data-mu="m-4618\.html">.*?(?=<p style="margin:14px 0">)', s, re.S)
if old_ty:
    new_ty = ('<div class="mc done" data-mu="m-4618.html"><small>'
              '<a href="m-4618.html">دوري الممتاز ب رجال | الجمعة 4 ديسمبر 2026</a></small>'
              '<div class="vs">%s <span class="sc" dir="ltr">66 - 56</span> %s</div>'
              '<small><span class="fin">انتهت</span> | 📍 يُعلن لاحقاً</small></div>'
              % (name_html('الطيران'), name_html('الكهرباء')))
    s = s[:old_ty.start()] + new_ty + s[old_ty.end():]
    print('turned m-4618 into a finished 66-56 card')

# ---- new round-12 cards
cards = []
for a, sa, b, sb in RES:
    cards.append('<div class="mc done"><small>دوري الممتاز ب رجال | الثلاثاء 8 ديسمبر 2026</small>'
                 '<div class="vs">%s <span class="sc" dir="ltr">%d - %d</span> %s</div>'
                 '<small><span class="fin">انتهت</span> | 📍 يُعلن لاحقاً</small></div>'
                 % (name_html(a), sa, sb, name_html(b)))
for a, b in POST:
    cards.append('<div class="mc"><small>دوري الممتاز ب رجال | الثلاثاء 8 ديسمبر 2026</small>'
                 '<div class="vs">%s × %s</div>'
                 '<small><span class="pst">مؤجلة إلى الثلاثاء 15 ديسمبر 2026</span> | 📍 يُعلن لاحقاً</small></div>'
                 % (name_html(a), name_html(b)))
anchor = '<p style="margin:14px 0"><a href="results.html">كل النتائج</a>'
if 'مؤجلة إلى الثلاثاء 15 ديسمبر 2026' not in s:
    k = s.find(anchor)
    assert k > 0, 'results footer not found'
    s = s[:k] + ''.join(cards) + s[k:]
    print('added %d round-12 cards' % len(cards))

open(PAGE, 'w', encoding='utf-8').write(s)
print('page written', len(s))
