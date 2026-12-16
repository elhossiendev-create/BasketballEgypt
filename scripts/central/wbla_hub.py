# -*- coding: utf-8 -*-
"""WBLA 2026 central tournament page /p/wbla-2026.html — the single hub for the championship.
Idempotent. Usage: wbla_hub.py ROOT
Sections: dates, schedule (يُعلن قريبًا until FIBA publishes), results (live), group standings,
the 12 teams, competition system, Al Ahly's run, news, photo coverage.
Empty sections say plainly what is still missing; no invented dates or results.
"""
import sys, re, html, json, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
sys.argv = [sys.argv[0], ROOT]
src = open('/tmp/central/news_pages.py', encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E = html.escape
U = 'https://egybasketball.com/p/wbla-2026.html'
IMG = 'wbla-2026-al-ahly-cairo-womens-basketball.jpg'
OG = 'wbla-2026-al-ahly-cairo-womens-basketball-og.jpg'
AH = 'wbla-2026-ahly-women-basketball-schedule.html'
T = 'بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) في القاهرة'
D = ('الصفحة المركزية لبطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) في القاهرة من 11 إلى 20 ديسمبر: '
     'الفرق الـ12 والنظام والمجموعات وجدول المباريات والنتائج وآخر الأخبار. الأقسام الفارغة تُحدَّث فور نشر المصادر الرسمية.')
SC = 'color:#E8590C;font-weight:700'
A = lambda u, t: '<a href="%s" style="%s">%s</a>' % (u, SC, t)
EMPTY = lambda t: '<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">%s</p>' % t
TBD = '<span style="color:#8a6d3b;background:#FFF4E8;border:1px solid #f2d9bf;border-radius:6px;padding:1px 6px">يُعلن قريبًا</span>'
# Dates of Al Ahly's three group games: FilGoal (8 Dec 2026, 23:32) and the club's official site,
# both reporting the club's own announcement. Times are still single-source (El Watan) so they stay TBD.
AHLY_DATES = {'cnss': 'الجمعة 11 ديسمبر 2026', 'fba': 'الأحد 13 ديسمبر 2026', 'bravehearts': 'الثلاثاء 15 ديسمبر 2026'}
def ahl_date(name):
    low = (name or '').lower()
    for k, v in AHLY_DATES.items():
        if k in low: return v
    return TBD

teams = [('الأهلي', 'مصر'), ('فاير بول', 'غينيا'), ('رابطة الأصدقاء FBA', 'كوت ديفوار'), ('MFM كوينز', 'نيجيريا'),
         ('FAP', 'الكاميرون'), ('CNSS', 'الكونغو الديمقراطية'), ('APR', 'رواندا'), ('REG', 'رواندا'),
         ('فيروفيريو دي مابوتو', 'موزمبيق'), ('بريميرو دي أجوستو', 'أنجولا'), ('هيئة موانئ كينيا KPA', 'كينيا'),
         ('بريف هارتس', 'مالاوي')]
tt = ('<table style="width:100%%;border-collapse:collapse"><thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الفريق</th>'
      '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">البلد</th></tr></thead><tbody>%s</tbody></table>') % ''.join(
    '<tr><td style="padding:6px;border-bottom:1px solid #eee">%s</td><td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>' % (
        ('<a href="club-al-ahly-club.html" style="%s">%s</a>' % (SC, n)) if n == 'الأهلي' else n, k) for n, k in teams)

GRP = c.execute("""select g.name_ar,t.name_ar,coalesce(cl.governorate,'') from groups g join stages st2 on st2.id=g.stage_id
 join tournaments tr on tr.id=st2.tournament_id join group_teams gt on gt.group_id=g.id join teams t on t.id=gt.team_id
 left join clubs cl on cl.id=t.club_id where tr.name_ar='بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)' order by g.ordinal,gt.rowid""").fetchall()
if GRP:
    gtb = ('<table style="width:100%%;border-collapse:collapse"><thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">المجموعة</th>'
           '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الفريق</th>'
           '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">البلد</th></tr></thead><tbody>%s</tbody></table>') % ''.join(
        '<tr><td style="padding:6px;border-bottom:1px solid #eee">%s</td><td style="padding:6px;border-bottom:1px solid #eee">%s</td>'
        '<td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>' % (E(g), E(n), E(k)) for g, n, k in GRP)
    gsec = gtb + ('<p class="src" style="font-size:.85em;color:#555">نتائج القرعة التي أُجريت في أبيدجان ونشرتها كورة بلس و3alTrack في 8 ديسمبر 2026، '
                  '(منشورة في 8 ديسمبر 2026). التوزيع مطابق لما نشرته مصادر أفريقية عن فيروفيارو وCNSS.</p>')
else:
    gsec = EMPTY('لم تُعلن المجموعات بعد.')

ahly_group = [g for g, n, k in GRP if 'الأهلي' in n]
ahly_group = ahly_group[0] if ahly_group else ''
opps = [n for g, n, k in GRP if g == ahly_group and 'الأهلي' not in n]

news = c.execute("select slug,title_ar,published_on from news where status='published' and (keywords like '%WBLA%') order by published_on desc,rowid desc").fetchall()
nl_ = '<ul>%s</ul>' % ''.join('<li><a href="news-%s.html" style="%s">%s</a><br><small>%s</small></li>' % (s, SC, E(t), p) for s, t, p in news)

SCH_CSS = ('<style>.wb-sch{table-layout:fixed;width:100%;border-collapse:collapse;font-size:15px;margin:8px 0}'
           '.wb-sch th,.wb-sch td{padding:8px 6px;border-bottom:1px solid #eee;vertical-align:top;line-height:1.5;overflow-wrap:anywhere}'
           '.wb-sch th:nth-child(1),.wb-sch td:nth-child(1){width:46%}'
           '.wb-sch th:nth-child(2),.wb-sch td:nth-child(2){width:30%}'
           '.wb-sch th:nth-child(3),.wb-sch td:nth-child(3){width:24%}'
           '.wb-sch td small{display:block;font-size:11px;color:#666;margin-top:4px;line-height:1.5;white-space:normal}'
           '.wb-sch .t12{font-weight:800;color:#1B2A41}'
           '@media(max-width:600px){.wb-sch{font-size:12.5px}.wb-sch th,.wb-sch td{padding:5px 4px}'
           '.wb-sch td small{font-size:10px}}</style>')


def _ahly_rows():
    out = []
    for m in c.execute("""select m.id, m.match_date, m.match_time, m.status, m.score_a, m.score_b,
                          ta.name_ar a, tb.name_ar b
                          from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                          where m.tournament_id=115 and (m.team_a_id=615 or m.team_b_id=615)
                          order by m.match_date, m.match_time""").fetchall():
        mid, d_, t_, st_, sa, sb, na, nb = m
        opp = nb if 'الأهلي' in na else na
        ahly = na if 'الأهلي' in na else nb
        lat, ar = _split_name(opp)
        dd = datetime.date.fromisoformat(d_)
        wd = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد'][dd.weekday()]
        mon = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'][dd.month - 1]
        date_cell = '<span style="white-space:nowrap">%d %s</span><small>%d، %s</small>' % (dd.day, mon, dd.year, wd)
        if st_ == 'finished' and sa is not None:
            if 'الأهلي' in na:
                as_, os_ = sa, sb
            else:
                as_, os_ = sb, sa
            time_cell = '<span class="t12">انتهت</span><small>الأهلي %d - %d</small>' % (as_, os_)
        elif st_ == 'cancelled':
            time_cell = '<span class="t12">أُلغيت</span><small>انسحاب الفريق المنافس</small>'
        elif st_ == 'postponed':
            time_cell = '<span class="t12">مؤجلة</span>'
        else:
            time_cell = '<span class="t12">%s</span>' % _t12(t_)
        opp_html = E(lat) + ((' <span style="font-size:.85em;color:#555">(%s)</span>' % E(ar)) if ar else '')
        out.append('<tr><td>الأهلي × %s</td><td>%s</td><td>%s</td></tr>' % (opp_html, date_cell, time_cell))
    return ''.join(out)


def _split_name(n):
    m = re.match(r'^(.*?)\s*\((.*)\)\s*$', n or '')
    if m and re.search(r'[A-Za-z]', m.group(1)):
        return m.group(1).strip(), m.group(2).strip()
    return (n or ''), ''


def _t12(t):
    try:
        hh, mm = [int(x) for x in (t or '').split(':')[:2]]
    except Exception:
        return 'يُعلن قريبًا'
    ap = 'م' if hh >= 12 else 'ص'
    h12 = hh % 12 or 12
    return '%d:%02d %s' % (h12, mm, ap)


sched = (SCH_CSS + '<table class="wb-sch"><thead><tr>'
         '<th style="text-align:right;border-bottom:2px solid #E8590C">المباراة</th>'
         '<th style="text-align:right;border-bottom:2px solid #E8590C">التاريخ</th>'
         '<th style="text-align:right;border-bottom:2px solid #E8590C">التوقيت</th></tr></thead><tbody>'
         + _ahly_rows() + '</tbody></table>')

imgh = '<img src="../img/%s" width="1200" height="675" alt="بطولة إفريقيا للأندية لكرة السلة سيدات 2026 والأهلي المصري المستضيف">' % IMG


CLUBS = json.load(open('/tmp/gm/scripts/central/wbla_clubs_i18n.json', encoding='utf8'))['clubs']
_official = ('<h2>الفرق الـ12 — الأسماء الرسمية والروابط</h2>'
             '<p style="font-size:.9em;color:#555">الاسم الرسمي زي ما فيبا بتكتبه، والكود، والبلد والمدينة. اضغط على اسم الفريق لصفحته.</p>'
             '<table style="width:100%;border-collapse:collapse"><thead><tr>'
             + ''.join('<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th>' % h for h in ('الفريق', 'الاسم الرسمي (فيبا)', 'الكود', 'البلد', 'المدينة')) +
             '</tr></thead><tbody>')
for _c in CLUBS:
    _official += ('<tr><td style="padding:6px;border-bottom:1px solid #eee"><a href="wbla-club-%s.html">%s</a></td>'
                  '<td style="padding:6px;border-bottom:1px solid #eee" dir="ltr">%s</td>'
                  '<td style="padding:6px;border-bottom:1px solid #eee">%s</td>'
                  '<td style="padding:6px;border-bottom:1px solid #eee">%s</td>'
                  '<td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>') % (
        _c['slug'], E(_c['ar']), E(_c['en']), E(_c['code']), E(_c['country_ar']), E(_c['city_ar']))
_official += '</tbody></table>'

body = ('<p class="cap" style="font-size:.9em;color:#555;margin:4px 0 12px">الأهلي يستضيف بطولة إفريقيا للأندية لكرة السلة سيدات 2026 بمشاركة 12 فريقًا (بطاقة تصميم من الموقع)</p>'
 '<p>تستضيف القاهرة بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) من 11 إلى 20 ديسمبر 2026، بحسب كورة بلس. الأهلي هو المستضيف وحامل اللقب. '
 'هذه الصفحة هي المركز الوحيد للبطولة على الموقع: المواعيد والجدول والنتائج وترتيب المجموعات والفرق ومشوار الأهلي والأخبار والصور، وكل خبر أو نتيجة أو فيديو عن البطولة بيرجع هنا. '
 'الخبر الأساسي: ' + A('news-wbla-2026-cairo-ahly-host.html', 'القاهرة تستضيف بطولة إفريقيا للأندية لكرة السلة سيدات 2026') + '.</p>'
 '<h2>مواعيد البطولة</h2><ul><li>الموعد: من 11 إلى 20 ديسمبر 2026 (كورة بلس).</li><li>المكان: صالة الأمير عبد الله الفيصل – الجزيرة بمقر النادي الأهلي بالجزيرة، القاهرة (الجمهورية، الموقع الرسمي للأهلي، كورة بلس).</li>'
 '<li>المستضيف وحامل اللقب: الأهلي. كان سبورتنج قد اختير للاستضافة في أبريل ثم اعتذر في سبتمبر لأسباب مادية.</li>'
 '<li>القرعة: أُجريت في أبيدجان وأُعلنت نتائجها في 8 ديسمبر 2026.</li></ul>'
 '<h2>جدول المباريات</h2>' + sched +
 EMPTY('مواعيد مباريات الأهلي التلاتة اتأكدت من مصدرين (فيل جول والموقع الرسمي للأهلي، 8 ديسمبر 2026)، والتوقيتات جاية من جدول فيبا الرسمي بتوقيت القاهرة. '
       'مباراة 15 ديسمبر اتلغت بعد انسحاب بريف هارتس. جدول الأهلي بتفاصيله هنا: ' + A(AH, 'جدول مباريات الأهلي في البطولة') + '.') +
 '<h2>النتائج</h2>' + ('' if c.execute("select count(*) from matches where tournament_id=115 and status='finished'").fetchone()[0] else EMPTY('لا توجد نتائج بعد. تبدأ المباريات في 11 ديسمبر، ويُضاف هنا كل نتيجة موثقة أولًا بأول، وكل نتيجة ليها صفحة مباراة على الموقع.')) +
 '<h2>ترتيب المجموعات</h2>' + gsec +
 EMPTY('ترتيب المجموعات بيبدأ يظهر بعد أول جولة من المباريات.') +
 '<h2>الفرق الـ12 المشاركة في WBLA 2026</h2>' + tt + _official +
 '<h2>نظام البطولة</h2><p>بحسب فيبا: 3 مجموعات من 4 فرق، وكل مجموعة دوري من دور واحد. يتأهل أول وثاني كل مجموعة وأفضل فريقين من أصحاب المركز الثالث إلى ربع النهائي، ثم نصف النهائي والنهائي، مع مباريات لتحديد المراكز من الثالث إلى الثاني عشر.</p>'
 '<h2>مشوار الأهلي في البطولة</h2><p>الأهلي في ' + E(ahly_group or 'المجموعة الأولى') + ' مع ' + '، '.join(E(n) for n in opps) +
 '. مبارياته الثلاثة في دور المجموعات، ومواعيدها، هنا: ' + A(AH, 'جدول مباريات الأهلي في بطولة إفريقيا لكرة السلة سيدات 2026') + '.</p>'
 '<h2>آخر أخبار البطولة</h2>' + nl_ +
 '<h2>التغطية بالصور</h2>' + EMPTY('صور البطولة تُضاف هنا فور توفرها من مصادرها الرسمية، مع نسبة الصورة لمصدرها.') +
 '<h2>روابط سريعة</h2><p>' + '، '.join([A(AH, 'جدول مباريات الأهلي'), A('news.html', 'الأخبار'), A('clubs.html', 'الأندية المصرية'),
                                          A('matches.html', 'المباريات القادمة'), A('results.html', 'النتائج'),
                                          A('tournaments.html', 'البطولات'), A('results.html#d-murtabit-women', 'كرة السلة للسيدات'),
                                          A('club-al-ahly-club.html', 'النادي الأهلي')]) + '.</p>'
 '<p class="dt">إعداد: الحسين محمود محمد</p><p class="src">المصادر: '
 '<a href="https://koraplus.com/article/139752/" rel="noopener nofollow">كورة بلس</a>، '
 '<a href="https://koraplus.com/article/140347" rel="noopener nofollow">قرعة البطولة (كورة بلس، 8 ديسمبر)</a>، '
 '<a href="https://3altrack.com/news/1787047127118" rel="noopener nofollow">مجموعات البطولة (3alTrack، 8 ديسمبر)</a>، '
 '<a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/competition-system" rel="noopener nofollow">نظام المنافسة (فيبا)</a>، '
 '<a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-qualifiers-2026/news/2026-wbla-lineup-complete" rel="noopener nofollow">اكتمال الفرق المشاركة (فيبا)</a>، '
 '<a href="https://sportnewsafrica.com/en/alerts/wbla-12-team-field-complete-draw-set-for-december-9/" rel="noopener nofollow">Sport News Africa</a>، '
 '<a href="https://www.gnbsports.africa/kpa-land-wbla-wild-card-eye-podium/" rel="noopener nofollow">GNB Sports Africa</a>.</p>')

page_body = '<div class="nw">%s%s</div>' % (imgh, body)
today = datetime.date.today().isoformat()
kw = ("بطولة إفريقيا للأندية لكرة السلة سيدات 2026, WBLA 2026, Women's Basketball League Africa 2026, FIBA WBLA 2026, الأهلي كرة سلة سيدات, الفرق المشاركة, قرعة البطولة, WBLA Cairo 2026, African Women's Club Championship, "
      + ', '.join(x for _c in CLUBS for x in ([_c['en'], _c['code']] + _c['alt_en'] + _c['alt_ar'])))
jl = json.dumps([{"@context": "https://schema.org", "@type": "WebPage", "name": T, "description": D, "url": U, "inLanguage": "ar-EG",
                  "dateModified": today, "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": "https://egybasketball.com/"},
                  "about": {"@id": U + "#event"}},
                 {"@context": "https://schema.org", "@type": "SportsEvent", "@id": U + "#event",
                  "name": "بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026)",
                  "alternateName": "Women's Basketball League Africa 2026", "sport": "Basketball",
                  "startDate": "2026-12-11", "endDate": "2026-12-20", "eventStatus": "https://schema.org/EventScheduled",
                  "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                  "location": {"@type": "Place", "name": "صالة الأمير عبد الله الفيصل – الجزيرة بمقر النادي الأهلي بالجزيرة",
                               "address": {"@type": "PostalAddress", "addressLocality": "القاهرة", "addressCountry": "EG"}},
                  "description": D}], ensure_ascii=False)
