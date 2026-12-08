# -*- coding: utf-8 -*-
"""Four real news articles for the Alexandria 1-3 December 2026 results that were
showing up as bare result lines in the region news block. Re-runnable: INSERT OR REPLACE.
Data source: the Alexandria region results recorded in the site tables (matches 2325-2330,
4497-4502, 1380, 531) plus the official Alexandria files for the stage labels.
"""
import sqlite3, os

DB = '/tmp/central/multi_v3.db'
ROOT = '/tmp/gm'
c = sqlite3.connect(DB)
c.execute("""create table if not exists news(slug text primary key,title_ar text,summary_ar text,
body_html text,image text,image_w int,image_h int,image_alt text,published_on text,
source_note text,status text default 'published')""")
for col in ('label', 'keywords', 'jsonld'):
    try:
        c.execute("alter table news add column %s text" % col)
    except Exception:
        pass


def page(p, href=None, text=None):
    if href and os.path.exists(os.path.join(ROOT, 'p', href)):
        return '<a href="%s" style="color:#E8590C;font-weight:700">%s</a>' % (href, text)
    return text or p


BY = '<p class="dt">إعداد: الحسين محمود محمد</p>'
SRC = '<p class="src">المصدر: منطقة الإسكندرية لكرة السلة، النتائج المسجلة في جدول البطولة على الموقع.</p>'
TABLE_CSS = '<table style="width:100%;border-collapse:collapse;font-size:15px;margin:8px 0">'


def row(*cells):
    return '<tr>' + ''.join('<td style="border-bottom:1px solid #f2d9bf;padding:4px 6px">%s</td>' % x for x in cells) + '</tr>'


NEWS = []

# ---------------------------------------------------------------- 1) U20 girls
NEWS.append(dict(
    slug='alex-u20g-cluster1-2026-12-03',
    title_ar='سموحة تتصدر الدورة المجمعة الأولى شابات تحت 20 في الإسكندرية بثلاثة انتصارات',
    summary_ar='سموحة أنهت الدورة المجمعة الأولى في صدارة ترتيب شابات تحت 20 بثلاثة انتصارات من ثلاث مباريات، آخرها 79-64 على سبورتنج.',
    published_on='2026-12-03',
    image='alex-u20-women-standings-2026-12-07-poster.jpg',
    image_alt='ترتيب شابات تحت 20 في بطولة الإسكندرية',
    keywords='منطقة الإسكندرية, شابات تحت 20, سموحة, سبورتنج, الأوليمبي, الاتحاد السكندري',
    body_html=''.join([
        '<p class="dt">الخميس 3 ديسمبر 2026</p>',
        '<p>أنهى فريق سموحة الدورة المجمعة الأولى في بطولة الإسكندرية شابات تحت 20 سنة في الصدارة، بثلاثة انتصارات من ثلاث مباريات، بعد فوزه على سبورتنج 79-64 مساء الخميس 3 ديسمبر 2026.</p>',
        '<p>وكان سموحة قد فاز في الجولة الأولى على الاتحاد السكندري 75-48 يوم 1 ديسمبر، وفي الجولة الثانية على الأوليمبي 85-55 يوم 2 ديسمبر.</p>',
        '<p>وفي بقية مباريات الدورة، فاز سبورتنج على الأوليمبي 87-59 وعلى الاتحاد السكندري 75-63، وفاز الأوليمبي على الاتحاد السكندري 79-59 في الجولة الأخيرة.</p>',
        '<h2>الترتيب بعد الدورة</h2>',
        TABLE_CSS,
        row('<b>الفريق</b>', '<b>فوز</b>', '<b>خسارة</b>', '<b>له</b>', '<b>عليه</b>'),
        row(page('سموحة', 't-alex-smouha-u20-girls.html', 'سموحة'), '3', '0', '239', '167'),
        row(page('سبورتنج', 't-alex-sporting-u20-girls.html', 'سبورتنج'), '2', '1', '226', '201'),
        row(page('الأوليمبي', 't-alex-olympi-u20-girls.html', 'الأوليمبي'), '1', '2', '193', '231'),
        row(page('الاتحاد السكندري', 't-alex-ittihad-u20-girls.html', 'الاتحاد السكندري'), '0', '3', '170', '229'),
        '</table>',
        '<h2>النتائج بالكامل</h2>',
        TABLE_CSS,
        row('<b>التاريخ</b>', '<b>المباراة</b>', '<b>النتيجة</b>'),
        row('1 ديسمبر', 'سبورتنج × الأوليمبي', '87-59'),
        row('1 ديسمبر', 'سموحة × الاتحاد السكندري', '75-48'),
        row('2 ديسمبر', 'الأوليمبي × سموحة', '55-85'),
        row('2 ديسمبر', 'الاتحاد السكندري × سبورتنج', '63-75'),
        row('3 ديسمبر', 'الاتحاد السكندري × الأوليمبي', '59-79'),
        row('3 ديسمبر', 'سبورتنج × سموحة', '64-79'),
        '</table>',
        '<h2>In English</h2>',
        '<p>Smouha finished the first final-round cluster of the Alexandria U20 girls championship unbeaten at 3-0, beating Sporting 79-64 on 3 December 2026 after wins over Al Ittihad Alexandria 75-48 and Olympi 85-55. Sporting finished 2-1, Olympi 1-2 and Al Ittihad 0-3.</p>',
        '<p>' + page('', 's-alexandria-u20.html', 'بطولة الإسكندرية شابات تحت 20 سنة') + ' · ' +
        page('', 'st-95.html', 'جدول الدورة المجمعة الأولى') + ' · ' +
        page('', 'm-2330.html', 'تفاصيل مباراة سبورتنج وسموحة') + '</p>',
        BY, SRC,
    ])))

