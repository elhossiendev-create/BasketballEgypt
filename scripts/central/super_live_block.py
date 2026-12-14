#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Live score block (<!--LQ-->..<!--/LQ-->) on the Super Cup match page p/m-2907.html.

Source of truth: box_team_stats q1..q4 for match 2907. Renders every completed quarter,
the running total after each completed half/quarter, the leader marked green with a tick,
and a one-line note. Idempotent: nothing happens while no quarter is stored.
Usage: super_live_block.py [ROOT]
"""
import sqlite3, re, sys

MID = 2907
R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
db = sqlite3.connect('/tmp/central/multi_v3.db')
row = db.execute("select team_a_id,team_b_id from matches where id=%d" % MID).fetchone()
if not row:
    sys.exit()
ta, tb = row
names = dict(db.execute("select id,name_ar from teams where id in (?,?)", (ta, tb)))
qs = {}
for tid, q1, q2, q3, q4 in db.execute("select team_id,q1,q2,q3,q4 from box_team_stats where match_id=%d" % MID):
    qs[tid] = [q1, q2, q3, q4]
if ta not in qs or tb not in qs:
    sys.exit()
done = 0
for k in range(4):
    if qs[ta][k] is not None and qs[tb][k] is not None:
        done = k + 1
if not done:
    sys.exit()

A = sum(qs[ta][:done]); B = sum(qs[tb][:done])
GREEN = '#0B7A3B'
QLBL = {1: 'الربع الأول', 2: 'الشوط الأول', 3: 'الربع الثالث', 4: 'المباراة'}
HEAD = {1: 'نهاية الربع الأول', 2: 'نهاية الشوط الأول', 3: 'نهاية الربع الثالث', 4: 'انتهت المباراة'}
QT = {1: 'الأول', 2: 'الثاني', 3: 'الثالث', 4: 'الرابع'}
na, nb = names.get(ta, 'الأهلي'), names.get(tb, 'الزمالك')


def cell(v, lead):
    if lead:
        return '<td style="padding:6px;text-align:center;font-weight:800;color:%s">%d</td>' % (GREEN, v)
    return '<td style="padding:6px;text-align:center">%d</td>' % v


rows = []
for k in range(done):
    a, b = qs[ta][k], qs[tb][k]
    rows.append('<tr><td style="padding:6px;text-align:right">%s</td>%s%s</tr>'
                % (QT[k + 1], cell(a, a > b), cell(b, b > a)))
    if k + 1 in (2, 3, 4):
        sa = sum(qs[ta][:k + 1]); sb = sum(qs[tb][:k + 1])
        rows.append('<tr><td style="padding:6px;text-align:right;font-weight:800">%s</td>'
                    '<td style="padding:6px;text-align:center;font-weight:800">%d</td>'
                    '<td style="padding:6px;text-align:center;font-weight:800%s">%d</td></tr>'
                    % (QLBL[k + 1], sa, ';color:' + GREEN if sb > sa else '', sb))

if A > B:
    score = '%s <b style="color:%s">%d</b> <span style="color:%s;font-weight:900">✓</span> مقابل %d %s' % (
        na, GREEN, A, GREEN, B, nb)
    gap = '%s متقدم بفارق %d نقطة' % (na, A - B)
elif B > A:
    score = '%s %d مقابل <b style="color:%s">%d</b> %s <span style="color:%s;font-weight:900">✓</span>' % (
        na, A, GREEN, B, nb, GREEN)
    gap = '%s متقدم بفارق %d نقطة' % (nb, B - A)
else:
    score = '%s %d مقابل %d %s' % (na, A, B, nb)
    gap = 'النتيجة متعادلة'

head = ('انتهت المباراة' if done == 4 else 'مباشر — ' + HEAD[done])
if done == 4:
    winner = na if A > B else nb
    note = '%s بطل كأس السوبر المصري لكرة السلة (رجال) موسم 2026/2027 — النتيجة النهائية.' % winner
else:
    note = '%s في %s. متابعة لحظية من صاحب الموقع، 14 ديسمبر 2026 — النتيجة النهائية لسه ما وصلتش.' % (gap, HEAD[done])

block = ('<!--LQ--><div class="liveq" dir="rtl" style="background:#FFF4E8;border:2px solid #E8590C;'
         'border-radius:12px;padding:12px 14px;margin:12px 0">'
         '<p style="margin:0 0 6px;font-weight:900;color:#E8590C"><span style="display:inline-block;'
         'width:9px;height:9px;background:#d32f2f;border-radius:50%%;margin-inline-end:6px;'
         'vertical-align:middle"></span>%s</p>'
         '<p style="margin:0 0 8px;font-size:18px;font-weight:900;color:#1B2A41">%s</p>'
         '<div style="overflow-x:auto"><table style="border-collapse:collapse;font-size:15px;width:100%%">'
         '<thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الربع</th>'
         '<th style="text-align:center;padding:6px;border-bottom:2px solid #E8590C">%s</th>'
         '<th style="text-align:center;padding:6px;border-bottom:2px solid #E8590C">%s</th></tr></thead>'
         '<tbody>%s</tbody></table></div>'
         '<p style="margin:8px 0 0;font-size:13px;color:#555">%s</p></div><!--/LQ-->'
         % (head, score, na, nb, ''.join(rows), note))

p = R + '/p/m-2907.html'
s = open(p, encoding='utf8').read()
if '<!--LQ-->' in s:
    s2 = re.sub(r'<!--LQ-->.*?<!--/LQ-->', block, s, flags=re.S)
else:
    print('no LQ marker in', p)
    sys.exit(1)
open(p, 'w', encoding='utf8').write(s2)
print('updated', p, '| quarters:', done, '| score', A, '-', B)
