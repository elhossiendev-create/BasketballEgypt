from match_state import state_label
# -*- coding: utf-8 -*-
"""Dossier page for the Egyptian Super Cup (men), Ahly vs Zamalek: p/super-cup-ahly-zamalek.html.
Match block comes from the DB (match 2907), so it updates by itself after the game. Previous meetings
are a fixed, source-linked list of verified results (add rows to MEET when new ones are verified).
Idempotent. Usage: super_cup_page.py [ROOT]"""
import sqlite3, sys, re, html, datetime
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
E = html.escape
MID = 2907
OLD = 'super-cup-ahly-zamalek.html'
SLUG = 'al-ahly-vs-zamalek-basketball.html'
HUB = 'ahly-zamalek-basketball-head-to-head.html'
URL = 'https://egybasketball.com/p/' + SLUG
TITLE = 'مباراة الأهلي والزمالك سلة رجال في كأس السوبر المصري: الموعد والنتيجة والمواجهات السابقة | Egy Basketball'
H1 = 'مباراة الأهلي والزمالك في كأس السوبر المصري لكرة السلة'
DESC = 'ماتش الأهلي والزمالك سلة رجال في كأس السوبر المصري (قمة السلة المصرية): الموعد والمكان والنتيجة والمواجهات السابقة بمصادرها، وإجابات عن الأسئلة الشائعة.'
KW = 'مباراة الأهلي والزمالك سلة رجال, الأهلي والزمالك كرة سلة, كأس السوبر المصري لكرة السلة, سوبر السلة المصري, ماتش السوبر, ماتش القمة في السلة, قمة السلة المصرية, ديربي الأهلي والزمالك, موعد مباراة الأهلي والزمالك, نتيجة ماتش الأهلي والزمالك, الأهلي والزمالك النهارده, الأهلي, الزمالك, كرة السلة المصرية, دوري السوبر, دوري المرتبط, كأس مصر, Egyptian Basketball Super Cup, Al Ahly Basketball Men, Zamalek Basketball Men, Al Ahly vs Zamalek Results, Al Ahly Zamalek Derby, Egyptian Men Basketball'

# (date text, competition, result text, source name, source url)
MEET = [
    ('2026-01-26', 'الاثنين 26 يناير 2026', 'دوري السوبر', 'الجولة 11 من الدور الترتيبي', 89, 88, 'اليوم السابع',
     'https://www.youm7.com/story/2026/1/26/%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%89-%D9%8A%D9%81%D9%88%D8%B2-%D8%B9%D9%84%D9%89-%D8%A7%D9%84%D8%B2%D9%85%D8%A7%D9%84%D9%83-89-88-%D9%81%D9%89-%D8%AF%D9%88%D8%B1%D9%89-%D8%B3%D9%88%D8%A8%D8%B1-%D9%83%D8%B1%D8%A9/7283140'),
    ('2026-04-17', 'الجمعة 17 أبريل 2026', 'كأس مصر', 'نصف النهائي', 60, 71, 'الوطن سبورت',
     'https://sport.elwatannews.com/ar/1/1/1303994/%D8%A7%D9%84%D8%B2%D9%85%D8%A7%D9%84%D9%83-%D9%8A%D9%87%D8%B2%D9%85-%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%8A-%D9%88%D9%8A%D8%AA%D8%A3%D9%87%D9%84-%D9%84%D9%86%D9%87%D8%A7%D8%A6%D9%8A-%D9%83%D8%A3%D8%B3-%D9%85%D8%B5%D8%B1-%D9%84%D9%83%D8%B1%D8%A9-%D8%A7%D9%84%D8%B3%D9%84%D8%A9'),
    ('2026-10-26', 'الاثنين 26 أكتوبر 2026', 'دوري المرتبط', 'ربع النهائي، المجموعة الأولى (ذهاب)', 89, 77, 'اليوم السابع',
     'https://www.youm7.com/story/2026/10/26/%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%89-%D9%8A%D9%87%D8%B2%D9%85-%D8%A7%D9%84%D8%B2%D9%85%D8%A7%D9%84%D9%83-89-77-%D9%88%D9%8A%D8%AD%D9%82%D9%82-%D8%B1%D9%8A%D9%85%D9%88%D9%86%D8%AA%D8%A7%D8%AF%D8%A7-%D9%81%D9%89-%D8%B1%D8%A8%D8%B9-%D9%86%D9%87%D8%A7%D8%A6%D9%89/7594822'),
    ('2026-11-06', 'الجمعة 6 نوفمبر 2026', 'دوري المرتبط', 'ربع النهائي، المجموعة الأولى (إياب)', 78, 61, 'اليوم السابع',
     'https://www.youm7.com/story/2026/11/6/%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%89-%D9%8A%D9%81%D9%88%D8%B2-%D8%B9%D9%84%D9%89-%D8%A7%D9%84%D8%B2%D9%85%D8%A7%D9%84%D9%83-%D9%81%D9%89-%D8%A5%D9%8A%D8%A7%D8%A8-%D8%B1%D8%A8%D8%B9-%D9%86%D9%87%D8%A7%D8%A6%D9%8A-%D8%AF%D9%88%D8%B1%D9%8A-%D8%A7%D9%84%D9%85%D8%B1%D8%AA%D8%A8%D8%B7/7608752'),
]
ANN = [('المصري اليوم', 'https://www.almasryalyoum.com/news/details/4408803'),
       ('القاهرة 24', 'https://www.cairo24.com/2528287')]
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MON = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

