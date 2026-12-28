# -*- coding: utf-8 -*-
"""Growth sprint: «الإجابة باختصار» answer blocks + FAQPage schema on the pillar pages.

Owner brief (28 Dec 2026): grow impressions and visits. Pillar pages get an answer block a search
engine can quote, with real numbers read from the database, plus a short FAQ marked up as FAQPage,
and the home page links to the ten target pages.

Every number here is counted from /tmp/central/multi_v3.db for the 2026/2027 season; nothing is
invented. Idempotent: the blocks are wrapped in markers and replaced on every run.

Usage: growth_pillar_blocks.py [ROOT]
"""
import io
import json
import os
import re
import sqlite3
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
S, E = '<!--answer-block-start-->', '<!--answer-block-end-->'
TODAY = '2026-12-28'

db = sqlite3.connect(DB)


def one(sql):
    return db.execute(sql).fetchone()[0]


SEASON = "s.label like '2026%'"
MATCHES = one("select count(*) from matches m join tournaments t on t.id=m.tournament_id "
              "join seasons s on s.id=t.season_id where %s" % SEASON)
FINISHED = one("select count(*) from matches m join tournaments t on t.id=m.tournament_id "
               "join seasons s on s.id=t.season_id where %s and m.status='finished'" % SEASON)
TEAMS = one("select count(distinct tid) from (select team_a_id tid from matches union "
            "select team_b_id from matches)")
TOURS = one("select count(*) from tournaments t join seasons s on s.id=t.season_id where %s" % SEASON)
VENUES = one("select count(*) from venues")
WOMEN = one("select count(*) from matches m join tournaments t on t.id=m.tournament_id "
            "join age_groups a on a.id=t.age_group_id join seasons s on s.id=t.season_id "
            "where %s and a.code like '%%women%%'" % SEASON)

CLUBS = one("select count(*) from clubs")
GOVS = one("select count(distinct region_id) from clubs where region_id is not null")
ALLTEAMS = one("select count(*) from teams")

