#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the owner's article about the final day of the Cairo U14 girls Elite (20 Dec 2026).

The Arabic text is the owner's own, published verbatim (via Main, 19 Dec 2026). No champion is
declared anywhere: the title race is still open, and a tie at the top would need a play-off.

Usage: news_u14g_final_day.py [--dry]
"""
import io
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
SLUG = "u14g-final-day-2026-12-20"
TITLE = "الغابة وريباوند وبتروجيت وبلاتينيوم.. صراع اللقب في نخبة القاهرة تحت 14 سنة بنات! ومباراتان لحسم اللقب"
SUMMARY = ("الجولة الأخيرة من نخبة القاهرة تحت 14 سنة بنات: الغابة في الصدارة بـ4 نقاط، وريباوند وبتروجيت 3 نقاط، "
           "وبلاتينيوم نقطتان، ومباراتان يوم الأحد 20 ديسمبر بصالة جامعة عين شمس.")
IMAGE = "../img/u14g-final-day-2026-12-20.jpg"
IMG_W, IMG_H = 1024, 1280
IMG_ALT = "بوستر اليوم الختامي لنخبة القاهرة تحت 14 سنة بنات — الأحد 20 ديسمبر بصالة جامعة عين شمس"

BODY = """<div class="nw">
<p class="dt">الأحد ٢٠ ديسمبر ٢٠٢٦ · بطولة النخبة تحت ١٤ سنة بنات — منطقة القاهرة</p>
<p>تصل منافسات بطولة النخبة لناشئات تحت 14 سنة بمنطقة القاهرة إلى محطتها الأخيرة، بعد أربع مباريات قوية أقيمت على صالة جامعة عين شمس، بمشاركة فرق الغابة وريباوند وبتروجيت وبلاتينيوم.</p>
<p>وشهدت الجولتان السابقتان تفوق الغابة، التي نجحت في تحقيق انتصارين متتاليين، بينما تتساوى فرق ريباوند وبتروجيت في رصيد النقاط، ويبحث بلاتينيوم عن فرصة أخيرة للعودة إلى المنافسة على اللقب.</p>
<h2>الغابة.. خطوتان ناجحتان نحو البطولة</h2>
<p>دخل فريق الغابة المنافسات بقوة، ونجح في الفوز على بتروجيت بنتيجة 52–45 في افتتاح مبارياته يوم 13 ديسمبر، ثم واصل انتصاراته بالفوز على ريباوند بنتيجة 47–41 يوم 16 ديسمبر.</p>
<p>وبذلك جمع الفريق 4 نقاط من انتصارين، ليحتل المركز الأول منفرداً، ويصبح على بُعد انتصار واحد من حسم اللقب دون الدخول في حسابات الآخرين.</p>
<h2>ريباوند.. فوز مهم وخسارة أمام المتصدر</h2>
<p>حقق ريباوند فوزاً مهماً على بلاتينيوم بنتيجة 59–54، لكنه خسر أمام الغابة بنتيجة 41–47، لينهي مبارياته برصيد 3 نقاط من فوز وخسارة.</p>
<h2>بتروجيت.. فرصة لإنهاء المنافسات بقوة</h2>
<p>بدأ بتروجيت مشواره بالخسارة أمام الغابة 45–52، لكنه استعاد توازنه بالفوز على بلاتينيوم 46–42، ليصل إلى 3 نقاط، متساوياً مع ريباوند، مع ترقب نتيجة مباراته الأخيرة.</p>
<h2>بلاتينيوم.. فرصة أخيرة في يوم الحسم</h2>
<p>تعرض بلاتينيوم لخسارتين في أول جولتين، أمام ريباوند 54–59 ثم بتروجيت 42–46، ليبقى في المركز الرابع برصيد نقطتين.</p>
<p>لكن الفريق لا يزال أمامه اختباران في اليوم الختامي، وإذا نجح في الفوز بهما سيصل إلى 6 نقاط، ويدخل بقوة في حسابات التتويج.</p>
<h2>جدول الترتيب قبل الجولة الأخيرة</h2>
<table><thead><tr><th>الترتيب</th><th>الفريق</th><th>لعب</th><th>فوز</th><th>خسارة</th><th>النقاط</th></tr></thead><tbody>
<tr><td>1</td><td>الغابة</td><td>2</td><td>2</td><td>0</td><td>4</td></tr>
<tr><td>2</td><td>ريباوند</td><td>2</td><td>1</td><td>1</td><td>3</td></tr>
<tr><td>3</td><td>بتروجيت</td><td>2</td><td>1</td><td>1</td><td>3</td></tr>
<tr><td>4</td><td>بلاتينيوم</td><td>2</td><td>0</td><td>2</td><td>2</td></tr>
</tbody></table>
<p>نظام احتساب النقاط: نقطتان للفوز ونقطة واحدة للخسارة.</p>
<h2>جدول مباريات اليوم الختامي – الأحد 20 ديسمبر</h2>
<p>صالة جامعة عين شمس</p>
<p><b>12:00 ظهراً | بلاتينيوم × بتروجيت</b><br>مواجهة مهمة لبلاتينيوم، الذي يحتاج إلى الفوز للحفاظ على فرصته في المنافسة على اللقب، بينما يسعى بتروجيت لتحقيق انتصاره الثاني وإنهاء البطولة بأفضل صورة.</p>
<p><b>2:00 عصراً | الغابة × بلاتينيوم</b><br>المواجهة الأبرز في ختام البطولة، والتي قد تكون مباراة التتويج.<br>الغابة يكفيه الفوز ليصل إلى 6 نقاط ويحسم اللقب بالعلامة الكاملة، بينما يحتاج بلاتينيوم إلى الفوز في مباراتيه المتبقيتين ليصل بدوره إلى 6 نقاط، ويقلب موازين المنافسة.</p>
<p>وبالتالي فإن مواجهة الظهيرة بين بلاتينيوم وبتروجيت ستكون مؤثرة أيضاً في رسم حسابات الترتيب النهائي.</p>
<h2>من يرفع كأس النخبة؟</h2>
<p>أربعة فرق قدمت مستويات تنافسية في مرحلة عمرية مهمة لتطوير كرة السلة النسائية، ومباراتان تفصلاننا عن معرفة الترتيب النهائي وهوية البطل.</p>
<p>هل يحافظ الغابة على صدارته ويحصد اللقب؟ أم ينجح بلاتينيوم في العودة من بعيد وقلب الموازين؟</p>
<p>الموعد على صالة جامعة عين شمس.. مع ختام مثير لنخبة ناشئات تحت 14 سنة.</p>
<p>تابعوا النتائج والتحديثات وجدول البطولة عبر Egy Basketball: <a href="https://egybasketball.com/p/st-274.html">https://egybasketball.com/p/st-274.html</a></p>
<p>Egy Basketball – نرصد كرة السلة المصرية من الملعب إلى منصات التتويج.</p>
</div>"""


def main():
    dry = "--dry" in sys.argv
    con = sqlite3.connect(DB)
    con.execute("""create table if not exists news(slug text primary key,title_ar text,summary_ar text,
        body_html text,image text,image_w int,image_h int,image_alt text,published_on text,source_note text,
        status text default 'published')""")
    row = (SLUG, TITLE, SUMMARY, BODY, IMAGE, IMG_W, IMG_H, IMG_ALT, "2026-12-20", "تقرير Egy Basketball")
    if dry:
        print("would publish", SLUG)
        return
    con.execute("""insert into news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,status)
                   values(?,?,?,?,?,?,?,?,?,?,'published')
                   on conflict(slug) do update set title_ar=excluded.title_ar, summary_ar=excluded.summary_ar,
                     body_html=excluded.body_html, image=excluded.image, image_w=excluded.image_w,
                     image_h=excluded.image_h, image_alt=excluded.image_alt, published_on=excluded.published_on""", row)
    con.commit()
    print("published row", SLUG)


if __name__ == "__main__":
    main()
