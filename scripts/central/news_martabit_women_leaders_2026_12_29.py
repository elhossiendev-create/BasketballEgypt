# -*- coding: utf-8 -*-
"""News article: the official season leaders of the Martabet women's league (competition 50118).

Numbers are the season totals the Egyptian Basketball Federation's own platform publishes on its Leaders
page for that competition (read 29 Dec 2026). The platform does not publish games played there, so this
page says so instead of inventing a per-game figure. Usage: news_martabit_women_leaders_2026_12_29.py [ROOT]
"""
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SLUG = 'martabit-women-leaders-2026-12-29'

TITLE = 'أرقام الموسم الرسمية لدوري المرتبط سيدات: Hager Amer أفضل لاعبة بـEF وهدافة البطولة.. وRadwa Alaa تتصدر الثلاثيات'
SUMMARY = ('الاتحاد المصري لكرة السلة ينشر أرقام موسم 2026/2027 لدوري المرتبط سيدات: Hager Amer (سبورتنج '
           'الإسكندرية) في القمة بـ384 EF و308 نقاط، وRadwa Alaa (مصر للتأمين) أكثر اللاعبات ثلاثيات بـ40.')

EFF = [('Hager Amer', 'سبورتنج الإسكندرية', '384'), ('Sara Massoud', 'الجزيرة', '344'),
       ('Hala Moustafa', 'سبورتنج الإسكندرية', '319'), ('Hanin Ahmed', 'البنك الأهلي', '315'),
       ('Jana Sayed', 'الزهور', '313'), ('Nour Ali', 'الأهلي', '312'),
       ('Radwa Alaa', 'مصر للتأمين', '299'), ('Nada El Ghayesh', 'مصر للتأمين', '245'),
       ('Huda Alaa', 'البنك الأهلي', '239'), ('Radwa Salem', 'الجزيرة', '225')]
PTS = [('Hager Amer', 'سبورتنج الإسكندرية', '308'), ('Nour Ali', 'الأهلي', '274'),
       ('Nada El Ghayesh', 'مصر للتأمين', '262'), ('Sara Massoud', 'الجزيرة', '242'),
       ('Hala Moustafa', 'سبورتنج الإسكندرية', '223'), ('Radwa Alaa', 'مصر للتأمين', '219'),
       ('Jana Sayed', 'الزهور', '218'), ('Laila Khaled', 'الزهور', '216'),
       ('Aliaa Khaled', 'هليوبوليس', '214'), ('Farida Mossad', 'مصر للتأمين', '211')]
TPM = [('Radwa Alaa', 'مصر للتأمين', '40'), ('Rana Abd-Elzaher', 'البنك الأهلي', '32'),
       ('Maya Sayed', 'الزهور', '29'), ('Nourhan Ahmed', 'سبورتنج الإسكندرية', '28'),
       ('Hager Amer', 'سبورتنج الإسكندرية', '28'), ('Nada El Ghayesh', 'مصر للتأمين', '27'),
       ('Nadine Salawi', 'الأهلي', '27'), ('Aya Magdy', 'السكة الحديد', '27'),
       ('Mariam Morad', 'الزهور', '27'), ('Shadw Salem', 'البنك الأهلي', '25')]


def table(title, rows, unit):
    out = ['<h2>%s</h2>' % title, '<table><thead><tr><th>#</th><th>اللاعبة</th><th>الفريق</th>'
           '<th>%s</th></tr></thead><tbody>' % unit]
    for i, (nm, tm, v) in enumerate(rows, 1):
        out.append('<tr><td>%d</td><td>%s</td><td>%s</td><td><b>%s</b></td></tr>' % (i, nm, tm, v))
    out.append('</tbody></table>')
    return ''.join(out)


BODY = ('<p>الاتحاد المصري لكرة السلة نشر أرقام موسم ٢٠٢٦/٢٠٢٧ الرسمية لدوري المرتبط سيدات، والقراءة واضحة: '
        'لاعبة واحدة جمعت الصدارة في حاجتين — <b>Hager Amer</b> لاعبة سبورتنج الإسكندرية هي الأعلى في '
        'تقييم الأداء (EF) بـ384 وأيضًا هدافة البطولة بـ308 نقاط، و<b>Radwa Alaa</b> لاعبة مصر للتأمين '
        'أكثر اللاعبات تسجيلًا للثلاثيات بـ40 ثلاثية.</p>'
        + table('أعلى تقييم أداء (EF)', EFF, 'EF')
        + table('هدافات البطولة', PTS, 'نقطة')
        + table('أكثر اللاعبات ثلاثيات', TPM, 'ثلاثية')
        + '<p>الأرقام دي مجاميع الموسم كاملة كما ينشرها الاتحاد على منصته الرسمية، '
          '<a href="https://ebl.web.geniussports.com/competitions/?WHurl=%2Fcompetition%2F50118%2Fleaders">صفحة '
          'Leaders لدوري المرتبط سيدات</a>. المنصة بتنشر المجاميع من غير عدد الماتشات لكل لاعبة، فمفيش هنا '
          'متوسط لكل مباراة — وأي جدول كامل بعدد الماتشات لكل لاعبة هايتنشر لما يتسحب box score كل مباريات '
          'البطولة.</p>'
          '<p>أرقام فريقك وماتشاته وترتيبه على <a href="c-premier-women.html">صفحة دوري المرتبط سيدات</a>، '
          'وكل صفحات الـbox score للماتشات اللي عندنا إحصاءها على <a href="stats.html">صفحة الإحصاءات</a>.</p>')

c = sqlite3.connect('/tmp/central/multi_v3.db')
c.execute("""insert into news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,
             published_on,source_note,status,label,keywords,jsonld)
             values(?,?,?,?,NULL,1200,630,NULL,'2026-12-29',NULL,'published',?,?,NULL)
             on conflict(slug) do update set title_ar=excluded.title_ar,summary_ar=excluded.summary_ar,
             body_html=excluded.body_html,published_on=excluded.published_on,status=excluded.status,
             label=excluded.label,keywords=excluded.keywords""",
          (SLUG, TITLE, SUMMARY, BODY, 'دوري المرتبط سيدات',
           'دوري المرتبط سيدات, EF, هدافة, ثلاثيات, Hager Amer, Radwa Alaa, موسم 2026/2027'))
c.commit()
print('news row ready:', SLUG)