# ---------------------------------------------------------------- 2) U16 girls
NEWS.append(dict(
    slug='alex-u16g-pre-round1-2026-12-03',
    title_ar='الأوليمبي أ يفوز على سبورتنج أ 64-60 في أولى جولات قبل نهائي ناشئات 16 بالإسكندرية',
    summary_ar='الأوليمبي أ حسم قمة الجولة الأولى من الدور قبل النهائي لناشئات تحت 16 بالفوز على سبورتنج أ 64-60 يوم 3 ديسمبر.',
    published_on='2026-12-03',
    image='news-alex-u16g-2026-12-02.png',
    image_alt='ناشئات تحت 16 في بطولة الإسكندرية',
    keywords='منطقة الإسكندرية, ناشئات تحت 16, الأوليمبي, سبورتنج, سموحة, الاتحاد السكندري, النوبي العام, الجيش',
    body_html=''.join([
        '<p class="dt">الخميس 3 ديسمبر 2026</p>',
        '<p>فاز فريق الأوليمبي أ على سبورتنج أ 64-60 في الجولة الأولى من الدور قبل النهائي لبطولة الإسكندرية ناشئات تحت 16 سنة، يوم الخميس 3 ديسمبر 2026.</p>',
        '<p>المباراة كانت الأقرب في الجولة، وحُسمت بفارق أربع نقاط فقط، وهي أول نتيجة مسجلة في هذه الجولة على الموقع.</p>',
        '<p>وفي الجولة نفسها لم تُسجل بعد نتائج مباريات الاتحاد السكندري أ مع سموحة أ، والنوبي العام مع الاتحاد السكندري ب، وسبورتنج ب مع الجيش أ. سنضيفها فور توفرها من المصدر الرسمي، ولا نضع أي نتيجة غير مؤكدة.</p>',
        '<p>' + page('', 's-alexandria-u16.html', 'بطولة الإسكندرية ناشئات تحت 16 سنة') + ' · ' +
        page('', 'st-56.html', 'جدول الدور قبل النهائي') + ' · ' +
        page('', 'm-1380.html', 'تفاصيل مباراة الأوليمبي أ وسبورتنج أ') + '</p>',
        '<h2>In English</h2>',
        '<p>Olympi A beat Sporting A 64-60 on 3 December 2026 in the first round of the Alexandria U16 girls preliminary stage. The other three matches in that round have no confirmed results yet.</p>',
        BY, SRC,
    ])))

