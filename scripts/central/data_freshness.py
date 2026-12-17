# -*- coding: utf-8 -*-
"""سطر «آخر تحديث» على صفحات البطولات: محسوب من الداتابيز، مش تاريخ مكتوب بإيد.

لكل صفحة بطولة/مرحلة/منطقة فيها لينكات ماتشات:
  - لو فيه نتائج مسجلة: التاريخ = آخر تاريخ نتيجة مسجلة على الصفحة، ومعاه عدد النتايج.
  - لو مفيش نتائج: التاريخ = آخر تاريخ ماتش مسجل في الجدول، ومكتوب صريح إنه جدول مش نتيجة.
  - لو الصفحة مفيهاش أي لينك ماتش (يعني مفيش داتا نحسب منها): السطر بيتشال بدل ما يفضل تاريخ ثابت.
Idempotent. Usage: data_freshness.py ROOT
"""
import datetime, glob, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو', 8: 'أغسطس',
      9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
STYLE = 'margin:14px 0;font-size:13px;color:#6b7280'


def ar(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)


TARGETS = sorted({os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, 'p', '*.html'))
                  if re.match(r'(c-|s-|z-|matches-|standings-|super-cup|3x3|africa-cup|wbla-2026)',
                              os.path.basename(p))
                  and 'http-equiv="refresh"' not in io.open(p, encoding='utf8', errors='ignore').read()[:2000]})
LINE = re.compile(r'<p([^>]*)>([^<]*آخر تحديث[^<]*)</p>')

db = sqlite3.connect(DB)
upd = rem = keep = 0
removed = []
for slug in TARGETS:
    path = os.path.join(ROOT, 'p', slug + '.html')
    s = io.open(path, encoding='utf-8').read()
    if 'آخر تحديث' not in s:
        continue
    ids = [int(x[2:-5]) for x in dict.fromkeys(re.findall(r'href="(m-\d+\.html)"', s))]
    text = None
    if ids:
        q = 'SELECT max(match_date), count(*) FROM matches WHERE id IN (%s) AND status="finished" AND score_a IS NOT NULL' % ','.join(map(str, ids))
        d, n = db.execute(q).fetchone()
        if d:
            text = 'آخر تحديث للبيانات: %s — آخر نتيجة مسجلة على الصفحة (%d نتيجة).' % (ar(d), n)
        else:
            d = db.execute('SELECT max(match_date) FROM matches WHERE id IN (%s)' % ','.join(map(str, ids))).fetchone()[0]
            if d:
                text = 'آخر تحديث للبيانات: %s — الجدول المسجل على الصفحة، لسه مفيش نتائج مسجلة.' % ar(d)

    if text is None:
        new_s = LINE.sub('', s)
        if new_s != s:
            io.open(path, 'w', encoding='utf-8').write(new_s)
            rem += 1
            removed.append(slug)
        continue

    def repl(m):
        attrs = m.group(1)
        cls = ' class="dt"' if 'class=' in attrs else ''
        return '<p%s style="%s">%s</p>' % (cls, STYLE, text)
    new_s = LINE.sub(repl, s)
    if new_s != s:
        io.open(path, 'w', encoding='utf-8').write(new_s)
        upd += 1
    else:
        keep += 1

print('data_freshness: updated %d, line removed %d, unchanged %d' % (upd, rem, keep))
if removed:
    print('  removed (no match data): ' + ', '.join(removed[:40]))