c = sqlite3.connect('/tmp/central/multi_v3.db')
TAGS = ['الأهلي', 'الزمالك', 'كرة السلة المصرية', 'قمة السلة', 'كأس السوبر المصري', 'دوري السوبر', 'دوري المرتبط', 'كأس مصر', 'Al Ahly', 'Zamalek', 'Egyptian Basketball']
ARTS = c.execute("select slug,title_ar from news where slug like 'ahly-zamalek-%' and status='published' order by slug").fetchall()
m = c.execute("""select m.match_date,m.match_time,m.status,m.score_a,m.score_b,ta.name_ar,tb.name_ar,v.name_ar
  from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where m.id=?""", (MID,)).fetchone()
d, tm, st, sa, sb, na, nb, vn = m
dt = datetime.date.fromisoformat(d)
dlabel = '%s %d %s %d' % (WD[dt.weekday()], dt.day, MON[dt.month - 1], dt.year)
if tm:
    h, mi = tm.split(':')[:2]
    h = int(h)
    tlabel = '%d:%s %s' % (h % 12 or 12, mi, 'م' if h >= 12 else 'ص')
else:
    tlabel = 'يُعلن لاحقاً'
done = st == 'finished' and sa is not None and sb is not None
mid_txt = '<span class="sc" style="font-size:22px">%d - %d</span>' % (sa, sb) if done else '<span class="sc">×</span>'
status = '<b>انتهت المباراة</b>' if done else state_label(st, None, done, False)
if done:
    w = na if sa > sb else nb
    status += ' | الفائز بكأس السوبر: <b>%s</b>' % E(w)
if done:
    _a, _z = (sa, sb) if na == 'الأهلي' else (sb, sa)
    MEET.append((d, dlabel, 'كأس السوبر', 'المباراة', _a, _z, 'سجل Egy Basketball', None))