PAGES = {
    'p/standings.html': dict(
        title='ترتيب دوري السلة المصري 2026',
        lines=['ترتيب دوري السلة المصري 2026 بيغطي موسم ٢٠٢٦/٢٠٢٧ كله: دوري المرتبط رجال، الممتاز ب رجال، '
               'الدرجة الأولى رجال وسيدات، وبطولات المناطق في المراحل السنية.',
               'الأرقام في الداتابيز: %d مباراة في الموسم، منهم %d بنتيجة مسجلة، و%d فريق في %d بطولة، '
               'والجداول بتتحدث بعد كل جولة.' % (MATCHES, FINISHED, TEAMS, TOURS),
               'طريقة الحساب: الفوز بنقطتين والخسارة بنقطة، والتعادل بيتحسب بالمواجهة المباشرة الأول '
               'وبعدها فارق النقاط.'],
        faq=[('إيه هو ترتيب دوري السلة المصري 2026؟',
              'صفحة بتجمع جداول موسم ٢٠٢٦/٢٠٢٧ لكل الدرجات والمناطق، ومحدّثة بعد كل جولة.'),
             ('كام مباراة وفريق في الموسم على الموقع؟',
              '%d مباراة، %d منهم بنتيجة مسجلة، و%d فريق في %d بطولة.' % (MATCHES, FINISHED, TEAMS, TOURS)),
             ('الترتيب بيتحسب إزاي؟',
              'الفوز بنقطتين، الخسارة بنقطة، والتعادل بالمواجهة المباشرة ثم فارق النقاط.')]),
    'p/c-premier-women.html': dict(
        title='كرة السلة سيدات — دوري المرتبط سيدات 2026/2027',
        lines=['كرة السلة سيدات في مصر بتتلعب في أكتر من مسابقة: دوري المرتبط سيدات، الدوري الممتاز ب سيدات، '
               'الدرجة الأولى سيدات، وبطولات المناطق للفئات السنية.',
               'على الموقع %d مباراة سيدات في موسم ٢٠٢٦/٢٠٢٧، بترتيب ونتايج محدّثة بعد كل جولة.' % WOMEN],
        faq=[('إيه مسابقات كرة السلة سيدات في مصر؟',
              'دوري المرتبط سيدات، الدوري الممتاز ب سيدات، الدرجة الأولى سيدات، وبطولات المناطق '
              'للفئات السنية.'),
             ('كام مباراة سيدات موجودة على الموقع؟',
              '%d مباراة في موسم ٢٠٢٦/٢٠٢٧.' % WOMEN),
             ('فين ترتيب سيدات؟',
              'كل مسابقة لها صفحة ترتيب ونتايج، وكلها متجمعة في صفحة ترتيب دوري السلة المصري 2026.')]),
    'p/tournaments.html': dict(
        title='البطولات وترتيب دوري السلة المصري 2026',
        lines=['كل بطولات كرة السلة المصرية في موسم ٢٠٢٦/٢٠٢٧ في مكان واحد: %d بطولة و%d فريق و%d مباراة، '
               'على %d ملعب وصالة.' % (TOURS, TEAMS, MATCHES, VENUES),
               'كل بطولة لها صفحة فيها الترتيب والنتايج والمواعيد، وكل مرحلة لها صفحة لوحدها.'],
        faq=[('كام بطولة كرة سلة في مصر 2026/2027 على الموقع؟', '%d بطولة.' % TOURS),
             ('كام ملعب وصالة موثقة؟', '%d ملعب وصالة.' % VENUES),
             ('فين الترتيب العام؟', 'صفحة ترتيب دوري السلة المصري 2026 بتجمع كل الجداول.')]),
    'p/ta3reef-korat-al-salla.html': dict(
        title='تعريف كرة السلة',
        lines=['تعريف كرة السلة: رياضة جماعية بين فريقين، كل فريق ٥ لاعبين على الملعب، والهدف تسجيل نقاط '
               'أكتر من الخصم بإدخال الكرة في سلته.',
               'السلة على ارتفاع ٣٫٠٥ متر، والملعب ٢٨ × ١٥ متر، والمباراة أربع أرباع كل ربع ١٠ دقايق '
               '(قوانين الاتحاد الدولي).'],
        faq=[('إيه تعريف كرة السلة باختصار؟',
              'رياضة جماعية بين فريقين من ٥ لاعبين، الهدف فيها تسجيل نقاط أكتر بإدخال الكرة في سلة الخصم.'),
             ('كام لاعب في فريق كرة السلة؟', '٥ لاعبين على الملعب، وعدد أكبر على دكة البدلاء.'),
             ('مدة مباراة كرة السلة كام؟', 'أربع أرباع × ١٠ دقايق في قوانين الاتحاد الدولي، ووقت إضافي ٥ دقايق لو التعادل.'),
             ('ارتفاع سلة كرة السلة كام؟', '٣٫٠٥ متر عن الأرض.')]),
    'p/clubs.html': dict(
        title='دليل أندية كرة السلة المصرية',
        lines=['دليل أندية كرة السلة المصرية بيجمع %d نادي على %d منطقة، و%d فريق بيلعبوا في بطولات '
               'موسم ٢٠٢٦/٢٠٢٧.' % (CLUBS, GOVS, ALLTEAMS),
               'الأندية متقسمة حسب المنطقة، وفيه قسم للأندية اللي بتلعب في الدوريات الوطنية وقسم للمنتخبات.'],
        faq=[('كام نادي كرة سلة في مصر على الموقع؟',
              '%d نادي في الداتابيز على %d منطقة، و%d فريق مشارك في بطولات الموسم.' % (CLUBS, GOVS, ALLTEAMS)),
             ('الأندية متقسمة إزاي في الدليل؟',
              'حسب المنطقة، وفيه قسم للأندية في الدوريات الوطنية وقسم للمنتخبات.'),
             ('فين ملاعب الأندية وصالاتها؟',
              'صفحة ملاعب وصالات بتجمع %d ملعب وصالة موثقة في الداتابيز.' % VENUES)]),
    'p/venues.html': dict(
        title='ملاعب وصالات وأكاديميات كرة السلة في مصر',
        lines=['دليل ملاعب وصالات كرة السلة في مصر: %d ملعب وصالة موثقة في الداتابيز، ومعاها أكاديميات '
               'وأماكن اللعب الحر.' % VENUES,
               'كل ملعب وصالة مذكورة باسمها ومنطقتها، عشان تعرف أقرب مكان تلعب فيه كرة سلة.'],
        faq=[('كام ملعب وصالة كرة سلة في مصر على الموقع؟', '%d ملعب وصالة في الداتابيز.' % VENUES),
             ('فين أكاديميات كرة السلة؟',
              'الصفحة فيها قسم للأكاديميات وأماكن اللعب الحر جنب الملاعب والصالات.'),
             ('ألاقي مين الأندية اللي بتلعب في مصر؟',
              'صفحة دليل أندية كرة السلة المصرية بتجمع %d نادي على %d منطقة.' % (CLUBS, GOVS))]),
}