# ---------------------------------------------------------------- 3) U14 girls
NEWS.append(dict(
    slug='alex-u14g-placement-2026-12-03',
    title_ar='م.ش. سموحة أ يفوز على الجهاد 28-16 في مباريات تحديد المراكز ناشئات 14',
    summary_ar='م.ش. سموحة أ فاز على الجهاد 28-16 يوم 3 ديسمبر في مباريات تحديد المراكز ببطولة الإسكندرية ناشئات تحت 14 سنة.',
    published_on='2026-12-03',
    image='og-alex-ar.jpg',
    image_alt='بطولة الإسكندرية لكرة السلة',
    keywords='منطقة الإسكندرية, ناشئات تحت 14, م.ش. سموحة, الجهاد',
    body_html=''.join([
        '<p class="dt">الخميس 3 ديسمبر 2026</p>',
        '<p>فاز فريق م.ش. سموحة أ على الجهاد 28-16 يوم الخميس 3 ديسمبر 2026، في مباريات تحديد المراكز ببطولة الإسكندرية ناشئات تحت 14 سنة.</p>',
        '<p>المباراة كانت منخفضة النقاط من الطرفين، وحسمها م.ش. سموحة أ بفارق 12 نقطة.</p>',
        '<p>وباقي مباريات اليوم نفسه في هذه المرحلة لم تُسجل نتائجها بعد على الموقع، وسنضيفها فور تأكيدها من المصدر الرسمي.</p>',
        '<p>' + page('', 's-alexandria-u14.html', 'بطولة الإسكندرية ناشئات تحت 14 سنة') + ' · ' +
        page('', 'st-29.html', 'جدول مباريات هذه المرحلة') + ' · ' +
        page('', 'm-531.html', 'تفاصيل مباراة م.ش. سموحة أ والجهاد') + '</p>',
        '<h2>In English</h2>',
        '<p>Smouha Youth A beat El Gehad 28-16 on 3 December 2026 in the placement matches of the Alexandria U14 girls championship.</p>',
        BY, SRC,
    ])))

# ---------------------------------------------------------------- 4) U18 boys
NEWS.append(dict(
    slug='alex-u18b-cluster1-day1-2026-12-03',
    title_ar='الاتحاد السكندري يفتتح الدورة المجمعة الأولى ناشئين 18 بفوز 108-56 على الجياد أ',
    summary_ar='الاتحاد السكندري فاز على الجياد أ 108-56 في أول أيام الدورة المجمعة الأولى لنهائيات ناشئين تحت 18 بالإسكندرية، وسبورتنج أ فاز على سموحة 76-71.',
    published_on='2026-12-03',
    image='alex-u18-cluster1-results-2026-12.jpg',
    image_alt='نتائج الدورة المجمعة الأولى ناشئين تحت 18 بالإسكندرية',
    keywords='منطقة الإسكندرية, ناشئين تحت 18, الاتحاد السكندري, الجياد, سبورتنج, سموحة',
    body_html=''.join([
        '<p class="dt">الخميس 3 ديسمبر 2026</p>',
        '<p>افتتح فريق الاتحاد السكندري الدورة المجمعة الأولى في الدور النهائي لبطولة الإسكندرية ناشئين تحت 18 سنة بفوز كبير على الجياد أ بنتيجة 108-56، مساء الخميس 3 ديسمبر 2026.</p>',
        '<p>وفي المباراة الثانية في اليوم نفسه، فاز سبورتنج أ على سموحة 76-71.</p>',
        '<p>الدورة تقام بنظام المجموعة الواحدة من أربعة فرق هي الاتحاد السكندري وسبورتنج أ وسموحة والجياد أ، وتستمر حتى 5 ديسمبر. وقد نشرنا نتائج اليومين التاليين في خبر منفصل على الموقع.</p>',
        '<p>' + page('', 's-alexandria-u18.html', 'بطولة الإسكندرية ناشئين تحت 18 سنة') + ' · ' +
        page('', 'st-223.html', 'جدول الدورة المجمعة الأولى') + ' · ' +
        page('', 'm-4497.html', 'تفاصيل مباراة الاتحاد السكندري والجياد أ') + ' · ' +
        page('', 'news-alex-u18-cluster1-results-2026-12-05.html', 'نتائج اليومين التاليين') + '</p>',
        '<h2>In English</h2>',
        '<p>Al Ittihad Alexandria opened the first final-round cluster of the Alexandria U18 boys championship with a 108-56 win over El Geyad A on 3 December 2026. Sporting A beat Smouha 76-71 in the other game of the day.</p>',
        BY, SRC,
    ])))

for n in NEWS:
    c.execute("""insert or replace into news
      (slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,status,keywords,label)
      values(?,?,?,?,?,?,?,?,?,?, 'published', ?, ?)""",
              (n['slug'], n['title_ar'], n['summary_ar'], n['body_html'], n['image'], None, None,
               n['image_alt'], n['published_on'],
               'المصدر: منطقة الإسكندرية لكرة السلة، النتائج المسجلة في جدول البطولة على الموقع.',
               n['keywords'], 'news'))
c.commit()
print('news rows written:', len(NEWS))
for n in NEWS:
    print(' -', n['slug'], '| image exists:', os.path.exists(os.path.join(ROOT, 'img', n['image'])))
