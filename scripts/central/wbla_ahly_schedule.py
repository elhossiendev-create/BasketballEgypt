# -*- coding: utf-8 -*-
"""WBLA 2026: Al Ahly match-schedule page.
/p/wbla-2026-ahly-women-basketball-schedule.html — metadata supplied by the owner (8 Dec 2026).
The official timetable is not published: every date/time slot says «يُعلن قريبًا», nothing invented.
Idempotent. Usage: wbla_ahly_schedule.py ROOT
"""
import sys, re, html, json, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
sys.argv = [sys.argv[0], ROOT]
src = open('/tmp/central/news_pages.py', encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E = html.escape

SLUG = 'wbla-2026-ahly-women-basketball-schedule.html'
U = 'https://egybasketball.com/p/' + SLUG
HUB = 'wbla-2026.html'
IMG = 'ahly-wbla-2026-schedule.jpg'
T = 'جدول مباريات الأهلي في بطولة إفريقيا لكرة السلة سيدات 2026 | WBLA'
H1 = 'جدول مباريات الأهلي في بطولة إفريقيا لكرة السلة سيدات 2026'
D = ('جدول مباريات الأهلي في بطولة إفريقيا للأندية لكرة السلة سيدات 2026 WBLA، التي يستضيفها النادي الأهلي '
     'في صالة الأمير عبد الله الفيصل – الجزيرة بمقر النادي الأهلي بالجزيرة بالقاهرة، بمشاركة الأهلي حامل اللقب وممثل مصر الوحيد في البطولة.')
KW = ('بطولة إفريقيا لكرة السلة سيدات 2026, جدول مباريات الأهلي, جدول WBLA 2026, مباريات الأهلي سيدات, '
      'مواعيد مباريات الأهلي في إفريقيا, بطولة إفريقيا للأندية, كرة السلة المصرية, صالة الأمير عبد الله الفيصل – الجزيرة, '
      'الأهلي حامل اللقب, WBLA 2026 schedule')
ALT = 'جدول مباريات الأهلي في بطولة إفريقيا لكرة السلة سيدات 2026'
CAP = 'جدول مباريات الأهلي في بطولة إفريقيا للأندية لكرة السلة سيدات 2026'
SC = 'color:#E8590C;font-weight:700'
A = lambda u, t: '<a href="%s" style="%s">%s</a>' % (u, SC, t)

TBD = '<span style="color:#8a6d3b;background:#FFF4E8;border:1px solid #f2d9bf;border-radius:6px;padding:1px 6px">يُعلن قريبًا</span>'
VENUE = 'صالة الأمير عبد الله الفيصل – الجزيرة، الجزيرة'
# Dates of Al Ahly's three group games: FilGoal (8 Dec 2026, 23:32) and the club's official site,
# both reporting the club's own announcement. Times are still single-source (El Watan) so they stay TBD.
AHLY_DATES = {'cnss': 'الجمعة 11 ديسمبر 2026', 'fba': 'الأحد 13 ديسمبر 2026', 'bravehearts': 'الثلاثاء 15 ديسمبر 2026'}
def ahl_date(name):
    low = (name or '').lower()
    for k, v in AHLY_DATES.items():
        if k in low: return v
    return TBD

grp = c.execute("""select g.name_ar, t.name_ar, coalesce(cl.governorate,'')
from groups g join stages s on s.id=g.stage_id join tournaments tr on tr.id=s.tournament_id
join group_teams gt on gt.group_id=g.id join teams t on t.id=gt.team_id
left join clubs cl on cl.id=t.club_id
where tr.name_ar like '%WBLA%' order by g.ordinal, gt.rowid""").fetchall()
ahly_group = [g for g, n, k in grp if 'الأهلي' in n]
ahly_group = ahly_group[0] if ahly_group else ''
opps = [n for g, n, k in grp if g == ahly_group and 'الأهلي' not in n]

def _t12(t):
    try:
        hh, mm = [int(x) for x in (t or '').split(':')[:2]]
    except Exception:
        return TBD
    ap = 'م' if hh >= 12 else 'ص'
    return '%d:%02d %s' % (hh % 12 or 12, mm, ap)


def _rows():
    out = []
    for m in c.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,ta.name_ar a,tb.name_ar b
                          from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                          where m.tournament_id=115 and (m.team_a_id=615 or m.team_b_id=615)
                          order by m.match_date,m.match_time""").fetchall():
        mid,d_,t_,st_,sa,sb,na,nb = m
        opp = nb if 'الأهلي' in na else na
        lat = re.sub(r'\s*\(.*\)\s*$','',opp).strip()
        ar = (re.search(r'\((.*)\)\s*$', opp).group(1) if re.search(r'\((.*)\)\s*$', opp) else '')
        dd = datetime.date.fromisoformat(d_)
        wd = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد'][dd.weekday()]
        mon = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'][dd.month-1]
        datec = '<span style="white-space:nowrap">%d %s</span><small>%d، %s</small>' % (dd.day, mon, dd.year, wd)
        if st_=='finished' and sa is not None:
            a_,o_ = (sa,sb) if 'الأهلي' in na else (sb,sa)
            timec = '<span style="font-weight:800">انتهت</span><small>الأهلي %d - %d</small>' % (a_,o_)
        elif st_=='cancelled':
            timec = '<span style="font-weight:800">أُلغيت</span><small>انسحاب الفريق المنافس</small>'
        elif st_=='postponed':
            timec = '<span style="font-weight:800">مؤجلة</span>'
        else:
            timec = '<span style="font-weight:800">%s</span>' % _t12(t_)
        opp_html = E(lat) + ((' <span style="font-size:.85em;color:#555">(%s)</span>' % E(ar)) if ar else '')
        out.append('<tr><td>الأهلي × %s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (opp_html, datec, timec, VENUE))
    return ''.join(out)


SCHCSS = ('<style>.wb-sch2{table-layout:fixed;width:100%;border-collapse:collapse;font-size:15px;margin:8px 0}'
          '.wb-sch2 th,.wb-sch2 td{padding:8px 6px;border-bottom:1px solid #eee;vertical-align:top;line-height:1.5;overflow-wrap:anywhere}'
          '.wb-sch2 th:nth-child(1),.wb-sch2 td:nth-child(1){width:42%}'
          '.wb-sch2 th:nth-child(2),.wb-sch2 td:nth-child(2){width:26%}'
          '.wb-sch2 th:nth-child(3),.wb-sch2 td:nth-child(3){width:16%}'
          '.wb-sch2 th:nth-child(4),.wb-sch2 td:nth-child(4){width:16%}'
          '.wb-sch2 td small{display:block;font-size:11px;color:#666;margin-top:4px;line-height:1.5;white-space:normal}'
          '@media(max-width:600px){.wb-sch2{font-size:12.5px}.wb-sch2 th,.wb-sch2 td{padding:5px 4px}.wb-sch2 td small{font-size:10px}}</style>')


sched = (SCHCSS + '<table class="wb-sch2"><thead><tr>'
         '<th style="text-align:right;border-bottom:2px solid #E8590C">المباراة</th>'
         '<th style="text-align:right;border-bottom:2px solid #E8590C">التاريخ</th>'
         '<th style="text-align:right;border-bottom:2px solid #E8590C">التوقيت</th>'
         '<th style="text-align:right;border-bottom:2px solid #E8590C">الملعب</th></tr></thead><tbody>'
         + _rows() + '</tbody></table>')

gtb = ('<table style="width:100%%;border-collapse:collapse;margin:8px 0">'
       '<thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الفريق</th>'
       '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">البلد</th></tr></thead><tbody>%s</tbody></table>') % ''.join(
    '<tr><td style="padding:6px;border-bottom:1px solid #eee">%s</td>'
    '<td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>' % (E(n), E(k)) for g, n, k in grp if g == ahly_group)


REPORTED = ('<h2>مواعيد متداولة (مصدر واحد، غير مؤكدة)</h2>'
            '<div style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:10px 12px;line-height:1.9">'
            '<p style="margin:0 0 6px">«الوطن سبورت» نشرت في 8 ديسمبر 2026 مواعيد مباريات الأهلي التلاتة في دور المجموعات. التواريخ اتأكدت بعدها من فيل جول والموقع الرسمي للأهلي (8 ديسمبر 2026)، والتوقيتات لسه من مصدر واحد:</p>'
            '<ul style="margin:0 0 6px;padding-inline-start:20px">'
            '<li>الجمعة 11 ديسمبر 2026 — 7:30 مساءً: الأهلي × الصندوق الوطني الكونغولي (CNSS)</li>'
            '<li>الأحد 13 ديسمبر 2026 — 8 مساءً: الأهلي × رابطة الأصدقاء لكرة السلة (FBA) الإيفوارية</li>'
            '<li>الثلاثاء 15 ديسمبر 2026 — 8 مساءً: الأهلي × BRAVEHEARTS Basketball Club (بريف هارتس) الملاوي</li>'
            '</ul>'
            '<p style="margin:0">التوقيتات دي جاية من مصدر واحد بس، وفيبا لسه ما نشرتش الجدول الرسمي على صفحة البطولة، '
            'فبنعتبرها غير مؤكدة لحد ما الجدول الرسمي ينزل ونكتبه هنا.</p></div>')

EMPTY = lambda t: '<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">%s</p>' % t

imgh = ('<img src="../img/%s" width="1200" height="630" alt="%s">' % (IMG, E(ALT)))
body = ('<p class="cap" style="font-size:.9em;color:#555;margin:4px 0 12px">%s</p>' % E(CAP) +
        '<p>الأهلي هو مستضيف بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) وحامل اللقب وممثل مصر الوحيد فيها، '
        'ويلعب في %s. البطولة تُقام في صالة الأمير عبد الله الفيصل – الجزيرة بمقر النادي الأهلي بالجزيرة بالقاهرة في الفترة من 11 إلى 20 ديسمبر 2026، '
        'والمجموعات أُعلنت في قرعة أبيدجان ونشرتها كورة بلس في 8 ديسمبر 2026. '
        'الصفحة المركزية للبطولة: %s.</p>' % (E(ahly_group or 'المجموعة الأولى'), A(HUB, 'WBLA 2026 على الموقع')) +
        '<h2>جدول مباريات الأهلي في البطولة</h2>' + sched +
        EMPTY('التواريخ اتأكدت من فيل جول والموقع الرسمي للأهلي (8 ديسمبر 2026). التوقيت الرسمي لسه ما نُشرش: الاتحاد الدولي لكرة السلة (فيبا) ما أعلنش جدول المباريات، وصفحة البطولة الرسمية عنده ما فيهاش جدول. '
              'أول ما يُعلن الجدول رسميًا نكتب هنا التاريخ والتوقيت والملعب لكل مباراة، من غير أي تخمين.') +
        REPORTED +
        '<h2>مجموعة الأهلي</h2>' + gtb +
        '<p class="src" style="font-size:.85em;color:#555">نتائج القرعة التي أُجريت في أبيدجان (كورة بلس، 8 ديسمبر 2026). '
        'نظام البطولة: 3 مجموعات من 4 فرق، دوري من دور واحد، وأول وثاني كل مجموعة وأفضل فريقين من أصحاب المركز الثالث إلى ربع النهائي (فيبا).</p>'
        '<h2>الأهلي في البطولة</h2><p>الأهلي بيلعب على أرضه في صالته بالجزيرة، ووصل للبطولة بصفته المستضيف وحامل اللقب. '
        'كل أخبار البطولة ونتائجها وترتيب المجموعات بتتحدث أول بأول على %s.</p>' % A(HUB, 'صفحة البطولة المركزية') +
        '<h2>روابط سريعة</h2><p>' + '، '.join([A(HUB, 'بطولة إفريقيا للأندية لكرة السلة سيدات 2026'),
                                              A('news-wbla-2026-draw-groups.html', 'قرعة البطولة ومجموعاتها'),
                                              A('news-wbla-2026-cairo-ahly-host.html', 'القاهرة تستضيف البطولة'),
                                              A('club-al-ahly-club.html', 'النادي الأهلي'),
                                              A('news.html', 'الأخبار')]) + '.</p>' +
        '<p class="dt">إعداد: الحسين محمود محمد</p>'
        '<p class="src">المصادر: <a href="https://koraplus.com/article/140347" rel="noopener nofollow">كورة بلس — القرعة والمجموعات (8 ديسمبر 2026)</a>، '
        '<a href="https://koraplus.com/article/139752/" rel="noopener nofollow">كورة بلس — الفرق المشاركة</a>، '
        '<a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/competition-system" rel="noopener nofollow">فيبا — نظام البطولة والمواعيد</a>.</p>')

today = datetime.date.today().isoformat()
jl = json.dumps([{"@context": "https://schema.org", "@type": "WebPage", "name": T, "description": D, "url": U,
                  "inLanguage": "ar-EG", "dateModified": today,
                  "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": "https://egybasketball.com/"}},
                 {"@context": "https://schema.org", "@type": "SportsEvent", "name": "بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026)",
                  "sport": "Basketball", "startDate": "2026-12-11", "endDate": "2026-12-20",
                  "location": {"@type": "Place", "name": "صالة الأمير عبد الله الفيصل – الجزيرة بمقر النادي الأهلي بالجزيرة", "address": {"@type": "PostalAddress", "addressLocality": "القاهرة", "addressCountry": "EG"}},
                  "competitor": [{"@type": "SportsTeam", "name": "الأهلي"}]}], ensure_ascii=False)

pg = mk(SLUG, T, D, '<div class="nw">%s</div>' % (imgh + body), IMG, 1200, 630, None, jl, today)
pg = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(T), pg, count=1, flags=re.S)
crumbs = ('<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← '
          '<a href="https://egybasketball.com/p/tournaments.html">البطولات</a> ← '
          '<a href="%s">WBLA 2026</a> ← <span>جدول مباريات الأهلي</span></nav>' % HUB)
pg = pg.replace("<h1 class='post-title entry-title'>", crumbs + "<h1 class='post-title entry-title'>", 1)
pg = re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)", lambda m: m.group(1) + E(H1) + m.group(3), pg, count=1, flags=re.S)
pg = re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>', '', pg).replace('<!--seo-custom-->', '')
pg = re.sub(r"<meta[^>]*(?:property=['\"]og:(?:title|description|type|url|locale)['\"]|name=['\"]twitter:(?:title|description)['\"]|name=['\"]description['\"])[^>]*>", '', pg)
tag = ('<!--seo-custom--><link data-seo="1" rel="canonical" href="%s">'
       '<meta data-seo="1" name="description" content="%s">'
       '<meta data-seo="1" name="keywords" content="%s">'
       '<meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:description" content="%s">'
       '<meta data-seo="1" property="og:type" content="article"><meta data-seo="1" property="og:url" content="%s">'
       '<meta data-seo="1" property="og:locale" content="ar_EG">'
       '<meta data-seo="1" property="og:image" content="https://egybasketball.com/img/%s">'
       '<meta data-seo="1" name="twitter:title" content="%s"><meta data-seo="1" name="twitter:description" content="%s">'
       '<meta data-seo="1" name="twitter:image" content="https://egybasketball.com/img/%s">') % (
    U, E(D, True), E(KW, True), E(T, True), E(D, True), U, IMG, E(T, True), E(D, True), IMG)
pg = pg.replace('</head>', tag + '</head>', 1)
open(ROOT + '/p/' + SLUG, 'w', encoding='utf8').write(pg)
print('ahly schedule page ok', len(pg), 'bytes; opponents:', '، '.join(opps))
