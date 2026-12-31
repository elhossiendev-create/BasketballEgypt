# -*- coding: utf-8 -*-
"""st-332 «نهائي دوري النخبة» (ناشئات تحت ١٦ — القاهرة): the region posters are the reference for the
day, the time and the hall, and the played matches carry their results.

Two things were wrong on the site:
  1) كشف الاتحاد القديم (u17g_elite_final_2026_12_28.py) كان بيرجّع الميعاد والصالة والحالة
     «scheduled» على الماتشات الستة كل يوم، فالنتايج اللي اتسجلت كانت بتختفي من الصفحات.
     (اتصلح في نفس السكربت: بيملأ الناقص بس.)
  2) الصالة: البوسترات الرسمية بتقول «صالة جامعة العاصمة» (venue 166، وهي نفس الصالة اللي
     اسمها القديم «صالة نادي جامعة حلوان السابقة» venue 194) والكشف كان بيفضل يرجّعها 194.

Posters (المصدر الرسمي — منطقة القاهرة):
  28/12: 14:00 وادي دجلة النخيل × هليوبوليس الشروق (m-5892) · 16:00 مدينة نصر (ب) × جرين هيلز (أ) (m-5889)
  29/12: 14:00 وادي دجلة النخيل × جرين هيلز (أ) (m-5893) · 16:00 هليوبوليس الشروق × مدينة نصر (ب) (m-5890)
  30/12: 12:00 جرين هيلز (أ) × هليوبوليس الشروق (m-5891) · 14:00 وادي دجلة النخيل × مدينة نصر (ب) (m-5894)

Idempotent: writes only what disagrees with the poster. The scores and the finished state of a played
match are never cleared. Usage: cairo_u16g_elite_st332_poster_sync_2026_12_31.py [ROOT] [--apply]
"""
import io, os, re, sqlite3, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
STAGE, VENUE = 332, 166
PLAN = {5889: ('2026-12-28', '16:00'), 5892: ('2026-12-28', '14:00'),
        5890: ('2026-12-29', '16:00'), 5893: ('2026-12-29', '14:00'),
        5891: ('2026-12-30', '12:00'), 5894: ('2026-12-30', '14:00')}

def ar_time(t):
    h, m = [int(x) for x in t.split(':')]
    suf = 'ص' if h < 12 else 'م'
    h12 = h % 12 or 12
    return '%d:%02d %s' % (h12, m, suf)

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
db_fix = page_fix = 0
for mid, (day, tm) in PLAN.items():
    r = c.execute('select id, match_date, match_time, venue_id, status, score_a from matches where id=?', (mid,)).fetchone()
    if not r:
        print('  m-%d missing' % mid); continue
    if r['match_date'] != day or r['match_time'] != tm or r['venue_id'] != VENUE:
        db_fix += 1
        print('  DB m-%d: %s %s hall %s -> %s %s hall %d' % (mid, r['match_date'], r['match_time'], r['venue_id'], day, tm, VENUE))
        if APPLY:
            c.execute('update matches set match_date=?, match_time=?, venue_id=? where id=?', (day, tm, VENUE, mid))
    # صفحة الماتش: سطر الكارت + الجملة + startDate في ld+json
    p = os.path.join(ROOT, 'p', 'm-%d.html' % mid)
    if not os.path.exists(p):
        continue
    s = io.open(p, encoding='utf8').read(); o = s
    new = ar_time(tm)
    s = re.sub(r'(<small>)(\d{1,2}:\d{2} [صم])( \| )', lambda m: m.group(1) + new + m.group(3), s, count=1)
    s = re.sub(r'(، )(\d{1,2}:\d{2} [صم])(\.</p>)', lambda m: m.group(1) + new + m.group(3), s, count=1)
    s = re.sub(r'("startDate":"%sT)\d{2}:\d{2}(:00\+02:00")' % day, lambda m: m.group(1) + tm + m.group(2), s)
    if s != o:
        page_fix += 1
        if APPLY:
            io.open(p, 'w', encoding='utf8').write(s)
if APPLY:
    c.commit()
print('st-332 poster sync: db fixes %d, page fixes %d | %s' % (db_fix, page_fix, 'applied' if APPLY else 'dry run'))
