# -*- coding: utf-8 -*-
"""News article: Cairo region U20 boys finals, day 1 of the round-robin (Tuesday 29 Dec 2026).

Facts come only from the owner's official Cairo-region poster for 29 Dec (via Main) and from the DB:
the four fixtures, their times, the hall and the two placement groups. No scores, no predictions,
no source line. Pages are built by news_pages.py from the `news` table.

Usage: news_cairo_u20_finals_day1_2026_12_29.py [ROOT]
"""
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SLUG = 'cairo-u20-finals-day1-2026-12-29'

TITLE = 'نهائيات منطقة القاهرة تحت ٢٠ سنة شباب.. الدورة المجمعة الثانية على صالة ٤ بأربع ماتشات'
SUMMARY = ('الدورة المجمعة الثانية لنهائيات منطقة القاهرة تحت ٢٠ سنة شباب تبدأ اليوم الثلاثاء ٢٩ ديسمبر ٢٠٢٦ '
           'على الصالة المغطاة رقم ٤ بمجمع الصالات باستاد القاهرة، بأربع ماتشات: بتروجيت × طلائع الجيش '
           'والزهور × الشمس في مجموعة المراكز ٥–٨، والجزيرة × المصرية للاتصالات والأهلي × مصر للتأمين '
           'في مجموعة المراكز ١–٤.')

BODY = """<p>الصالة المغطاة رقم ٤ في مجمع الصالات باستاد القاهرة عليها الدور اليوم الثلاثاء ٢٩ ديسمبر: أول أيام الدورة المجمعة الثانية لنهائيات منطقة القاهرة تحت ٢٠ سنة شباب، وأربع ماتشات ورا بعض من الساعة ٢ ظهرًا حتى ٨ مساءً. يوم طويل لكرة السلة، وأربع فرق بتبدأ منه طريقها في المراكز الأولى وأربع تانية بتلعب على ترتيبها.</p>
<p>الجزيرة يدخل الدورة المجمعة الثانية وهو على قمة مجموعة المراكز ١–٤، بعد ما كسب الأهلي ١١١–١٠٨ في آخر أيام الدورة المجمعة الأولى، وكل نتايج الدورة الأولى مسجلة على <a href="st-259.html">صفحة المرحلة</a>.</p>
<h2>مباريات اليوم</h2>
<ul>
<li><b>بتروجيت × طلائع الجيش</b> — ٢ ظهرًا — مجموعة المراكز ٥–٨ — <a href="m-5918.html">صفحة المباراة</a></li>
<li><b>الزهور × الشمس</b> — ٤ عصرًا — مجموعة المراكز ٥–٨ — <a href="m-5919.html">صفحة المباراة</a></li>
<li><b>الجزيرة × المصرية للاتصالات</b> — ٦ مساءً — مجموعة المراكز ١–٤ — <a href="m-5920.html">صفحة المباراة</a></li>
<li><b>الأهلي × مصر للتأمين</b> — ٨ مساءً — مجموعة المراكز ١–٤ — <a href="m-5921.html">صفحة المباراة</a></li>
</ul>
<h2>اللي بيتحسم اليوم</h2>
<p>ماتشات مجموعة المراكز ١–٤ هي اللي بترسم طريق اللقب: الفريقين اللي يكسبوا فيها بيكمّلوا على لقب المنطقة. أما مجموعة المراكز ٥–٨ فبتلعب على ترتيب المراكز، وكل ماتش فيها بتفرق في ترتيب الفرق.</p>
<h2>المتابعة</h2>
<p>جدول المرحلة ومبارياتها وترتيب الفرق على <a href="st-259.html">صفحة المرحلة</a>، وكل ماتشات اليوم في مكان واحد على <a href="day-2026-12-29.html">صفحة يوم ٢٩ ديسمبر</a>.</p>"""

c = sqlite3.connect('/tmp/central/multi_v3.db')
c.execute("""insert into news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,
             published_on,source_note,status,label,keywords,jsonld)
             values(?,?,?,?,NULL,1200,630,NULL,'2026-12-29',NULL,'published',?,?,NULL)
             on conflict(slug) do update set title_ar=excluded.title_ar,summary_ar=excluded.summary_ar,
             body_html=excluded.body_html,published_on=excluded.published_on,status=excluded.status,
             label=excluded.label,keywords=excluded.keywords""",
          (SLUG, TITLE, SUMMARY, BODY, 'منطقة القاهرة شباب تحت 20 سنة',
           'منطقة القاهرة, تحت 20 سنة, شباب, نهائيات, الدورة المجمعة, صالة 4, استاد القاهرة'))
c.commit()
print('news row ready:', SLUG)