def RES(r): return 'الأهلي %d - %d الزمالك' % (r[4], r[5])
def WINNER(r): return 'الأهلي' if r[4] > r[5] else 'الزمالك'
AW = sum(1 for r in MEET if r[4] > r[5]); ZW = len(MEET) - AW
LAST = MEET[-1]
body = '<style>.mc{border:1px solid #f2d9bf;border-radius:10px;padding:8px 10px;margin-bottom:8px;background:#FFF4E8;font-size:14px}.mc small{display:block;color:#555}.mc .vs{font-weight:800;color:#1B2A41;margin:2px 0;font-size:18px}.mc .vs a{color:#1B2A41!important}.mc .sc{color:#E8590C}.sup td,.sup th{border:1px solid #bbb;padding:4px}.sup{width:100%;border-collapse:collapse;font-size:14px}</style><div class="nw">'
body += '<p>هذه صفحة قمة الأهلي والزمالك في كأس السوبر المصري لكرة السلة رجال (ديربي السلة، أو ماتش السوبر كما يسميه الجمهور): مباراة واحدة أعلن الاتحاد المصري لكرة السلة موعدها يوم 12 نوفمبر 2026. تجد هنا الموعد والمكان والنتيجة بعد المباراة، وسجل المواجهات السابقة بمصادرها، وأسئلة شائعة.</p>'
body += '<h2>المباراة</h2><div class="mc"><small>كأس السوبر المصري (موسم 2025-2026) | %s</small><div class="vs"><a class="tl" href="club-c1.html">%s</a> %s <a class="tl" href="club-c127.html">%s</a></div><small>الوقت: %s | 📍 %s</small><small>%s | <a href="m-%d.html">صفحة المباراة</a></small></div>' % (
    E(dlabel), E(na), mid_txt, E(nb), E(tlabel), E(vn or 'يُعلن لاحقاً'), status, MID)
body += '<p>بحسب إعلان الاتحاد، يسمح لكل فريق بمشاركة اللاعب المحترف بدءًا من هذه المباراة، وينطلق دوري الممتاز رجال 2026-2027 يوم الجمعة 18 ديسمبر 2026.</p>'
body += '<p class="src">مصدر الإعلان: ' + ' | '.join('<a href="%s" rel="noopener" target="_blank">%s</a>' % (u, E(n)) for n, u in ANN) + '</p>'
body += '<h2>المواجهات السابقة (موثقة بمصادرها)</h2><table class="sup"><thead><tr><th>التاريخ</th><th>البطولة والمرحلة</th><th>النتيجة</th><th>المصدر</th></tr></thead><tbody>'
def ROWS(rs):
    o = ''
    for iso, dd, comp, stg, ap, zp, sn, su in rs:
        o += '<tr><td>%s</td><td>%s - %s</td><td><b>%s</b></td><td>%s</td></tr>' % (E(dd), E(comp), E(stg), E('الأهلي %d - %d الزمالك' % (ap, zp)), ('<a href="%s" rel="noopener" target="_blank">%s</a>' % (su, E(sn))) if su else E(sn))
    return o
body += ROWS(MEET)
body += '</tbody></table><p class="src">القائمة تضم المواجهات التي تأكدنا منها من مصادر منشورة فقط، وليست كل تاريخ المواجهات بين الفريقين.</p>'
body += '<h2>تاريخ كأس السوبر وسجل الأبطال</h2><p>لا نعرض هنا قائمة أبطال السنوات السابقة أو عدد بطولات كل فريق في السلة، لأن الموقع يغطي موسمي 2026 و2027 فقط ولم نتحقق من مصدر لها. الأرشيف المتاح: <a href="@@HUB@@">مواجهات الأهلي والزمالك في كرة السلة</a>.</p>'
TAGS = ['الأهلي', 'الزمالك', 'كرة السلة المصرية', 'قمة السلة', 'كأس السوبر المصري', 'دوري السوبر', 'دوري المرتبط', 'كأس مصر', 'Al Ahly', 'Zamalek', 'Egyptian Basketball']
body += '<h2>مقالات عن الفريقين</h2><ul>' + ''.join('<li><a href="news-%s.html">%s</a></li>' % (a, E(t)) for a, t in ARTS) + '</ul>'

