# -*- coding: utf-8 -*-
"""Register the Arab Basketball Federation training-course news in the news table (homepage block)."""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
for i, a in enumerate(sys.argv):
    if a == '--db':
        DB = sys.argv[i + 1]
SLUG = 'abc-training-course-2027'
TITLE = 'الاتحاد العربي لكرة السلة ينظم دورة التدريب الرياضي مجاناً أونلاين 15-17 يناير 2027'
SUMMARY = ('دورة التدريب الرياضي من الاتحاد العربي لكرة السلة من 15 إلى 17 يناير 2027: التخطيط التكتيكي والدفاعي، '
           'الإعداد الذهني والنفسي، والوقاية من الإصابات الرياضية — مجاناً عبر فيسبوك ويوتيوب، والتسجيل مفتوح.')
db = sqlite3.connect(DB)
db.execute("""insert into news (slug,title_ar,summary_ar,image,image_w,image_h,image_alt,published_on,status)
              values (?,?,?,?,1200,630,?,?, 'published')
              on conflict(slug) do update set title_ar=excluded.title_ar, summary_ar=excluded.summary_ar,
                image=excluded.image, published_on=excluded.published_on, status='published'""",
           (SLUG, TITLE, SUMMARY, 'abc-training-course-2027-share.jpg',
            'دورة التدريب الرياضي — الاتحاد العربي لكرة السلة 15-17 يناير 2027', '2026-12-23'))
db.commit()
print('news row ok:', db.execute('select slug,published_on,status from news where slug=?', (SLUG,)).fetchone())
