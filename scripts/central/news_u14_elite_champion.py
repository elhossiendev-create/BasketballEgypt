#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the Elite U14 (Cairo) champion article into the news table.

Owner's Arabic text is published verbatim (Main, 19 Dec 2026); every number was checked against
the database and the federation poster before publishing. Run news_pages.py afterwards to build
the page and the news index.

Usage: news_u14_elite_champion.py [--dry]
"""
import io
import os
import re
import sqlite3
import sys

DB = "/tmp/central/multi_v3.db"
SLUG = "u14-elite-champion-2026-12-19"
TITLE = "ريباوند بطل النخبة تحت 14 سنة.. ثلاثة انتصارات من ثلاثة ومشوار مثالي نحو منصة التتويج"
SUMMARY = ("ريباوند يتصدر دورة النخبة تحت 14 سنة بمنطقة القاهرة بثلاثة انتصارات من ثلاثة و6 نقاط، "
           "ويأتي مدينة نصر ثانيًا بـ5 نقاط ثم وادي دجلة شيراتون 4 نقاط والطيران 3 نقاط.")
IMAGE = "../img/u14-elite-champion-2026-12-19.jpg"

BODY = """\
<div class="nw">
<p class="dt">السبت ١٩ ديسمبر ٢٠٢٦ · بطولة النخبة تحت ١٤ سنة — منطقة القاهرة</p>
<p>في دورة مجمعة حافلة بالمنافسة والإثارة، نجح فريق ريباوند في حسم لقب بطولة النخبة تحت 14 سنة بمنطقة القاهرة لكرة السلة، بعدما حقق العلامة الكاملة بثلاثة انتصارات متتالية، متفوقاً على جميع منافسيه، لينهي البطولة في المركز الأول برصيد 6 نقاط.</p>
<p>أسدل الستار على منافسات بطولة النخبة تحت 14 سنة بمنطقة القاهرة لكرة السلة، بعد إقامة ست مباريات جمعت أربعة فرق هي ريباوند، ومدينة نصر، ووادي دجلة شيراتون، والطيران، في دورة مجمعة لتحديد بطل النخبة.</p>
<p>وجاء التتويج من نصيب فريق ريباوند، الذي قدم مشواراً مميزاً ونجح في الفوز بمبارياته الثلاث أمام الطيران ومدينة نصر ووادي دجلة شيراتون، ليؤكد أحقيته باللقب دون انتظار حسابات النتائج الأخرى.</p>
<h2>ريباوند.. بطل بالعلامة الكاملة</h2>
<p>بدأ ريباوند مشواره بانتصار كبير على الطيران بنتيجة 50–17، قبل أن يخوض مواجهة قوية أمام مدينة نصر، حسمها بفارق نقطة واحدة بنتيجة 38–37، في واحدة من أكثر مباريات البطولة إثارة.</p>
<p>وفي المواجهة الأخيرة، التقى ريباوند مع وادي دجلة شيراتون في مباراة حملت أهمية كبيرة في تحديد بطل المسابقة، ونجح في حسمها بنتيجة 51–41، ليؤكد تفوقه ويحصد العلامة الكاملة بثلاثة انتصارات من ثلاث مباريات.</p>
<p>وسجل الفريق 139 نقطة، بينما استقبلت سلته 95 نقطة، بفارق إيجابي بلغ 44 نقطة، ليجمع 6 نقاط ويتصدر جدول الترتيب منفرداً.</p>
<p>ويُحسب للفريق قدرته على تحقيق الفوز في المباريات الثلاث، سواء في المواجهات التي شهدت فارقاً كبيراً أو اللقاءات التي حُسمت بفوارق ضئيلة، وهو ما يعكس أهمية التركيز والروح التنافسية طوال مشوار البطولة.</p>
<h2>مدينة نصر.. وصافة مستحقة ومنافسة قوية</h2>
<p>احتل فريق مدينة نصر المركز الثاني برصيد 5 نقاط، بعدما حقق انتصارين مقابل خسارة واحدة.</p>
<p>وافتتح الفريق مشواره بالفوز على وادي دجلة شيراتون بنتيجة 33–30، ثم خاض مواجهة قوية أمام ريباوند خسرها بفارق نقطة واحدة 37–38، قبل أن يختتم مبارياته بالفوز على الطيران بنتيجة 50–20.</p>
<p>وقدم مدينة نصر مستويات تنافسية جيدة، وأنهى البطولة برصيد 120 نقطة مسجلة مقابل 88 نقطة مستقبلة، وبفارق إيجابي بلغ 32 نقطة.</p>
<h2>وادي دجلة شيراتون.. المركز الثالث بعد منافسة قوية</h2>
<p>جاء وادي دجلة شيراتون في المركز الثالث برصيد 4 نقاط، بعد تحقيق فوز واحد مقابل خسارتين.</p>
<p>واستهل الفريق مبارياته بالخسارة أمام مدينة نصر بنتيجة 30–33، ثم استعاد توازنه بالفوز على الطيران بنتيجة 55–31، قبل أن يخوض المواجهة الختامية أمام ريباوند، والتي انتهت بفوز ريباوند 51–41.</p>
<p>وسجل وادي دجلة شيراتون 126 نقطة واستقبل 115 نقطة، بفارق إيجابي بلغ 11 نقطة.</p>
<h2>الطيران.. المشاركة والتحدي</h2>
<p>أنهى فريق الطيران البطولة في المركز الرابع برصيد 3 نقاط، بعدما خسر مبارياته الثلاث أمام ريباوند ومدينة نصر ووادي دجلة شيراتون.</p>
<p>ورغم صعوبة النتائج، تظل المشاركة في مثل هذه المنافسات فرصة مهمة للاعبين لاكتساب الخبرات والاحتكاك بمستويات مختلفة، والعمل على تطوير الأداء استعداداً للاستحقاقات المقبلة.</p>
<h2>الأجهزة الفنية.. بصمة المدربين في المنافسة</h2>
<p>شهدت البطولة مشاركة عدد من الأجهزة الفنية التي قادت فرقها خلال مشوار المنافسة، ومن بينهم:</p>
<ul>
<li>كابتن لؤي – المدير الفني لفريق ريباوند، بطل البطولة.</li>
<li>كابتن محمد عيسى – المدير الفني لفريق مدينة نصر، صاحب المركز الثاني.</li>
<li>كابتن محمد فهد – المدير الفني لفريق وادي دجلة شيراتون، صاحب المركز الثالث.</li>
</ul>
<p>وتستحق الأجهزة الفنية واللاعبون التقدير على ما قدموه من جهد خلال المنافسات، في مرحلة عمرية تمثل أهمية كبيرة في بناء المواهب وإعداد أجيال المستقبل لكرة السلة.</p>
<h2>جدول الترتيب النهائي</h2>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;text-align:center">
<thead><tr><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">الترتيب</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">الفريق</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">فوز</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">خسارة</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">النقاط</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">له</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">عليه</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">الفارق</th></tr></thead>
<tbody>
<tr><td style="border:1px solid #ddd;padding:7px">🥇 1</td><td style="border:1px solid #ddd;padding:7px"><a href="st-270.html">ريباوند</a></td><td style="border:1px solid #ddd;padding:7px">3</td><td style="border:1px solid #ddd;padding:7px">0</td><td style="border:1px solid #ddd;padding:7px"><b>6</b></td><td style="border:1px solid #ddd;padding:7px">139</td><td style="border:1px solid #ddd;padding:7px">95</td><td style="border:1px solid #ddd;padding:7px">+44</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">🥈 2</td><td style="border:1px solid #ddd;padding:7px">مدينة نصر</td><td style="border:1px solid #ddd;padding:7px">2</td><td style="border:1px solid #ddd;padding:7px">1</td><td style="border:1px solid #ddd;padding:7px"><b>5</b></td><td style="border:1px solid #ddd;padding:7px">120</td><td style="border:1px solid #ddd;padding:7px">88</td><td style="border:1px solid #ddd;padding:7px">+32</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">🥉 3</td><td style="border:1px solid #ddd;padding:7px">وادي دجلة شيراتون</td><td style="border:1px solid #ddd;padding:7px">1</td><td style="border:1px solid #ddd;padding:7px">2</td><td style="border:1px solid #ddd;padding:7px"><b>4</b></td><td style="border:1px solid #ddd;padding:7px">126</td><td style="border:1px solid #ddd;padding:7px">115</td><td style="border:1px solid #ddd;padding:7px">+11</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">4</td><td style="border:1px solid #ddd;padding:7px">الطيران</td><td style="border:1px solid #ddd;padding:7px">0</td><td style="border:1px solid #ddd;padding:7px">3</td><td style="border:1px solid #ddd;padding:7px"><b>3</b></td><td style="border:1px solid #ddd;padding:7px">68</td><td style="border:1px solid #ddd;padding:7px">155</td><td style="border:1px solid #ddd;padding:7px">-87</td></tr>
</tbody></table></div>
<p class="src">نظام احتساب النقاط: نقطتان للفوز ونقطة واحدة للخسارة.</p>
<h2>نتائج المباريات الست</h2>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;text-align:center">
<thead><tr><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">المباراة</th><th style="border:1px solid #ddd;padding:8px;background:#1B2A41;color:#fff">النتيجة</th></tr></thead>
<tbody>
<tr><td style="border:1px solid #ddd;padding:7px">ريباوند × الطيران</td><td style="border:1px solid #ddd;padding:7px">50–17</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">مدينة نصر × وادي دجلة شيراتون</td><td style="border:1px solid #ddd;padding:7px">33–30</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">ريباوند × مدينة نصر</td><td style="border:1px solid #ddd;padding:7px">38–37</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">وادي دجلة شيراتون × الطيران</td><td style="border:1px solid #ddd;padding:7px">55–31</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">مدينة نصر × الطيران</td><td style="border:1px solid #ddd;padding:7px">50–20</td></tr>
<tr><td style="border:1px solid #ddd;padding:7px">ريباوند × وادي دجلة شيراتون</td><td style="border:1px solid #ddd;padding:7px">51–41</td></tr>
</tbody></table></div>
<h2>ريباوند.. يستحق اللقب عن جدارة</h2>
<p>لم تكن بطولة ريباوند مجرد صدارة في جدول الترتيب، بل كانت رحلة بثلاثة انتصارات أمام المنافسين الثلاثة، وأداء جماعياً قاده الجهاز الفني بقيادة كابتن لؤي، ليحصد الفريق لقب النخبة تحت 14 سنة بمنطقة القاهرة لكرة السلة.</p>
<p>ومع عدم وجود تعادل في النقاط بين الفرق، جاء الترتيب النهائي واضحاً وفق عدد النقاط، دون الحاجة إلى الاحتكام لفارق النقاط المسجلة والمستقبلة.</p>
<p>تهنئة لفريق ريباوند وجهازه الفني ولاعبيه وجماهيره على التتويج باللقب، مع تمنياتنا لجميع الفرق بمزيد من النجاح والتطور في المنافسات القادمة.</p>
<p class="src"><em>Egy Basketball – نرصد كرة السلة المصرية من الملعب إلى منصات التتويج.</em></p>
<p class="ht">روابط: <a href="st-270.html">مرحلة نهائي دوري النخبة تحت ١٤ سنة</a> · <a href="c-u14-boys.html">بطولة منطقة القاهرة تحت ١٤ سنة</a></p>
</div>
"""


def main():
    dry = "--dry" in sys.argv
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cols = [r[1] for r in cur.execute("pragma table_info(news)")]
    row = dict(slug=SLUG, title_ar=TITLE, summary_ar=SUMMARY, body_html=BODY,
               image=IMAGE, image_w=1280, image_h=853,
               image_alt="بوستر الاتحاد الرسمي لريباوند بطل النخبة تحت ١٤ سنة — منطقة القاهرة",
               published_on="2026-12-19",
               source_note="النص من المستخدم، والأرقام مطابقة لقاعدة بيانات الموقع وبوستر الاتحاد الرسمي",
               status="published")
    row = {k: v for k, v in row.items() if k in cols}
    if dry:
        print("dry: would upsert", SLUG, "keys", sorted(row))
        return
    keys = ",".join(row)
    ph = ",".join("?" * len(row))
    cur.execute("insert or replace into news (%s) values (%s)" % (keys, ph), list(row.values()))
    con.commit()
    print("news row written:", SLUG)


if __name__ == "__main__":
    main()