lp = LAST
win = (na if sa > sb else nb) if done else None
FAQ = [
 ('متى مباراة الأهلي والزمالك في كأس السوبر لكرة السلة؟', 'يوم %s. %s' % (dlabel, ('توقيت المباراة: ' + tlabel + '.') if tm else 'توقيت بدء المباراة لم يعلن بعد.')),
 ('أين تقام مباراة الأهلي والزمالك؟', 'على %s.' % (vn or 'ملعب لم يعلن بعد')),
 ('ما نتيجة مباراة الأهلي والزمالك في كأس السوبر؟', ('انتهت المباراة بنتيجة %s %d - %d %s.' % (na, sa, sb, nb)) if done else 'المباراة لم تلعب بعد. سنضيف النتيجة هنا بعد انتهائها.'),
 ('من بطل كأس السوبر المصري لكرة السلة؟', ('الفائز بالمباراة: %s.' % win) if done else 'سيعرف البطل بعد المباراة. الصفحة تتحدث بالنتيجة.'),
 ('ما نتيجة آخر مواجهة سابقة بين الأهلي والزمالك؟', 'آخر مواجهة موثقة: %s في %s (%s)، %s، بحسب %s.' % (lp[1], lp[2], lp[3], RES(lp), lp[6])),
 ('كم مرة فاز الأهلي على الزمالك في المواجهات الموثقة هنا؟', 'في المواجهات الموثقة هنا (%d مواجهات في 2026) فاز الأهلي %d وفاز الزمالك %d. القائمة ليست بالضرورة كل اللقاءات.' % (len(MEET), AW, ZW)),
 ('ما نتيجة أرباع مباراة الأهلي والزمالك؟', 'نتائج الأرباع لم تنشر بعد، وسنضيفها هنا إذا نشرتها مصادر منشورة.'),
 ('ما تاريخ كأس السوبر المصري لكرة السلة وسجل أبطاله؟', 'لا نعرض سجل أبطال سنوات سابقة لأن الموقع يغطي موسمي 2026 و2027 فقط، ولم نجد مصدرًا نتحقق منه لقائمة كاملة. سنضيف ما يتأكد منه.'),
 ('هل يشارك اللاعبون المحترفون الأجانب؟', 'قرر الاتحاد السماح بمشاركة اللاعبين المحترفين الأجانب مع أنديتهم بداية من مباراة كأس السوبر. لم نجد قوائم الفريقين.'),
 ('ما القناة الناقلة وهل يوجد بث مباشر؟', 'لم نجد إعلانًا عن القناة الناقلة أو البث في المصادر التي راجعناها. سنضيفها هنا إذا أعلنها الاتحاد رسميًا.'),
 ('متى يبدأ الدوري الممتاز للرجال بعد السوبر؟', 'يوم الجمعة 18 ديسمبر 2026 بحسب إعلان الاتحاد.'),
]
body += '<h2>أسئلة شائعة عن مباراة الأهلي والزمالك</h2>' + ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in FAQ)
import json
ev = {"@type": "SportsEvent", "name": "كأس السوبر المصري لكرة السلة: الأهلي × الزمالك", "sport": "Basketball", "startDate": d + ("T%s:00+02:00" % tm[:5] if tm else ''),
      "eventStatus": "https://schema.org/EventScheduled", "url": URL, "inLanguage": "ar",
      "location": {"@type": "Place", "name": vn or "الصالة الرئيسية بمجمع صالات الدكتور حسن مصطفى", "address": {"@type": "PostalAddress", "addressLocality": "السادس من أكتوبر", "addressCountry": "EG"}},
      "homeTeam": {"@type": "SportsTeam", "name": na}, "awayTeam": {"@type": "SportsTeam", "name": nb},
      "organizer": {"@type": "Organization", "name": "الاتحاد المصري لكرة السلة"}}
if done:
    ev["description"] = "%s %d - %d %s" % (na, sa, sb, nb)
