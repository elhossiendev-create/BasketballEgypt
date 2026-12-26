# -*- coding: utf-8 -*-
"""News: three short match-preview items for Saturday 26 Dec 2026 (owner request, 26 Dec 2026:
«حدث الصفحة الرئيسية بأخر الاخبار»).

Each item is a preview/definition of a match that already has a page, and links to the match page and
its stage page. No results, no predictions. Arabic only (no EN twin for these three).

1) Cairo Region U18 boys — closing day of the second round-robin (m-5862, m-5863 / st-314)
2) Egypt Cup women — round of 16 (m-5864, m-5865 / st-329)
3) Murtabit women's league — final, first leg (m-5306 / st-280)

Usage: news_today_2026_12_26.py [--db PATH]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
for i, a in enumerate(sys.argv):
    if a == '--db':
        DB = sys.argv[i + 1]

PD = '2026-12-26'

ITEMS = [
    dict(
        slug='u18b-cairo-rr2-close-2026-12-26',
        label='منطقة القاهرة ناشئين تحت 18 سنة',
        keywords='الدورة المجمعة, منطقة القاهرة, تحت 18 سنة, ناشئين, الأهلي, الجزيرة, صالة 4',
        title='ختام الدورة المجمعة الثانية تحت ١٨ سنة ناشئين بالقاهرة: الأهلي × الجزيرة ٣ م على صالة ٤',
        summary=('ختام منافسات الدورة المجمعة الثانية لبطولة منطقة القاهرة ناشئين تحت ١٨ سنة موسم ٢٠٢٦/٢٠٢٧ '
                 'بمباراتين اليوم السبت ٢٦ ديسمبر: الزهور × المصرية للاتصالات ١ م، والأهلي × الجزيرة ٣ م '
                 'على صالة ٤ باستاد القاهرة الدولي.'),
        body=(
            '<p>تُختتم اليوم السبت ٢٦ ديسمبر منافسات الدورة المجمعة الثانية لبطولة منطقة القاهرة ناشئين تحت ١٨ سنة '
            'موسم ٢٠٢٦/٢٠٢٧، بمباراتين على صالة ٤ باستاد القاهرة الدولي.</p>'
            '<h2>مباريات اليوم</h2>'
            '<ul>'
            '<li><b>الزهور × المصرية للاتصالات</b> — الساعة ١ م — '
            '<a href="m-5862.html">صفحة المباراة</a></li>'
            '<li><b>الأهلي × الجزيرة</b> — الساعة ٣ م — صالة ٤ باستاد القاهرة الدولي — '
            '<a href="m-5863.html">صفحة المباراة</a></li>'
            '</ul>'
            '<h2>المرحلة والترتيب</h2>'
            '<p>جدول الدورة المجمعة الثانية ومبارياتها وترتيب الفرق: '
            '<a href="st-314.html">صفحة المرحلة</a>.</p>'
        ),
    ),
    dict(
        slug='egypt-cup-women-r16-2026-12-26',
        label='كأس مصر سيدات',
        keywords='كأس مصر سيدات, دور الـ16, مصر للتأمين, نيوجيزة, الزمالك, الصيد',
        title='كأس مصر سيدات — دور الـ١٦ اليوم: مصر للتأمين × نيوجيزة ٤ م والزمالك × الصيد ٨ م',
        summary=('مباراتان في دور الـ١٦ لكأس مصر سيدات اليوم السبت ٢٦ ديسمبر: مصر للتأمين × نيوجيزة الساعة ٤ م '
                 'على صالة مركز شباب الجزيرة، والزمالك × الصيد الساعة ٨ م على صالة الزمالك.'),
        body=(
            '<p>تُقام اليوم السبت ٢٦ ديسمبر مباراتان في دور الـ١٦ لكأس مصر سيدات موسم ٢٠٢٦/٢٠٢٧.</p>'
            '<h2>مباريات اليوم</h2>'
            '<ul>'
            '<li><b>مصر للتأمين × نيوجيزة</b> — الساعة ٤ م — صالة مركز شباب الجزيرة — '
            '<a href="m-5864.html">صفحة المباراة</a></li>'
            '<li><b>الزمالك × الصيد</b> — الساعة ٨ م — صالة الزمالك — '
            '<a href="m-5865.html">صفحة المباراة</a></li>'
            '</ul>'
            '<h2>المرحلة</h2>'
            '<p>جدول دور الـ١٦ كاملًا ومبارياته: <a href="st-329.html">صفحة المرحلة</a>. '
            'والبطولة في أول موسم لها على <a href="competitions-2026-27.html">صفحة بطولات ٢٠٢٦/٢٠٢٧</a>.</p>'
        ),
    ),
    dict(
        slug='murtabit-women-final-leg1-2026-12-26',
        label='دوري المرتبط سيدات',
        keywords='دوري المرتبط سيدات, الدور النهائي, سبورتنج, الأهلي, مجمع حسن مصطفى',
        title='دوري المرتبط سيدات: سبورتنج × الأهلي ٨ م في ذهاب الدور النهائي بمجمع د. حسن مصطفى',
        summary=('ذهاب الدور النهائي لدوري المرتبط سيدات اليوم السبت ٢٦ ديسمبر: سبورتنج × الأهلي الساعة ٨ م '
                 'على الصالة الرئيسية بمجمع صالات الدكتور حسن مصطفى، ومباراة العودة الاثنين ٢٨ ديسمبر ٦:٣٠ م.'),
        body=(
            '<p>يُقام اليوم السبت ٢٦ ديسمبر ذهاب الدور النهائي لدوري المرتبط سيدات موسم ٢٠٢٦/٢٠٢٧.</p>'
            '<h2>مباراة الذهاب</h2>'
            '<p><b>سبورتنج × الأهلي</b> — الساعة ٨ م — الصالة الرئيسية بمجمع صالات الدكتور حسن مصطفى — '
            '<a href="m-5306.html">صفحة المباراة</a>.</p>'
            '<h2>مباراة العودة</h2>'
            '<p>تُقام مباراة العودة الاثنين ٢٨ ديسمبر الساعة ٦:٣٠ م على الصالة نفسها — '
            '<a href="m-5307.html">صفحة المباراة</a>.</p>'
            '<h2>المرحلة</h2>'
            '<p>مباريات الدور النهائي: <a href="st-280.html">صفحة المرحلة</a>.</p>'
        ),
    ),
]

db = sqlite3.connect(DB)
for it in ITEMS:
    db.execute(
        """insert into news (slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,
                            published_on,status,label,keywords)
           values (?,?,?,?,NULL,1200,630,NULL,?,'published',?,?)
           on conflict(slug) do update set title_ar=excluded.title_ar, summary_ar=excluded.summary_ar,
             body_html=excluded.body_html, published_on=excluded.published_on, status='published',
             label=excluded.label, keywords=excluded.keywords""",
        (it['slug'], it['title'], it['summary'], it['body'], PD, it['label'], it['keywords']))
db.commit()
for it in ITEMS:
    print(db.execute('select slug,published_on,status,length(body_html) from news where slug=?',
                     (it['slug'],)).fetchone())
