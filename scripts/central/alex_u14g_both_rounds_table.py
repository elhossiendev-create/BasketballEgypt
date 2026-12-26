# -*- coding: utf-8 -*-
"""نهائيات إسكندرية ١٤ ناشئات: جدول تراكمي للدورتين المجمعتين (٦ مباريات لكل فريق).

المالك عبر Main (٢٦ ديسمبر ٢٠٢٦): «سموحة كسبت الدورتين المجمعتين كاملين — ٦ فوز من ٦»، وبعد نقل
ماتش ١٧/١٢ (سموحة 97–36 الاتحاد) لمرحلته الصح بقى الترتيب المحسوب ٦–٠ فعلاً. الشيت الرسمي
بيحط كل دورة في جدول لوحدها (٣ لكل فريق)، فالصفحة كانت بتعرض ٣–٠ بس؛ السكربت ده بيضيف جدول
تراكمي للدورتين مع بعض، محسوب من المباريات المسجّلة، من غير أي إعلان لقب.

Usage: alex_u14g_both_rounds_table.py ROOT [--apply]
Run AFTER stage_hub.py.
"""
import html
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
STAGES = (288, 316)
MARK_A, MARK_B = '<!--ALEXU14G-BOTH-->', '<!--/ALEXU14G-BOTH-->'
E = lambda s: html.escape(str(s), quote=True)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
EN_NAME = {}
for r in c.execute("select t.name_ar a, n.name_en e from teams t join names_en n on n.kind='team' and n.id=t.id "
                   "where n.name_en is not null and n.name_en!=''"):
    EN_NAME[r['a']] = r['e']


def table():
    T = {}
    rows = c.execute("""select ta.name_ar a, tb.name_ar b, m.score_a x, m.score_b y, m.is_walkover wo
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where m.stage_id in (%s) and m.status='finished' and m.score_a is not null""" % ','.join('?' * len(STAGES)),
        STAGES).fetchall()
    for r in rows:
        a, b, x, y = r['a'], r['b'], r['x'], r['y']
        for t, f, ag in ((a, x, y), (b, y, x)):
            d = T.setdefault(t, dict(p=0, w=0, l=0, f=0, a=0, pts=0))
            d['p'] += 1; d['f'] += f; d['a'] += ag
        if x > y:
            T[a]['w'] += 1; T[a]['pts'] += 2; T[b]['l'] += 1; T[b]['pts'] += 0 if r['wo'] else 1
        else:
            T[b]['w'] += 1; T[b]['pts'] += 2; T[a]['l'] += 1; T[a]['pts'] += 0 if r['wo'] else 1
    return sorted(T.items(), key=lambda kv: (-kv[1]['pts'], -(kv[1]['f'] - kv[1]['a']), -kv[1]['f']))


def block(order, en=False):
    cells = []
    for i, (name, d) in enumerate(order, 1):
        cells.append('<tr><td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee;font-weight:700">%s</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee">%d</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee" dir="ltr">%+d</td>'
                     '<td style="padding:7px 10px;border-bottom:1px solid #eee;font-weight:700">%d</td></tr>'
                     % (i, E(EN_NAME.get(name, name) if en else name), d['p'], d['w'], d['l'], d['f'], d['a'],
                        d['f'] - d['a'], d['pts']))
    if en:
        head = ('<h3 style="color:#1B2A41;margin:16px 0 6px">Both round robins — combined table (6 matches per team)</h3>')
        cols = ['#', 'Team', 'P', 'W', 'L', 'PF', 'PA', '+/-', 'Pts']
        note = ('<p style="color:#666;font-size:13px">Computed from the recorded results of both round robins '
                '(official FIBA sheets and Alexandria Zone posters). Two points for a win, one for a loss.</p>')
        dirn = 'ltr'
    else:
        head = ('<h3 style="color:#1B2A41;margin:16px 0 6px">الدورتان المجمعتان — جدول تراكمي (٦ مباريات لكل فريق)</h3>')
        cols = ['#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط']
        note = ('<p style="color:#666;font-size:13px">محسوب من نتائج المباريات المسجّلة في الدورتين المجمعتين '
                '(شيتات FIBA الرسمية وبوسترات منطقة الإسكندرية). الفوز بنقطتين والخسارة بنقطة واحدة.</p>')
        dirn = 'rtl'
    ths = ''.join('<th style="padding:7px 10px;background:#1B2A41;color:#fff">%s</th>' % E(x) for x in cols)
    return (MARK_A + head + '<div class="tw"><table dir="%s" style="width:100%%;border-collapse:collapse;font-size:14px">'
            '<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>%s' % (dirn, ths, ''.join(cells), note) + MARK_B)


def insert_block(path, blk, anchors):
    s = open(path, encoding='utf8').read()
    if MARK_A in s:
        s = re.sub(re.escape(MARK_A) + r'.*?' + re.escape(MARK_B), blk, s, flags=re.S)
    else:
        for a in anchors:
            i = s.find(a)
            if i > 0:
                s = s[:i] + blk + s[i:]
                break
        else:
            return False
    open(path, 'w', encoding='utf8').write(s)
    return True


order = table()
print('combined:', [(n, d['p'], d['w'], d['l'], d['pts']) for n, d in order])
if APPLY:
    for p, b, anchors in ((ROOT + '/p/st-316.html', block(order), ('<h2>المباريات</h2>',)),
                          (ROOT + '/en/p/st-316.html', block(order, en=True), ('<h2>Matches</h2>',)),
                          (ROOT + '/p/c-alex-u14-girls.html', block(order), (MARK_B, '<span id="results"></span>'))):
        if os.path.exists(p):
            print('page', os.path.basename(p), 'block', insert_block(p, b, anchors))
        else:
            print('missing', p)
else:
    print('dry run')