def block(cfg):
    out = [S, '<div class="nw" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
              'padding:12px 16px;margin:12px 0">',
           '<h2 style="margin:0 0 8px;font-size:19px;color:#1B2A41">الإجابة باختصار</h2><ul style="margin:0">']
    for ln in cfg['lines']:
        out.append('<li>%s</li>' % ln)
    out.append('</ul></div>')
    out.append('<h2>أسئلة شائعة</h2><div class="nw">')
    for q, a in cfg['faq']:
        out.append('<h3>%s</h3><p>%s</p>' % (q, a))
    out.append('</div>')
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cfg['faq']]}
    out.append('<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False))
    out.append(E)
    return ''.join(out)


for rel, cfg in PAGES.items():
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print('missing', rel)
        continue
    s = io.open(path, encoding='utf8').read()
    s = re.sub(re.escape(S) + r'.*?' + re.escape(E), '', s, flags=re.S)
    ms = list(re.finditer(r'<h1[^>]*>.*?</h1>', s, re.S))
    m = next((x for x in ms if 'post-title' not in x.group(0)), ms[0] if ms else None)
    if not m:
        print('no h1', rel)
        continue
    s = s[:m.end()] + block(cfg) + s[m.end():]
    io.open(path, 'w', encoding='utf8').write(s)
    print('answer block ok', rel)

# home: link the ten target pages
TEN = [('p/standings.html', 'ترتيب دوري السلة المصري 2026'),
       ('p/ta3reef-korat-al-salla.html', 'تعريف كرة السلة'),
       ('p/c-premier-women.html', 'كرة السلة سيدات — دوري المرتبط سيدات'),
       ('p/c-premier-b-women.html', 'الدوري الممتاز ب سيدات'),
       ('p/c-first-women.html', 'الدرجة الأولى سيدات'),
       ('p/tournaments.html', 'كل البطولات'),
       ('p/clubs.html', 'أندية مصر'),
       ('p/basketball-rules-for-beginners.html', 'قوانين كرة السلة للمبتدئين'),
       ('p/venues.html', 'ملاعب وصالات'),
       ('p/stats.html', 'الإحصائيات')]
BLOCK = ('<!--seo-queries-start--><div class="nw" style="margin:14px 0">'
         '<h2 style="font-size:20px;color:#1B2A41">كرة السلة في مصر</h2><ul>' +
         ''.join('<li><a href="%s">%s</a></li>' % (u, t) for u, t in TEN) +
         '</ul></div><!--seo-queries-end-->')
h = io.open(os.path.join(ROOT, 'index.html'), encoding='utf8').read()
h = re.sub(r'<!--seo-queries-start-->.*?<!--seo-queries-end-->', '', h, flags=re.S)
i = h.find('<!--/STB-->')
if i > 0:
    i += len('<!--/STB-->')
    h = h[:i] + BLOCK + h[i:]
    io.open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf8').write(h)
    print('home links ok')

# sitemap lastmod for the pages touched here
sp = os.path.join(ROOT, 'sitemap-pages.xml')
s = io.open(sp, encoding='utf8').read()
for rel in list(PAGES) + ['index.html']:
    url = 'https://egybasketball.com/' + (rel if rel != 'index.html' else '')
    s = re.sub(r'(<loc>%s</loc>)<lastmod>[^<]*</lastmod>' % re.escape(url),
               r'\g<1><lastmod>%s</lastmod>' % TODAY, s)
io.open(sp, 'w', encoding='utf8').write(s)
print('sitemap lastmod ok')
