#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""English twin of every box-score page: en/p/box-<match_id>.html.

Built from the Arabic page that box_score_pages.py writes, so both languages always show the
same numbers: the fixed labels are translated, player names come from the sheet's own English
names (box_scores.name_en), team names from names_en, and nothing else is touched. Each pair
gets hreflang alternates and both URLs go into sitemap-pages.xml.

Usage: box_pages_en.py [ROOT]
"""
import html
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'

LABELS = {
    'المباريات': 'Matches', 'الرئيسية': 'Home', 'الأخبار': 'News', 'النتائج': 'Results',
    'الترتيب': 'Standings', 'الفرق': 'Teams', 'الأندية': 'Clubs', 'البطولات': 'Competitions',
    'نتيجة الأرباع': 'Quarter scores', 'الفريق': 'Team', 'الربع 1': 'Q1', 'الربع 2': 'Q2',
    'الربع 3': 'Q3', 'الربع 4': 'Q4', 'المجموع': 'Total',
    'التسجيل والدقائق': 'Scoring and minutes', 'اللاعب': 'Player', 'الرقم': 'No',
    'دقائق': 'Min', 'رميات الميدان': 'Field goals', 'رميتان': '2 points', 'ثلاثيات': '3 points',
    'رميات حرة': 'Free throws', 'نقاط': 'PTS', 'ت/م': 'M/A',
    'لم يشارك': 'Did not play', 'الجهاز الفني': 'Team/Coach',
    'الريباوند والتمريرات والأخطاء': 'Rebounds, assists and fouls', 'ريباوند': 'Rebounds',
    'تمريرات وسرقات': 'Assists and steals', 'أخطاء': 'Fouls', 'هجوم': 'OR', 'دفاع': 'DR',
    'مجموع': 'TOT', 'تمريرات': 'AST', 'مفقودة': 'TO', 'سرقات': 'ST', 'صد': 'BS',
    'له': 'PF', 'عليه': 'FD', 'الترتيب': 'Rank',
    'إحصائيات الفريقين': 'Team totals', 'البند': 'Item',
    'نقاط من مفقودة الخصم': 'Points from turnovers', 'نقاط من داخل المنطقة': 'Points in the paint',
    'نقاط الفرصة الثانية': 'Second chance points', 'نقاط الهجمة السريعة': 'Fast break points',
    'نقاط الهجمة السريعة من مفقودة': 'Fast break points from turnovers', 'نقاط البدلاء': 'Bench points',
    'أكبر تقدم': 'Biggest lead', 'أكبر سلسلة نقاط': 'Biggest scoring run',
    'نقاط لكل استحواذ': 'Points per possession', 'مدة التقدم': 'Time with lead',
    'تغييرات التقدم': 'Lead changes', 'مرات التعادل': 'Times tied',
    'كل المباريات': 'All matches', 'الأرقام من ورقة الإحصاء الرسمية ·': 'Official box score ·',
    'مدة المباراة:': 'Game duration:', 'وقت التقرير:': 'Report generated:', 'ملاحظة المصدر:': 'Source note:',    'الترتيب بالكفاءة، وعند التعادل: النقاط، ثم الريباوند، ثم دقايق اللعب، ثم رقم القميص.':
        'Ranked by efficiency; ties broken by points, then rebounds, then minutes played, then jersey number.',
    'MVP الماتش': 'Match MVP', 'أفضل ٥ لاعبات في كل فريق': 'Top 5 players per team',
    'كفاءة': 'EFF', 'أسيست': 'AST', 'رقم': 'No', 'اللاعبة': 'Player',
}

CAPTAIN = ('(ك)', '(c)')
NOTE_EN = ('Numbers are copied exactly from the official Egyptian Basketball Federation box score, '
           'including its totals line. Latin spellings are kept as printed on the sheet. '
           '★ starter · (c) captain.')
MO = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
      'October', 'November', 'December']
WD = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
AR_MO = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'مايو': 5, 'يونيو': 6, 'يوليو': 7,
         'أغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10, 'نوفمبر': 11, 'ديسمبر': 12}
AR_WD = {'الاثنين': 0, 'الثلاثاء': 1, 'الأربعاء': 2, 'الخميس': 3, 'الجمعة': 4, 'السبت': 5, 'الأحد': 6}


def main():
    CAP = ('(ك)', '(c)')
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    name_en = {}
    # the newest sheet's Latin spelling wins: an older sheet's OCR slip must not override it
    for r in db.execute("select name_ar, name_en from box_scores where name_en is not null and name_en<>'' "
                        "order by match_id desc"):
        name_en.setdefault(r['name_ar'], r['name_en'])
    for r in db.execute("select full_name_ar, full_name_en from players where full_name_en is not null and full_name_en<>''"):
        name_en[r['full_name_ar']] = r['full_name_en']   # canonical player record wins outright
    tour_en = {}
    for r in db.execute("select name_ar, name_en from names_en where kind='tournament' and name_en is not null and name_en<>''"):
        tour_en.setdefault(r['name_ar'], r['name_en'])
    team_en = {}
    for r in db.execute("select name_ar, name_en from names_en where kind='team' and name_en is not null and name_en<>''"):
        team_en.setdefault(r['name_ar'], r['name_en'])
    mids = [r['match_id'] for r in db.execute('SELECT DISTINCT match_id FROM box_scores ORDER BY match_id')]
    made = []
    for mid in mids:
        src = os.path.join(ROOT, 'p', 'box-%d.html' % mid)
        if not os.path.exists(src):
            continue
        s = open(src, encoding='utf-8').read()
        h = s
        # names first (longest first so a short name never eats a longer one)
        for ar in sorted(set(list(name_en) + list(team_en) + list(tour_en)), key=len, reverse=True):
            en = name_en.get(ar) or team_en.get(ar) or tour_en.get(ar)
            if ar in h:
                h = h.replace(html.escape(ar), html.escape(en, quote=False)).replace(ar, en)
        # date/time line:  الثلاثاء 22 ديسمبر 2026 · 1:30 م
        def datefix(m):
            wd, d, mo, y, tm, suf = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), m.group(6)
            return '%s %s %s %s · %s %s' % (WD[AR_WD.get(wd, 0)], d, MO[AR_MO.get(mo, 1)], y, tm,
                                            'PM' if suf == 'م' else 'AM')
        h = re.sub(r'(الاثنين|الثلاثاء|الأربعاء|الخميس|الجمعة|السبت|الأحد)\s+(\d{1,2})\s+(\S+)\s+(\d{4})\s+·\s+(\d{1,2}:\d{2})\s+(م|ص)', datefix, h)
        # stats-block title "X — إحصائيات اللاعبين"
        h = h.replace('— إحصائيات اللاعبين', '— player stats')
        # team/coach line
        h = re.sub(r'أخطاء الجهاز:\s*([^<]*)·\s*ريباوند:\s*([^<]*)', r'Team fouls: \1 · Team rebounds: \2', h)
        # self-check sentence
        h = re.sub(r'✔ مجموع نقاط اللاعبين مطابق لسطر المجموع في الورقة:\s*([^<.]*)\.',
                   lambda m: '✔ Player points add up to the sheet totals: %s.' % m.group(1).replace('·', '·'), h)
        # head: title + description in English
        row = db.execute('''SELECT m.match_date, m.match_time, ta.name_ar ta, tb.name_ar tb, t.name_ar tn
                            FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
                            JOIN tournaments t ON t.id=m.tournament_id WHERE m.id=?''', (mid,)).fetchone()
        if row:
            ta = team_en.get(row['ta'], row['ta']); tb = team_en.get(row['tb'], row['tb'])
            tn = team_en.get(row['tn'], row['tn'])
            _te = db.execute("select name_en from names_en where kind='tournament' and name_ar=? and name_en is not null limit 1", (row['tn'],)).fetchone()
            if _te:
                tn = _te['name_en']
            title = '%s vs %s — full box score | Egy Basketball' % (ta, tb)
            desc = ('Full player box score for %s vs %s (%s): points, shooting, rebounds, assists, '
                    'fouls and efficiency, as printed on the official sheet.' % (ta, tb, tn))
            h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, h, flags=re.S)
            h = re.sub(r'<meta name="description" content="[^"]*"',
                       '<meta name="description" content="%s"' % desc, h, count=1)
            h = re.sub(r'<meta property="og:title" content="[^"]*"',
                       '<meta property="og:title" content="%s"' % title, h, count=1)
            h = re.sub(r'<meta property="og:description" content="[^"]*"',
                       '<meta property="og:description" content="%s"' % desc, h, count=1)
            h = re.sub(r'<meta name="twitter:description" content="[^"]*"',
                       '<meta name="twitter:description" content="%s"' % desc, h, count=1)
            h = re.sub(r'<meta name="twitter:title" content="[^"]*"',
                       '<meta name="twitter:title" content="%s"' % title, h, count=1)
        # stage/tournament phrases that are not in names_en
        for ar, en in (('المرحلة الترتيبية الأولى', 'first placement round'),
                       ('المرحلة الترتيبية الثانية', 'second placement round'),
                       ('الدورة المجمعة الأولى', 'first round robin'), ('الدورة المجمعة الثانية', 'second round robin'),
                       ('الأدوار الإقصائية', 'knockout rounds'), ('الدور النهائي', 'final'),
                       ('النهائيات', 'finals'), ('مباريات المرحلة الترتيبية', 'placement round matches'),
                       ('مباريات مرحلة ١٦ سنة ناشئات', 'U16 girls stage matches'),
                       ('الدوري الممتاز رجال', 'Men Premier League'), ('دوري أليانز', 'Allianz League')):
            h = h.replace(ar, en)
        # tie-break rule line (owner-approved, 26 Dec 2026)
        h = re.sub(r'<p class="tb-note"[^>]*>.*?</p>',
                   '<p class="tb-note" style="color:#666;font-size:13px;margin:0 0 8px">Ranked by '
                   'efficiency; ties broken by points, then rebounds, then minutes played, then jersey '
                   'number.</p>', h, flags=re.S)
        # source note + legend
        h = re.sub(r'الأرقام منقولة كما وردت[^<]*', NOTE_EN, h)
        h = re.sub(r'★\s*أساسي\s*·\s*\(ك\)\s*كابتن\.?', '★ starter · (c) captain.', h)
        h = h.replace('أساسي', 'starter').replace('كابتن', 'captain')
        h = re.sub(r'أخطاء الجهاز', 'Team fouls', h)
        h = re.sub(r'ريباوند', 'Team rebounds', h)
        h = h.replace('الحكام', 'Officials').replace('الحضور', 'Attendance')
        h = re.sub(r'مجموع نقاط اللاعبين مطابق لسطر[^<]*', 'Player points add up to the sheet totals.', h)
        # JSON-LD in English
        h = re.sub(r'<script type="application/ld\+json">.*?</script>',
                   lambda m: '<script type="application/ld+json">{"@context": "https://schema.org", '
                             '"@type": "WebPage", "name": "%s", "inLanguage": "en", "url": "%s/en/p/box-%d.html"}'
                             '</script>' % (html.escape(title, quote=True), SITE, mid) if row else m.group(0), h, flags=re.S)
        _gn = db.execute('select game_no from box_match_meta where match_id=?', (mid,)).fetchone()
        _rib = 'U16 girls stage · %s%s' % (tn if row else '',
                                           (' · Game %s' % _gn['game_no']) if _gn and _gn['game_no'] else '')
        h = re.sub(r'<div class="ribbon">[^<]*</div>',
                   '<div class="ribbon">%s</div>' % html.escape(_rib, quote=False), h, count=1)
        h = re.sub(r'<div class="ribbon">[^<]*</div>',
                   lambda m: m.group(0), h, count=1)
        h = h.replace('الRebound والتمريرات والأخطاء', 'Rebounds, assists and fouls')
        h = h.replace('الأرقام من ورقة الإحصاء الرسمية', 'Official box score')
        for ar, en in LABELS.items():
            h = h.replace('>%s<' % html.escape(ar), '>%s<' % en).replace('>%s<' % ar, '>%s<' % en)
        # nav: LTR order, Home first, Standings not Rank
        def fix_nav(m):
            inner = m.group(1)
            pairs = re.findall(r'<a href="([^"]+)">([^<]+)</a>', inner)
            labels = {'Home': 'Home', 'News': 'News', 'Matches': 'Matches', 'Results': 'Results',
                      'Rank': 'Standings', 'Standings': 'Standings', 'Teams': 'Teams',
                      'Clubs': 'Clubs', 'Competitions': 'Competitions'}
            out = ''.join('<a href="%s">%s</a>' % (h, labels.get(t.strip(), t.strip())) for h, t in pairs)
            return '<nav class="nav" dir="ltr"><div>%s</div></nav>' % out
        h = re.sub(r'<nav class="nav"[^>]*><div>(.*?)</div></nav>', fix_nav, h, flags=re.S)
        # chrome
        h = h.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">')
        h = h.replace('direction:rtl', 'direction:ltr')
        # canonical + hreflang
        h = re.sub(r'<link rel="canonical" href="[^"]*">',
                   '<link rel="canonical" href="%s/en/p/box-%d.html">\n'
                   '<link rel="alternate" hreflang="ar" href="%s/p/box-%d.html">\n'
                   '<link rel="alternate" hreflang="en" href="%s/en/p/box-%d.html">\n'
                   '<link rel="alternate" hreflang="x-default" href="%s/p/box-%d.html">'
                   % (SITE, mid, SITE, mid, SITE, mid, SITE, mid), h, count=1)
        h = h.replace('(ك)', '(c)')   # captain marker, Arabic on the source page
        os.makedirs(os.path.join(ROOT, 'en', 'p'), exist_ok=True)
        open(os.path.join(ROOT, 'en', 'p', 'box-%d.html' % mid), 'w', encoding='utf-8').write(h)
        # Arabic side: add the alternate pair if missing
        a = s
        if 'hreflang="en"' not in a:
            a = re.sub(r'(<link rel="canonical" href="%s/p/box-%d.html">)' % (SITE, mid),
                       r'\1\n<link rel="alternate" hreflang="ar" href="%s/p/box-%d.html">\n'
                       '<link rel="alternate" hreflang="en" href="%s/en/p/box-%d.html">\n'
                       '<link rel="alternate" hreflang="x-default" href="%s/p/box-%d.html">'
                       % (SITE, mid, SITE, mid, SITE, mid), a, count=1)
            open(src, 'w', encoding='utf-8').write(a)
        made.append(mid)
        left = sorted(set(re.findall(r'[\u0600-\u06FF]{3,}(?:\s+[\u0600-\u06FF]{3,})*', h)))
        print('en/p/box-%d.html' % mid, '| arabic left:', len(left), left[:6])
    print('pages', len(made))


if __name__ == '__main__':
    main()
