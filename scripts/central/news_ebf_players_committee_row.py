# -*- coding: utf-8 -*-
"""Register the EBF Players' Committee article in the news table so the homepage news block picks it up.

Idempotent: the row is inserted once, then only kept up to date.
Usage: news_ebf_players_committee_row.py [--db PATH]
"""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
for i, a in enumerate(sys.argv):
    if a == '--db':
        DB = sys.argv[i + 1]
SLUG = 'ebf-players-committee-2026-12-23'
TITLE = ('إيهاب أمين رئيسًا للجنة اللاعبين باتحاد السلة.. 5 لاعبين يمثلون أندية الدوري الممتاز '
         'في التشكيل الجديد')
SUMMARY = ('الاتحاد المصري لكرة السلة يعلن تشكيل اللجنة التنفيذية للجنة اللاعبين: إيهاب أمين رئيسًا، '
           'أنس أسامة نائبًا، عمر هشام أمينًا عامًا، وأحمد مهيب ومحمد عزت عضوين.')
db = sqlite3.connect(DB)
db.execute("""insert into news (slug,title_ar,summary_ar,image,image_w,image_h,image_alt,published_on,status)
              values (?,?,?,?,1200,630,?,?, 'published')
              on conflict(slug) do update set title_ar=excluded.title_ar, summary_ar=excluded.summary_ar,
                image=excluded.image, published_on=excluded.published_on, status='published'""",
           (SLUG, TITLE, SUMMARY, 'ebf-players-committee-2026-12-23-share.jpg',
            'تشكيل اللجنة التنفيذية للجنة اللاعبين بالاتحاد المصري لكرة السلة', '2026-12-23'))
db.commit()
print('news row ok:', db.execute('select slug,published_on,status from news where slug=?', (SLUG,)).fetchone())
