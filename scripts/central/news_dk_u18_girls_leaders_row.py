# -*- coding: utf-8 -*-
"""Register the Dakahlia/Damietta U18 girls leaders news in the news table (homepage block)."""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
for i, a in enumerate(sys.argv):
    if a == '--db':
        DB = sys.argv[i + 1]
SLUG = 'dk-u18-girls-leaders-2026-12-23'
TITLE = 'جزيرة الورد تتصدر جدول الدقهلية ودمياط تحت 18 سنة بنات برصيد 23 نقطة'
SUMMARY = ('جزيرة الورد في صدارة بطولة الدقهلية ودمياط تحت 18 سنة بنات موسم 2026/2027 برصيد 23 نقطة من 12 مباراة '
           '(11 فوزًا وخسارة واحدة)، والحوار الثاني بـ22 نقطة ومركز شباب دمياط الثالث بـ21.')
db = sqlite3.connect(DB)
db.execute("""insert into news (slug,title_ar,summary_ar,image,image_w,image_h,image_alt,published_on,status)
              values (?,?,?,?,1200,630,?,?, 'published')
              on conflict(slug) do update set title_ar=excluded.title_ar, summary_ar=excluded.summary_ar,
                image=excluded.image, published_on=excluded.published_on, status='published'""",
           (SLUG, TITLE, SUMMARY, 'dk-u18-girls-leaders-share.jpg',
            'جزيرة الورد تتصدر جدول الدقهلية ودمياط تحت 18 بنات', '2026-12-23'))
db.commit()
print('news row ok:', db.execute('select slug,published_on,status from news where slug=?', (SLUG,)).fetchone())