LDJ = json.dumps({"@context": "https://schema.org", "@graph": [ev, {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}, ensure_ascii=False)
body += '<p class="src">الوسوم: ' + ' | '.join(E(t_) for t_ in TAGS) + '</p>'
body += '<p><a href="@@SM@@">السوبر المصري رجال</a> | <a href="@@HUB@@">مواجهات الأهلي والزمالك في كرة السلة (الأرشيف)</a> | <a href="club-c1.html">صفحة الأهلي</a> | <a href="club-c127.html">صفحة الزمالك</a> | <a href="ahly-basketball-roster.html">قائمة لاعبي الأهلي لكرة السلة</a> | <a href="zamalek-basketball-roster.html">قائمة لاعبي الزمالك لكرة السلة</a> | <a href="ittihad-basketball-roster.html">قائمة لاعبي الاتحاد السكندري لكرة السلة</a></p></div>'

SH = open(ROOT + '/p/super-men.html', encoding='utf8').read()
def emit(slug, title, h1, desc, kw, bodyx, ldj, canon_extra=''):
    url = 'https://egybasketball.com/p/' + slug
    sh = SH
    i = sh.find("<h1 class='post-title entry-title'>")
    j = sh.find('<!--SHR-->')
    k = sh.find('</h1>', i)
    bs = sh.find("<div class='post-body entry-content float-container'>", k) + len("<div class='post-body entry-content float-container'>")
    out = sh[:i] + "<h1 class='post-title entry-title'>" + E(h1) + "</h1>" + sh[k + 5:bs] + '@@BODY@@</div>' + sh[j:]
    out = out.replace('super-men.html', slug)
    out = out.replace('"name":"المدربين","item":"https://egybasketball.com/p/coaches.html"', '"name":"المباريات","item":"https://egybasketball.com/p/matches.html"')
    out = out.replace('"name":"السوبر المصري رجال"', '"name":"%s"' % h1.replace('"', ''))
    out = out.replace('السوبر%20المصري%20رجال', E(h1).replace(' ', '%20'))
    out = out.replace('السوبر المصري رجال | Egy Basketball', title)
    out = re.sub(r'(<meta data-seo="1" (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*"', lambda mm: mm.group(1) + E(desc) + '"', out)
    out = re.sub(r'(<meta data-seo="1" property="og:title" content=")[^"]*"', lambda mm: mm.group(1) + E(title) + '"', out)
    out = out.replace('</head>', ''.join('<meta property="article:tag" content="%s">' % E(t_) for t_ in TAGS) + '<meta name="keywords" content="%s"><script type="application/ld+json">%s</script></head>' % (E(kw), ldj), 1)
    if '<!--seo-custom-->' not in out:
        out = out.replace('<head>', '<head><!--seo-custom-->', 1)
    out = out.replace('@@BODY@@', bodyx.replace('@@SM@@', 'super-men.html').replace('@@HUB@@', HUB))
    try: old = open(ROOT + '/p/' + slug, encoding='utf8').read()
    except Exception: old = ''
    if out != old:
        open(ROOT + '/p/' + slug, 'w', encoding='utf8').write(out); print('written', slug)
    else: print('unchanged', slug)

emit(SLUG, TITLE, H1, DESC, KW, body, LDJ)

# ---- hub: head-to-head archive ----
HT = 'مواجهات الأهلي والزمالك في كرة السلة: آخر مواجهة ونتائج وأرشيف اللقاءات | Egy Basketball'
HH1 = 'مواجهات الأهلي والزمالك في كرة السلة'
HD = 'أرشيف مواجهات الأهلي والزمالك كرة سلة: آخر مواجهة، نتائج دوري السوبر والمرتبط وكأس مصر، وعدد الانتصارات، وأخبار المواجهة القادمة بالمصادر.'
HK = 'الأهلي والزمالك كرة سلة, مباراة الأهلي والزمالك سلة رجال, سجل مواجهات الأهلي والزمالك, تاريخ مواجهات الأهلي والزمالك, نتائج المواجهات السابقة, Al Ahly vs Zamalek Results, Egyptian Men Basketball, مواجهات الأهلي والزمالك, آخر مواجهة بين الأهلي والزمالك, قمة السلة, الأهلي, الزمالك, كرة السلة المصرية, دوري السوبر, دوري المرتبط, كأس مصر, Al Ahly, Zamalek, Egyptian Basketball'
hb = '<style>.sup td,.sup th{border:1px solid #bbb;padding:4px}.sup{width:100%;border-collapse:collapse;font-size:14px}</style><div class="nw">'
hb += '<p>أرشيف مواجهات الأهلي والزمالك كرة سلة (رجال)، تحدّثه الصفحة تلقائيًا من سجلاتنا. كل نتيجة مرتبطة بمصدر منشور. نغطي حاليًا مواجهات 2026 فقط، فلا نعرض أرقامًا لسنوات سابقة.</p>'
hb += '<h2>آخر مواجهة</h2><p><b>%s</b>: %s في %s (%s). المصدر: %s.</p>' % (E(LAST[1]), E(RES(LAST)), E(LAST[2]), E(LAST[3]), ('<a href="%s" rel="noopener" target="_blank">%s</a>' % (LAST[7], E(LAST[6]))) if LAST[7] else E(LAST[6]))
hb += '<h2>عدد الانتصارات في المواجهات الموثقة</h2><p>في %d مواجهات موثقة في 2026: الأهلي %d، الزمالك %d.</p>' % (len(MEET), AW, ZW)
for comp in ('دوري السوبر', 'دوري المرتبط', 'كأس مصر', 'كأس السوبر'):
    rs = [r for r in MEET if r[2] == comp]
    if rs:
        hb += '<h2>نتائج الأهلي والزمالك في %s</h2><table class="sup"><thead><tr><th>التاريخ</th><th>المرحلة</th><th>النتيجة</th><th>المصدر</th></tr></thead><tbody>' % E(comp)
        for iso, dd, cp, stg, ap, zp, sn, su in rs:
            hb += '<tr><td>%s</td><td>%s</td><td><b>%s</b></td><td>%s</td></tr>' % (E(dd), E(stg), E('الأهلي %d - %d الزمالك' % (ap, zp)), ('<a href="%s" rel="noopener" target="_blank">%s</a>' % (su, E(sn))) if su else E(sn))
        hb += '</tbody></table>'
hb += '<h2>تاريخ المواجهات قبل 2026</h2><p>غير متاح حاليًا: الموقع يغطي موسمي 2026 و2027 فقط، ولا ننشر أعداد انتصارات أو بطولات لسنوات سابقة دون مصدر نتحقق منه.</p>'
hb += '<h2>المواجهة القادمة</h2><p>%s: %s</p><p><a href="%s">صفحة مباراة الأهلي والزمالك في كأس السوبر</a> (الموعد والمكان والنتيجة والأسئلة الشائعة).</p>' % (E(dlabel), ('انتهت بنتيجة %s %d - %d %s.' % (E(na), sa, sb, E(nb))) if done else 'كأس السوبر المصري على %s، والتوقيت %s.' % (E(vn or 'ملعب لم يعلن'), E(tlabel)), SLUG)
hb += '<h2>تقارير ومقالات</h2><ul>' + ''.join('<li><a href="news-%s.html">%s</a></li>' % (a, E(t)) for a, t in ARTS) + '</ul>'
hb += '<h2>القوائم والمدربون</h2><p>لم ننشر قوائم الفريقين أو أسماء المدربين لأننا لم نجد مصدرًا منشورًا لها في هذه المواجهات. سنضيفها عند توفر مصدر.</p>'
hb += '<p class="src">الوسوم: الأهلي | الزمالك | كرة السلة المصرية | قمة السلة | دوري السوبر | دوري المرتبط | كأس مصر | Al Ahly | Zamalek | Egyptian Basketball</p>'
hb += '<p><a href="@@SM@@">السوبر المصري رجال</a> | <a href="club-c1.html">الأهلي</a> | <a href="club-c127.html">الزمالك</a> | <a href="ahly-basketball-roster.html">قائمة لاعبي الأهلي لكرة السلة</a> | <a href="zamalek-basketball-roster.html">قائمة لاعبي الزمالك لكرة السلة</a> | <a href="ittihad-basketball-roster.html">قائمة لاعبي الاتحاد السكندري لكرة السلة</a></p></div>'
HFAQ = [('ما آخر مواجهة بين الأهلي والزمالك في كرة السلة؟', 'آخر مواجهة موثقة: %s، %s في %s.' % (LAST[1], RES(LAST), LAST[2])),
        ('كم عدد انتصارات الأهلي والزمالك في المواجهات الموثقة؟', 'فاز الأهلي %d وفاز الزمالك %d من %d مواجهات موثقة في 2026.' % (AW, ZW, len(MEET)))]
hb = hb.replace('<h2>القوائم والمدربون</h2>', '<h2>أسئلة شائعة</h2>' + ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in HFAQ) + '<h2>القوائم والمدربون</h2>')
HLD = json.dumps({"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "name": HH1, "url": "https://egybasketball.com/p/" + HUB, "inLanguage": "ar", "description": HD},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in HFAQ]}]}, ensure_ascii=False)
emit(HUB, HT, HH1, HD, HK, hb, HLD)


# ---- roster pages ----
import importlib.util
_sp = importlib.util.spec_from_file_location('roster_pages', '/tmp/central/roster_pages.py'); RP = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(RP)
for team, slug_, nm, en in (('ahly', 'ahly-basketball-roster.html', 'الأهلي', 'Al Ahly'), ('zamalek', 'zamalek-basketball-roster.html', 'الزمالك', 'Zamalek'), ('ittihad', 'ittihad-basketball-roster.html', 'الاتحاد السكندري', 'Al Ittihad Alexandria')):
    rb, rld, n_ok = RP.build(team)
    emit(slug_, 'قائمة لاعبي %s لكرة السلة رجال 2026-2027: الأسماء بمصادرها | Egy Basketball' % nm, 'قائمة لاعبي %s لكرة السلة (رجال)' % nm,
         'قائمة لاعبي %s لكرة السلة رجال موسم 2026-2027 بالأسماء والمصادر وتاريخ آخر تحديث، والجهاز الفني، وما لم يتأكد بعد.' % nm,
         'قائمة لاعبي %s لكرة السلة, قوائم اللاعبين, لاعبو %s سلة, %s Basketball roster, %s Basketball Men, كرة السلة المصرية, Egyptian Men Basketball' % (nm, nm, en, en), rb, rld)

# ---- old slug becomes a redirect stub to the new match page ----
stub = ('<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8"><title>%s</title><meta name="robots" content="noindex">'
        '<link rel="canonical" href="https://egybasketball.com/p/%s"><meta http-equiv="refresh" content="0; url=%s"></head>'
        '<body><p><a href="%s">%s</a></p></body></html>' % (E(H1), SLUG, SLUG, SLUG, E(H1)))
try: oldstub = open(ROOT + '/p/' + OLD, encoding='utf8').read()
except Exception: oldstub = ''
if oldstub != stub: open(ROOT + '/p/' + OLD, 'w', encoding='utf8').write(stub)

# ---- link from super-men.html (idempotent) ----
pm = ROOT + '/p/super-men.html'
t = open(pm, encoding='utf8').read()
t = t.replace(OLD, SLUG)
if SLUG not in t and '<div class="nw">' in t:
    t = t.replace('<div class="nw">', '<div class="nw"><p><a href="%s"><b>مباراة الأهلي والزمالك في كأس السوبر: الموعد والنتيجة والمواجهات السابقة</b></a> | <a href="%s">مواجهات الأهلي والزمالك في كرة السلة</a></p>' % (SLUG, HUB), 1)
open(pm, 'w', encoding='utf8').write(t)