pg = mk('wbla-2026.html', T, D, page_body, IMG, 1200, 675, kw, jl, '2026-12-04', OG)
crumbs = ('<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← '
          '<a href="https://egybasketball.com/p/tournaments.html">البطولات</a> ← <span>WBLA 2026</span></nav>')
pg = pg.replace("<h1 class='post-title entry-title'>", crumbs + "<h1 class='post-title entry-title'>", 1)
pg = re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>', '', pg).replace('<!--seo-custom-->', '')
pg = re.sub(r"<meta[^>]*(?:property=['\"]og:(?:title|description|type|url|locale)['\"]|name=['\"]twitter:(?:title|description)['\"]|name=['\"]description['\"])[^>]*>", '', pg)
tag = ('<!--seo-custom--><link data-seo="1" rel="canonical" href="%s"><meta data-seo="1" name="description" content="%s">'
       '<meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:description" content="%s"><meta data-seo="1" property="og:type" content="website"><meta data-seo="1" property="og:url" content="%s"><meta data-seo="1" property="og:locale" content="ar_EG">'
       '<meta data-seo="1" name="twitter:title" content="%s"><meta data-seo="1" name="twitter:description" content="%s">') % (
    U, E(D, True), E('بطولة إفريقيا للأندية لكرة السلة سيدات 2026', True), E('القاهرة تستضيف 12 فريقًا في بطولة WBLA 2026', True), U,
    E('بطولة إفريقيا لكرة السلة سيدات 2026 في القاهرة', True), E(D, True))
pg = pg.replace('</head>', tag + '</head>', 1)
open(ROOT + '/p/wbla-2026.html', 'w', encoding='utf8').write(pg)
print('wbla hub ok', len(news), 'news; ahly group:', ahly_group, '; opponents:', '، '.join(opps))
