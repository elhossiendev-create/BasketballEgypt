# -*- coding: utf-8 -*-
"""WBLA 2026 as a standing SEO topic: the tournament pages split by the question people search for.

Builds five focused pages, Arabic and English, from the database plus the published
schedule, and links them from the tournament hub and from each other:

  p/wbla-2026-standings.html   ترتيب المجموعات والتأهل
  p/wbla-2026-schedule.html    جدول المباريات ومواعيد الأدوار الإقصائية والنهائي
  p/wbla-2026-results.html     النتائج
  p/wbla-2026-teams.html       الفرق والأندية المشاركة
  p/wbla-2026-watch.html       أين تُشاهد البطولة (الموقع لا ينقل البث)

Each page carries the tournament's other names in the intro so the search variants land
somewhere real, and each is paired with its English twin (hreflang is normalised by
normalize_hreflang.py). Idempotent: rewrites the same ten files and the same hub block.

Usage: wbla_seo_cluster.py ROOT
"""
import datetime
import html
import json
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = os.environ.get('DB', '/tmp/central/multi_v3.db')
BASE = 'https://egybasketball.com'
TID = 115
E = html.escape
TODAY = datetime.date.today()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbla_team_data import DATA as TDATA  # noqa: E402

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row

# ---------------------------------------------------------------- data
GROUPS = [(r['id'], r['name_ar']) for r in db.execute(
    'select g.id, g.name_ar from groups g join stages s on s.id = g.stage_id '
    'where s.tournament_id = ? order by g.ordinal, g.id', (TID,))]
LETTER = {gid: 'ABC'[i] for i, (gid, _) in enumerate(GROUPS)}

class _LetterMap(dict):
    # knockout / classification matches have no group: never crash, show a dash
    def __missing__(self, k):
        return '—'
LETTER = _LetterMap(LETTER)

TEAMS = {}
for gid, _ in GROUPS:
    for r in db.execute(
            'select t.id, t.name_ar from group_teams gt join teams t on t.id = gt.team_id '
            'where gt.group_id = ? order by gt.rowid', (gid,)):
        TEAMS[r['id']] = dict(id=r['id'], ar=r['name_ar'], gid=gid, letter=LETTER[gid])

SHORT_AR = {
    'Al Ahly Sporting Club (الأهلي)': 'الأهلي (Al Ahly Sporting Club)',
    'C.N.S.S. (سي إن إس إس)': 'C.N.S.S. (سي إن إس إس)',
    'FBA - Friend’s Basketball Association (إف بي إيه)': 'فريندز (FBA)',
    'BRAVEHEARTS Basketball Club (بريف هارتس)': 'BRAVEHEARTS Basketball Club (بريف هارتس)',
    'Ferroviario Maputo (فيروفياريو مابوتو)': 'Ferroviario Maputo (فيروفياريو مابوتو)',
    'Fireball (فاير بول)': 'Fireball (فاير بول)',
    'KPA Women´s Basketball Team (هيئة الموانئ الكينية)': 'الموانئ الكينية (KPA)',
    'REG Women BBC (رواندا للطاقة)': 'REG Women BBC (رواندا للطاقة)',
    'APR WOMEN BBC (الجيش الرواندي)': 'الجيش الرواندي (APR)',
    'Clube Desportivo 1° de Agosto (بريميرو دي أجوستو)': 'بريميرو (Primeiro)',
    'F.A.P Women (القوات المسلحة والشرطة)': 'القوات المسلحة (FAP)',
    'MFM Queens Basketball Basketball (إم إف إم كوينز)': 'إم إف إم كوينز (MFM)',
}

MATCHES = [dict(r) for r in db.execute(
    'select m.id, m.match_date, m.match_time, m.group_id, m.team_a_id a, m.team_b_id b, '
    "m.score_a, m.score_b, m.status, m.is_walkover wo, coalesce(m.notes, '') notes from matches m where m.tournament_id = ? and m.status in ('scheduled','finished') "
    "and m.team_a_id is not null and m.team_b_id is not null "
    'order by m.match_date, m.match_time, m.id', (TID,))]

# FIBA voids a withdrawn team's games: its results count for neither side, so the group table
# matches the official standings exactly (Bravehearts withdrew from group A).
WD_TEAMS = {r[0] for r in db.execute(
    'select s.team_id from standings s join groups g on g.id = s.group_id '
    'join stages st on st.id = g.stage_id where st.tournament_id = ? and coalesce(s.withdrawn,0) = 1',
    (TID,))}

AHLY = 615
AHLY_SLUG = 'wbla-2026-ahly-women-basketball-schedule.html'
HUB = 'wbla-2026.html'
HIST = 'wbla-history.html'
MATCHES_PAGE = 'wbla-2026-matches.html'
STAND = 'wbla-2026-standings.html'
SCHED = 'wbla-2026-schedule.html'
RESULTS = 'wbla-2026-results.html'
TEAMS_PAGE = 'wbla-2026-teams.html'
WATCH = 'wbla-2026-watch.html'
LEADERS = 'wbla-2026-leaders.html'
VENUE = 'صالة الأمير عبد الله الفيصل – الجزيرة بالجزيرة، القاهرة'
KNOCKOUT = [
    ('مباريات تصنيف المراكز ٩-١٢', '١٧ ديسمبر ٢٠٢٦', 'مباراتان'),
    ('ربع النهائي', '١٨ ديسمبر ٢٠٢٦', 'أربع مباريات'),
    ('تصفية المراكز ٥-٨', '١٩ ديسمبر ٢٠٢٦', 'مباراتان'),
    ('نصف النهائي', '١٩ ديسمبر ٢٠٢٦', 'مباراتان'),
    ('تصفية المركزين ٧-٨ والمركزين ٥-٦', '٢٠ ديسمبر ٢٠٢٦', 'مباراتان'),
    ('مباراة المركز الثالث', '٢٠ ديسمبر ٢٠٢٦', 'مباراة واحدة'),
    ('النهائي', '٢٠ ديسمبر ٢٠٢٦', 'مباراة واحدة'),
]
KNOCKOUT_EN = [
    ('9th-12th classification', '17 December 2026', 'two games'),
    ('Quarter-finals', '18 December 2026', 'four games'),
    ('5th-8th classification', '19 December 2026', 'two games'),
    ('Semi-finals', '19 December 2026', 'two games'),
    ('7th-8th and 5th-6th classification', '20 December 2026', 'two games'),
    ('Third-place game', '20 December 2026', 'one game'),
    ('Final', '20 December 2026', 'one game'),
]


def ar_date(d):
    y, mo, dd = d.split('-')
    months = ['', 'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
              'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
    return '%d %s %s' % (int(dd), months[int(mo)], y)


def en_date(d):
    y, mo, dd = d.split('-')
    months = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July',
              'August', 'September', 'October', 'November', 'December']
    return '%d %s %s' % (int(dd), months[int(mo)], y)


def team_ar(tid):
    return TEAMS[tid]['ar']


def team_short(tid):
    return SHORT_AR.get(TEAMS[tid]['ar'], TEAMS[tid]['ar'])


def team_en(tid):
    return TDATA[tid]['en']


def team_slug(tid):
    return 'wbla-team-%d.html' % tid


def country_ar(tid):
    return TDATA[tid]['country_ar']


def country_en(tid):
    return TDATA[tid]['country_en']


def table(gid):
    """win 2 points, loss 1, then point difference, then points scored (same rule as the hub)."""
    rows = {}
    for t in TEAMS.values():
        if t['gid'] != gid:
            continue
        rows[t['id']] = dict(id=t['id'], p=0, w=0, l=0, pf=0, pa=0)
    walk_loss = set()
    for m in MATCHES:
        if m['group_id'] != gid or m['status'] != 'finished':
            continue
        if m['score_a'] is None or m['score_b'] is None:
            continue
        if m['a'] in WD_TEAMS or m['b'] in WD_TEAMS:
            continue
        A, B = rows.get(m['a']), rows.get(m['b'])
        if not A or not B:
            continue
        A['p'] += 1
        B['p'] += 1
        A['pf'] += m['score_a']
        A['pa'] += m['score_b']
        B['pf'] += m['score_b']
        B['pa'] += m['score_a']
        if m['score_a'] > m['score_b']:
            A['w'] += 1
            B['l'] += 1
            if m['wo']: walk_loss.add(B['id'])
        else:
            B['w'] += 1
            A['l'] += 1
            if m['wo']: walk_loss.add(A['id'])
    out = list(rows.values())
    for r in out:
        # FIBA scores a forfeit loss 0 points
        r['pts'] = r['w'] * 2 + r['l'] - (1 if r['id'] in walk_loss else 0)
        r['diff'] = r['pf'] - r['pa']
    out.sort(key=lambda r: (r['id'] in WD_TEAMS, -r['pts'], -r['diff'], -r['pf'], r['id']))
    return out


TABLES = [(gid, gn, table(gid)) for gid, gn in GROUPS]
PLAYED = [m for m in MATCHES if m['status'] == 'finished' and m['score_a'] is not None]
_KO_LABELS = [('ربع النهائي', 'Quarter-final'), ('نصف النهائي', 'Semi-final'),
              ('المركز الثالث', 'Third place'), ('تحديد المركزين ٧–٨', '7th-8th place'),
              ('تحديد المركزين ٥–٦', '5th-6th place'), ('تصفية المراكز ٥–٨', '5th-8th classification'),
              ('تحديد المركزين ٩–١٠', '9th-10th place'), ('تصفية المركزين ٩–١٠', '9th-10th place')]


def _lbl(m, en):
    """Stage label for a result row: the group letter, else the knockout/classification round."""
    if m.get('group_id'):
        return ('Group %s' if en else 'المجموعة %s') % LETTER[m['group_id']]
    note = m.get('notes') or ''
    for ar, ens in _KO_LABELS:
        if ar in note:
            return ens if en else ar
    return 'Group —' if en else 'المجموعة —'

AHLY_GAMES = [m for m in MATCHES if AHLY in (m['a'], m['b'])]

CSS = ('<style>'
       '.wbs{max-width:1000px;margin:0 auto}'
       '.wb-h{background:#1B2A41;color:#fff;border-radius:14px;padding:18px 16px;margin:6px 0 14px}'
       '.wb-h h1{margin:0 0 6px;font-size:23px;line-height:1.35}'
       '.wb-h .sub{color:#FFF4E8;font-size:14px;opacity:.95}'
       '.wb-h .sub2{color:#FFF4E8;font-size:13px;opacity:.85;margin:0 0 4px}'
       '.wb-t{width:100%;border-collapse:collapse;font-size:14px}'
       '.wb-t th{background:#FFF4E8;color:#1B2A41;border:1px solid #f2d9bf;padding:6px}'
       '.wb-t td{border:1px solid #f2d9bf;padding:6px}'
       '.tw{overflow-x:auto;overflow-y:hidden;max-width:100%;-webkit-overflow-scrolling:touch}'
       '.wb-t th,.wb-t td{white-space:nowrap;overflow-wrap:normal}'
       '.wb-t td.l{white-space:normal;overflow-wrap:break-word;min-width:9em}'
       '.wb-note{background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px;'
       'color:#1B2A41;font-size:14px;margin:10px 0}'
       'a.wb-a{color:#E8590C;font-weight:700}'
       '.wbn{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 16px}'
       '.wbn a{background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:7px 11px;'
       'color:#1B2A41;font-weight:700;text-decoration:none;font-size:14px}'
       '.wbn a.on{background:#1B2A41;color:#fff;border-color:#1B2A41}'
       '.res{border:1px solid #f2d9bf;border-radius:12px;padding:10px 12px;margin:0 0 10px;background:#fff}'
       '.rh{font-size:12px;color:#8a6d3b;margin:0 0 6px}'
       '.rb{display:flex;gap:10px}'
       '.rt{flex:1;border-radius:10px;background:#FFF4E8;padding:8px 10px;text-align:center}'
       '.rt b{display:block;font-size:22px;color:#1B2A41;line-height:1.1}'
       '.rt span{display:block;font-size:13px;font-weight:700;color:#1B2A41}'
       '.rt em{display:block;font-size:11px;color:#8a6d3b;font-style:normal}'
       '</style>')


def nav(active, en=False):
    items = [('hub', HUB, 'صفحة البطولة' if not en else 'Tournament hub'),
             ('stand', STAND, 'الترتيب' if not en else 'Standings'),
             ('sched', SCHED, 'جدول المباريات' if not en else 'Schedule'),
             ('res', RESULTS, 'النتائج' if not en else 'Results'),
             ('teams', TEAMS_PAGE, 'الفرق' if not en else 'Teams'),
             ('watch', WATCH, 'أين تشاهد' if not en else 'Where to watch'),
             ('leaders', LEADERS, 'الهدافات' if not en else 'Leaders')]
    out = ['<div class="wbn">']
    for key, href, label in items:
        if en:
            if href == AHLY_SLUG:
                href = 'en-' + href
            elif href not in (HUB, HIST):
                href = 'en-' + href
        cls = ' class="on"' if key == active else ''
        out.append('<a href="%s"%s>%s</a>' % (href, cls, E(label)))
    out.append('<a href="%s">%s</a>' % (HIST, 'تاريخ البطولة' if not en else 'History'))
    out.append('<a href="%s">%s</a>' % (AHLY_SLUG if not en else 'en-' + AHLY_SLUG,
                                          'مباريات الأهلي' if not en else "Al Ahly's games"))
    out.append('</div>')
    return ''.join(out)


def shell(src, dst, body, title, desc, canon, en_href, ar_href, ld=''):
    s = open(src, encoding='utf-8').read()
    a = s.find('<article')
    a = s.find('>', a) + 1
    z = s.find('</article>')
    out = s[:a] + body + s[z:]
    out = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), out, count=1, flags=re.S)
    out = re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*',
                 lambda m: m.group(1) + E(desc), out, count=1)
    out = re.sub(r'(<meta data-seo="1" property="og:title" content=")[^"]*',
                 lambda m: m.group(1) + E(title), out, count=1)
    out = re.sub(r'(<meta name="twitter:title" content=")[^"]*',
                 lambda m: m.group(1) + E(title), out, count=1)
    out = re.sub(r'(<meta name="twitter:description" content=")[^"]*',
                 lambda m: m.group(1) + E(desc), out, count=1)
    out = re.sub(r'(<meta property="og:description" content=")[^"]*',
                 lambda m: m.group(1) + E(desc), out, count=1)
    out = re.sub(r'(<link data-seo="1" rel="canonical" href=")[^"]*',
                 lambda m: m.group(1) + canon, out, count=1)
    out = re.sub(r'(<meta data-seo="1" property="og:url" content=")[^"]*',
                 lambda m: m.group(1) + canon, out, count=1)
    out = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"\s*/?>', '', out)
    alt = ('<link rel="alternate" hreflang="ar" href="%s"/>'
           '<link rel="alternate" hreflang="en" href="%s"/>'
           '<link rel="alternate" hreflang="x-default" href="%s"/>' % (ar_href, en_href, ar_href))
    out = out.replace('</head>', alt + ld + '</head>', 1)
    open(os.path.join(ROOT, dst), 'w', encoding='utf-8').write(out)
    return len(out)


def ld_webpage(url, name, desc, lang):
    o = {"@context": "https://schema.org", "@type": "WebPage", "name": name,
         "description": desc, "inLanguage": lang, "url": url,
         "isPartOf": {"@type": "WebSite", "name": "Egy Basketball",
                      "url": "https://egybasketball.com/"}}
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)


def ld_event(lang, url):
    o = {"@context": "https://schema.org", "@type": "SportsEvent",
         "name": ("بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)" if lang == 'ar'
                  else "Women's Basketball League Africa 2026 (WBLA)"),
         "alternateName": "WBLA 2026",
         "startDate": "2026-12-11", "endDate": "2026-12-20", "sport": "Basketball",
         "eventStatus": "https://schema.org/EventScheduled",
         "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
         "location": {"@type": "Place",
                      "name": "صالة الأمير عبد الله الفيصل – الجزيرة بالجزيرة، القاهرة" if lang == 'ar'
                      else "Prince Abdallah Al Faisal Sports Hall, Cairo",
                      "address": {"@type": "PostalAddress",
                                  "addressLocality": "القاهرة" if lang == 'ar' else "Cairo",
                                  "addressCountry": "EG"}},
         "url": url}
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)


# ---------------------------------------------------------------- Arabic pages
def ar_group_table(gid, full=True):
    rows = [r for gid2, _, rr in TABLES if gid2 == gid for r in rr]
    h = ['<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>الفريق</th>'
         '<th><span class="lg">لعب</span><span class="sm">لع</span></th>'
         '<th><span class="lg">فاز</span><span class="sm">ف</span></th>'
         '<th><span class="lg">خسر</span><span class="sm">خ</span></th>']
    if full:
        h.append('<th>له</th><th>عليه</th>'
                 '<th><span class="lg">الفارق</span><span class="sm">فرق</span></th>')
    h.append('<th><span class="lg">النقاط</span><span class="sm">ن</span></th></tr></thead><tbody>')
    for i, r in enumerate(rows, 1):
        h.append('<tr><td class="n">%d</td><td class="l"><a class="wb-a" href="%s">%s</a>'
                 '<span class="tmm">%s</span></td>'
                 % (i, team_slug(r['id']), E(team_short(r['id'])), E(country_ar(r['id']))))
        h.append('<td class="n">%d</td><td class="n">%d</td><td class="n">%d</td>'
                 % (r['p'], r['w'], r['l']))
        if full:
            h.append('<td class="n">%d</td><td class="n">%d</td>'
                     '<td class="n"><span dir="ltr">%d</span></td>'
                     % (r['pf'], r['pa'], r['diff']))
        h.append('<td class="n"><b>%d</b></td></tr>' % r['pts'])
    h.append('</tbody></table></div>')
    return ''.join(h)



STD_CSS = ('<style>'
           '.sm{display:none}'
           '.tmm{font-size:11px;color:#8a6d3b;font-weight:400;display:inline;margin-right:4px}'
           '.wb-t td.n{white-space:nowrap!important;word-break:normal!important;overflow-wrap:normal!important}'
           '@media(max-width:600px){'
           '.wb-t{font-size:11.5px}'
           '.wb-t th{padding:4px 3px;font-size:10px;white-space:nowrap!important;'
           'word-break:normal!important;overflow-wrap:normal!important}'
           '.wb-t td{padding:4px 3px;white-space:nowrap!important;word-break:normal!important;'
           'overflow-wrap:normal!important}'
           '.wb-t td.l{white-space:normal!important;word-break:break-word!important;'
           'overflow-wrap:anywhere!important;min-width:0;font-size:11.5px;padding:4px 5px}'
           '.lg{display:none}.sm{display:inline}'
           '.tmm{display:block;font-size:10px;line-height:1.3;margin:1px 0 0}'
           '.wb-t td.l{line-height:1.4}'
           '}'
           '</style>')

NAMES_AR = ('بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026)، اللي بتتكتب كمان '
            '«بطولة أفريقيا للأندية للسيدات» و«دوري إفريقيا لكرة السلة للسيدات» و'
            '«دوري أبطال إفريقيا لكرة السلة للسيدات» و«كأس إفريقيا للأندية للسيدات كرة سلة»،')

AR = {}

# ---- 1. standings ----
b = ['<div class="wbs" dir="rtl">', CSS, STD_CSS,
     '<div class="wb-h"><h1>ترتيب مجموعات بطولة إفريقيا للأندية لكرة السلة سيدات 2026</h1>'
     '<div class="sub2">WBLA 2026 · القاهرة · ١١ – ٢٠ ديسمبر ٢٠٢٦</div>'
     '<div class="sub">ثلاث مجموعات · أربعة فرق في كل مجموعة · دوري من دور واحد</div></div>',
     nav('stand'),
     '<p>%s بتقام في %s من ١١ إلى ٢٠ ديسمبر ٢٠٢٦ بمشاركة ١٢ نادي. '
     'الجدول ده بيجمع ترتيب المجموعات الثلاث بنقاط كل فريق، وبيتحدث بعد كل مباراة بتنتهي.</p>'
     % (NAMES_AR, VENUE)]
for gid, gn, rows in TABLES:
    b.append('<h2>المجموعة %s</h2>' % LETTER[gid])
    b.append(ar_group_table(gid))
b.append('<div class="wb-note"><b>إزاي بنحسب النقاط:</b> الفوز بنقطتين، الخسارة بنقطة واحدة، '
         'والانسحاب صفر. لو فريقين اتساووا في النقاط، الأفضل فارق النقاط، وبعده الأكثر تسجيلًا. '
         'أول وثاني كل مجموعة وأفضل فريقين من أصحاب المركز الثالث بيتأهلوا لربع النهائي.</div>')
thirds = []
for gid, gn, rows in TABLES:
    if rows:
        thirds.append(rows[2] if len(rows) > 2 else rows[-1])
thirds.sort(key=lambda r: (-r['pts'], -r['diff'], -r['pf']))
b.append('<h2>ترتيب أصحاب المركز الثالث</h2>')
b.append('<p>أفضل فريقين من أصحاب المركز الثالث في المجموعات الثلاث بيكملوا الثمانية المتأهلين '
         'لربع النهائي. الجدول الحالي مؤقت ومحسوب من النتائج المسجلة، ومش تصنيف تأهل نهائي من فيبا.</p>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>الفريق</th><th>المجموعة</th>'
         '<th>لعب</th><th>فاز</th><th>خسر</th><th>الفارق</th><th>النقاط</th></tr></thead><tbody>')
for i, r in enumerate(thirds, 1):
    b.append('<tr><td>%d</td><td class="l"><a class="wb-a" href="%s">%s</a></td><td>%s</td>'
             '<td>%d</td><td>%d</td><td>%d</td><td>%d</td><td><b>%d</b></td></tr>'
             % (i, team_slug(r['id']), E(team_short(r['id'])), LETTER[TEAMS[r['id']]['gid']],
                r['p'], r['w'], r['l'], r['diff'], r['pts']))
b.append('</tbody></table></div>')
b.append('<p>كل المباريات ونتائجها: <a class="wb-a" href="%s">نتائج البطولة</a> · '
         '<a class="wb-a" href="%s">جدول المباريات</a> · '
         '<a class="wb-a" href="%s">الفرق المشاركة</a> · '
         '<a class="wb-a" href="%s">مباريات الأهلي</a>.</p>'
         % (RESULTS, SCHED, TEAMS_PAGE, AHLY_SLUG))
b.append('</div>')
AR[STAND] = ('ترتيب مجموعات بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) | Egy Basketball',
             'ترتيب المجموعات الثلاث في بطولة إفريقيا للأندية للسيدات 2026 بالقاهرة: النقاط '
             'والفوز والخسارة وفارق النقاط لكل فريق، وترتيب أصحاب المركز الثالث، وقاعدة التأهل '
             'لربع النهائي.',
             'ترتيب مجموعات بطولة إفريقيا للأندية لكرة السلة سيدات 2026', ''.join(b))

# ---- 2. schedule ----
b = ['<div class="wbs" dir="rtl">', CSS,
     '<div class="wb-h"><h1>جدول مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026</h1>'
     '<div class="sub2">WBLA 2026 · من ١١ إلى ٢٠ ديسمبر ٢٠٢٦ · المواعيد بتوقيت القاهرة</div>'
     f'<div class="sub">{len(MATCHES)} مباراة في دور المجموعات · الأدوار الإقصائية من ١٧ إلى ٢٠ ديسمبر</div></div>',
     nav('sched'),
     '<p>%s بتقام في %s. كل مباريات دور المجموعات (١١ – ١٦ ديسمبر) بحسب آخر جدول منشور من فيبا وبتوقيت القاهرة، '
     'والأدوار الإقصائية بتلعب من ١٧ إلى ٢٠ ديسمبر، والنهائي يوم ٢٠ ديسمبر ٢٠٢٦.</p>'
     % (NAMES_AR, VENUE)]
b.append('<h2>مواعيد مباريات الأهلي</h2>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>المباراة</th><th>التاريخ</th>'
         '<th>التوقيت</th><th>المجموعة</th><th>النتيجة</th></tr></thead><tbody>')
for m in AHLY_GAMES:
    opp = m['b'] if m['a'] == AHLY else m['a']
    mine = m['score_a'] if m['a'] == AHLY else m['score_b']
    theirs = m['score_b'] if m['a'] == AHLY else m['score_a']
    if m.get('status') == 'finished' and mine is not None:
        res = ('<td class="n"><b>%d – %d</b></td>' % (mine, theirs))
    else:
        res = '<td>-</td>'
    b.append('<tr><td class="l"><a class="wb-a" href="wbla-match-%d.html">الأهلي × %s</a></td>'
             '<td>%s</td><td>%s</td><td>%s</td>%s</tr>'
             % (m['id'], E(team_short(opp)), ar_date(m['match_date']), m['match_time'],
                LETTER[m['group_id']], res))
b.append('</tbody></table></div>')
b.append('<h2>مباريات دور المجموعات يوم بيوم</h2>')
days = []
for m in MATCHES:
    if m['match_date'] not in days:
        days.append(m['match_date'])
for d in days:
    b.append('<h3>%s</h3>' % ar_date(d))
    b.append('<div class="tw"><table class="wb-t"><thead><tr><th>الوقت</th><th>المجموعة</th>'
             '<th>المباراة</th><th>النتيجة</th></tr></thead><tbody>')
    for m in [x for x in MATCHES if x['match_date'] == d]:
        score = ('%d – %d' % (m['score_a'], m['score_b'])) if m['status'] == 'finished' and m['score_a'] is not None else '—'
        b.append('<tr><td>%s</td><td>%s</td><td class="l">'
                 '<a class="wb-a" href="wbla-match-%d.html">%s</a> × '
                 '<a class="wb-a" href="wbla-match-%d.html">%s</a></td>'
                 '<td dir="ltr">%s</td></tr>'
                 % (m['match_time'], LETTER[m['group_id']], m['id'], E(team_short(m['a'])),
                    m['id'], E(team_short(m['b'])), score))
    b.append('</tbody></table></div>')
b.append('<h2>الأدوار الإقصائية وموعد النهائي</h2>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>الدور</th><th>التاريخ</th>'
         '<th>عدد المباريات</th></tr></thead><tbody>')
for rnd, d, n in KNOCKOUT:
    b.append('<tr><td class="l">%s</td><td>%s</td><td>%s</td></tr>' % (E(rnd), d, n))
b.append('</tbody></table></div>')
b.append('<div class="wb-note">النهائي يوم ٢٠ ديسمبر ٢٠٢٦ في القاهرة. أطراف الأدوار الإقصائية '
         'بتتحدد بعد آخر مباريات دور المجموعات يوم ١٦ ديسمبر، وبنضيف كل مباراة بصفحتها وموعدها '
         'أول ما تتعلن. متابعة الترتيب: <a class="wb-a" href="%s">ترتيب المجموعات</a>.</div>' % STAND)
b.append('</div>')
AR[SCHED] = ('جدول مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026 وموعد النهائي | Egy Basketball',
             'جدول مباريات بطولة إفريقيا للأندية للسيدات 2026 بالقاهرة: كل مباريات دور المجموعات '
             'يوم بيوم بتوقيت القاهرة، ومواعيد ربع النهائي ونصف النهائي والنهائي يوم ٢٠ ديسمبر، '
             'ومواعيد مباريات الأهلي الثلاثة.',
             'جدول مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026', ''.join(b))

# ---- 3. results ----
b = ['<div class="wbs" dir="rtl">', CSS,
     '<div class="wb-h"><h1>نتائج مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026</h1>'
     '<div class="sub2">WBLA 2026 · القاهرة · ١١ – ٢٠ ديسمبر ٢٠٢٦</div>'
     '<div class="sub">كل نتيجة بتتضاف بعد نهاية المباراة مباشرة</div></div>',
     nav('res'),
     '<p>%s بتقام في %s. الصفحة دي بتجمع نتائج كل مباراة انتهت، بالنتيجة وتاريخ المباراة '
     'ولينك صفحة المباراة اللي فيها بيانات الفريقين وإحصاءات اللاعبات من الشيت الرسمي.</p>'
     % (NAMES_AR, VENUE)]
if PLAYED:
    b.append('<h2>النتائج</h2>')
    for m in PLAYED:
        b.append('<div class="res"><div class="rh">%s · %s · %s</div><div class="rb">'
                 % (ar_date(m['match_date']), _lbl(m, False), m['match_time']))
        for tid, sc in ((m['a'], m['score_a']), (m['b'], m['score_b'])):
            b.append('<div class="rt"><span>%s</span><em>%s</em><b>%d</b></div>'
                     % (E(team_short(tid)), E(country_ar(tid)), sc))
        b.append('</div><p style="margin:8px 0 0;font-size:13px">'
                 '<a class="wb-a" href="wbla-match-%d.html">صفحة المباراة والإحصاءات</a></p></div>'
                 % m['id'])
else:
    b.append('<div class="wb-note">أول مباراة في البطولة يوم ١١ ديسمبر ٢٠٢٦، وكل نتيجة بتتضاف هنا '
             'بعد نهايتها. جدول المواعيد كامل على <a class="wb-a" href="%s">صفحة جدول المباريات</a>.</div>'
             % SCHED)
b.append('<h2>ملخص النتائج</h2>')
_GRP = [m for m in MATCHES if m.get('group_id')]
# knockout rounds only: classification/placement games (تصفية / تحديد المراكز) are not knockout rounds
_KO = [m for m in MATCHES if not m.get('group_id')]
_grp_done = len([m for m in _GRP if m['status'] == 'finished' and m['score_a'] is not None])
_ko_done = len([m for m in _KO if m['status'] == 'finished' and m['score_a'] is not None])
b.append('<p>عدد مباريات دور المجموعات المنتهية: <b>%d</b> من %d. '
         'ومباريات الأدوار الإقصائية وتصفية المراكز المنتهية: <b>%d</b> من %d. '
         'الترتيب بعد النتائج: <a class="wb-a" href="%s">ترتيب المجموعات</a>. '
         'المباريات الجاية: <a class="wb-a" href="%s">جدول المباريات</a>.</p>'
         % (_grp_done, len(_GRP), _ko_done, len(_KO), STAND, SCHED))
b.append('</div>')
AR[RESULTS] = ('نتائج مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) | Egy Basketball',
               'نتائج مباريات بطولة إفريقيا للأندية للسيدات 2026 بالقاهرة: كل مباراة انتهت '
               'بنتيجتها وتاريخها، مع لينكات صفحات المباريات وإحصاءات اللاعبات، ونتائج الأهلي.',
               'نتائج مباريات بطولة إفريقيا للأندية لكرة السلة سيدات 2026', ''.join(b))

# ---- 4. teams ----
b = ['<div class="wbs" dir="rtl">', CSS,
     '<div class="wb-h"><h1>الفرق المشاركة في بطولة إفريقيا للأندية لكرة السلة سيدات 2026</h1>'
     '<div class="sub2">WBLA 2026 · ١٢ نادياً من ١١ دولة · القاهرة</div>'
     '<div class="sub">الأهلي المصري هو النادي المصري الوحيد في البطولة</div></div>',
     nav('teams'),
     '<p>%s بيشارك فيها ١٢ نادي من ١١ دولة، موزعين على ثلاث مجموعات. '
     'الأهلي المصري مستضف البطولة وحامل لقب ٢٠٢٥ وممثل مصر الوحيد فيها.</p>' % NAMES_AR]
for gid, gn, rows in TABLES:
    b.append('<h2>المجموعة %s</h2>' % LETTER[gid])
    b.append('<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>الفريق</th>'
             '<th>الاسم الرسمي</th><th>البلد</th><th>المدينة</th></tr></thead><tbody>')
    for i, r in enumerate(rows, 1):
        d = TDATA[r['id']]
        b.append('<tr><td>%d</td><td class="l"><a class="wb-a" href="%s">%s</a></td>'
                 '<td dir="ltr" class="l">%s</td><td>%s</td><td>%s</td></tr>'
                 % (i, team_slug(r['id']), E(TEAMS[r['id']]['ar']), E(d['en']),
                    E(d['country_ar']), E(d['city_ar'])))
    b.append('</tbody></table></div>')
b.append('<h2>الأندية المشاركة</h2>')
b.append('<p>كل نادي من الاثنا عشر له صفحة على الموقع فيها بياناته ومدربه ولاعباته ومبارياته في '
         'البطولة: <a class="wb-a" href="%s">الأهلي</a> · <a class="wb-a" href="%s">فيروفياريو</a> · '
         '<a class="wb-a" href="%s">بريميرو دي أجوستو</a> · <a class="wb-a" href="%s">CNSS</a> · '
         'والباقي من <a class="wb-a" href="%s">صفحة البطولة</a>.</p>'
         % (team_slug(615), team_slug(619), team_slug(624), team_slug(616), HUB))
b.append('</div>')
AR[TEAMS_PAGE] = ('الفرق المشاركة في بطولة إفريقيا للأندية لكرة السلة سيدات 2026 | Egy Basketball',
                  'الأندية الاثنا عشر المشاركة في بطولة إفريقيا للأندية للسيدات 2026 بالقاهرة، '
                  'بأسمائها الرسمية وبلدها ومجموعتها، مع صفحة لكل فريق وبياناته ولاعباته.',
                  'الفرق المشاركة في بطولة إفريقيا للأندية لكرة السلة سيدات 2026', ''.join(b))

# ---- 5. watch ----
b = ['<div class="wbs" dir="rtl">', CSS,
     '<div class="wb-h"><h1>أين تشاهد بطولة إفريقيا للأندية لكرة السلة سيدات 2026</h1>'
     '<div class="sub2">WBLA 2026 · القاهرة · ١١ – ٢٠ ديسمبر ٢٠٢٦</div>'
     '<div class="sub">القنوات والمنصات اللي بتنقل البطولة</div></div>',
     nav('watch'),
     '<p>%s بتقام في %s. الصفحة دي بتقول البطولة بتتشاف فين. '
     '<b>الموقع مش بينقل المباريات ومش بيوفر بث مباشر</b>، وكل اللي بيعرضه هو المواعيد والنتائج '
     'والترتيب وإحصاءات المباريات.</p>' % (NAMES_AR, VENUE)]
b.append('<h2>البث الرسمي أونلاين</h2>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>المنصة</th><th>إيه اللي بتقدمه</th>'
         '<th>الرابط</th></tr></thead><tbody>')
b.append('<tr><td class="l"><b>Okapi Sports Network (OSN)</b></td>'
         '<td class="l">الشريك الرسمي لنقل البطولة: بث مباشر لكل مباريات WBLA 2026، '
         'ومباريات كاملة معادة بعد نهايتها.</td>'
         '<td dir="ltr" class="l"><a class="wb-a" href="https://watch.okapisports.com/" '
         'target="_blank" rel="noopener">watch.okapisports.com</a></td></tr>')
b.append('<tr><td class="l"><b>يوتيوب</b></td>'
         '<td class="l">مباريات البطولة بتتنشر على يوتيوب، وروباي سبورت بتجمع لينك البث لكل '
         'مباراة في صفحة البث عندها.</td>'
         '<td dir="ltr" class="l"><a class="wb-a" href="https://www.rubaisport.com/broadcasts" '
         'target="_blank" rel="noopener">rubaisport.com/broadcasts</a></td></tr>')
b.append('</tbody></table></div>')
b.append('<h2>حضور المباريات في الصالة</h2>')
b.append('<p>مباريات دور المجموعات بتتلعب في %s، وهي صالة النادي الأهلي في الجزيرة. '
         'مواعيد كل يوم على <a class="wb-a" href="%s">صفحة جدول المباريات</a>، '
         'ومواعيد الأهلي على <a class="wb-a" href="%s">صفحة مباريات الأهلي</a>.</p>'
         % (VENUE, SCHED, AHLY_SLUG))
b.append('<h2>النتائج أول بأول</h2>')
b.append('<p>بنحدّث <a class="wb-a" href="%s">صفحة النتائج</a> بعد نهاية كل مباراة، '
         'و<a class="wb-a" href="%s">ترتيب المجموعات</a> بيتحرك مع كل نتيجة. '
         'صفحة كل مباراة فيها بيانات الفريقين وإحصاءات اللاعبات من الشيت الرسمي.</p>'
         % (RESULTS, STAND))
b.append('<div class="wb-note">الصفحة دي بتتحدث لو اتغيرت منصة النقل. الموقع مش بيعرض أي بث '
         'أو فيديو للمباريات، ومش مسؤول عن أي مشكلة في البث على المنصات التانية.</div>')
b.append('</div>')
AR[WATCH] = ('أين تشاهد بطولة إفريقيا للأندية لكرة السلة سيدات 2026: القنوات الناقلة والبث المباشر | Egy Basketball',
             'البطولة بتتذاع فين؟ البث الرسمي لمباريات بطولة إفريقيا للأندية للسيدات 2026 على '
             'Okapi Sports Network، مع لينك يوتيوب لكل مباراة، وحضور المباريات في صالة الأهلي '
             'بالجزيرة. الموقع مش بينقل البث.',
             'أين تشاهد بطولة إفريقيا للأندية لكرة السلة سيدات 2026', ''.join(b))

SHELL_AR = ROOT + '/p/wbla-2026.html'
for slug, (title, desc, h1, body) in AR.items():
    url = '%s/p/%s' % (BASE, slug)
    en_url = '%s/en/p/en-%s' % (BASE, slug)
    ld = ld_event('ar', url) + ld_webpage(url, title, desc, 'ar')
    n = shell(SHELL_AR, 'p/' + slug, body, title, desc, url, en_url, url, ld)
    print('ar', slug, n)
# ---------------------------------------------------------------- English pages
EN = {}

NAMES_EN = ("The Women's Basketball League Africa 2026 (WBLA 2026), also searched as "
            "\"Africa Women's Basketball League\" and \"African women's basketball club championship\",")


def EL(u):
    """English twin of a cluster link (the English pages sit in en/p/)."""
    if u in (HUB, HIST) or u.startswith('wbla-team-') or u.startswith('wbla-match-'):
        return u
    return 'en-' + u


def en_group_table(gid):
    rows = [r for gid2, _, rr in TABLES if gid2 == gid for r in rr]
    h = ['<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>Team</th>'
         '<th><span class="lg">P</span><span class="sm">P</span></th>'
         '<th><span class="lg">W</span><span class="sm">W</span></th>'
         '<th><span class="lg">L</span><span class="sm">L</span></th>'
         '<th><span class="lg">PF</span><span class="sm">PF</span></th>'
         '<th><span class="lg">PA</span><span class="sm">PA</span></th>'
         '<th><span class="lg">Diff</span><span class="sm">+/-</span></th>'
         '<th><span class="lg">Pts</span><span class="sm">Pts</span></th></tr></thead><tbody>']
    for i, r in enumerate(rows, 1):
        h.append('<tr><td class="n">%d</td><td class="l"><a class="wb-a" href="%s">%s</a>'
                 '<span class="tmm">%s</span></td>'
                 % (i, team_slug(r['id']), E(team_en(r['id'])), E(country_en(r['id']))))
        h.append('<td class="n">%d</td><td class="n">%d</td><td class="n">%d</td>'
                 '<td class="n">%d</td><td class="n">%d</td><td class="n">%d</td>'
                 '<td class="n"><b>%d</b></td></tr>'
                 % (r['p'], r['w'], r['l'], r['pf'], r['pa'], r['diff'], r['pts']))
    h.append('</tbody></table></div>')
    return ''.join(h)


# ---- 1. standings ----
b = ['<div class="wbs" dir="ltr" style="text-align:left">', CSS, STD_CSS,
     '<div class="wb-h"><h1>WBLA 2026 standings: the three groups</h1>'
     '<div class="sub2">Women\'s Basketball League Africa 2026 · Cairo · 11-20 December 2026</div>'
     '<div class="sub">Three groups of four · single round-robin · every table updates with each result</div></div>',
     nav('stand', en=True),
     '<p>%s is played at the Prince Abdallah Al Faisal Sports Hall in Cairo from 11 to 20 December 2026 '
     'with 12 clubs. The three group tables below carry every team\'s points, and they move as soon as a '
     'game finishes.</p>' % NAMES_EN]
for gid, gn, rows in TABLES:
    b.append('<h2>Group %s</h2>' % LETTER[gid])
    b.append(en_group_table(gid))
b.append('<div class="wb-note"><b>How points work:</b> a win is worth two points, a loss one, a withdrawal '
         'none. Ties are broken by point differential, then by points scored. The top two in each group plus '
         'the two best third-placed teams reach the quarter-finals.</div>')
b.append('<h2>Ranking of the third-placed teams</h2>')
b.append('<p>The two best third-placed teams complete the quarter-final line-up. This table is provisional, based on results recorded so far, and is not FIBA’s final qualification ranking.</p>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>Team</th><th>Group</th>'
         '<th>P</th><th>W</th><th>L</th><th>Diff</th><th>Pts</th></tr></thead><tbody>')
for i, r in enumerate(thirds, 1):
    b.append('<tr><td>%d</td><td class="l"><a class="wb-a" href="%s">%s</a></td><td>%s</td>'
             '<td>%d</td><td>%d</td><td>%d</td><td>%d</td><td><b>%d</b></td></tr>'
             % (i, team_slug(r['id']), E(team_en(r['id'])), LETTER[TEAMS[r['id']]['gid']],
                r['p'], r['w'], r['l'], r['diff'], r['pts']))
b.append('</tbody></table></div>')
b.append('<p><a class="wb-a" href="%s">Results</a> · <a class="wb-a" href="%s">Schedule</a> · '
         '<a class="wb-a" href="%s">Teams</a> · <a class="wb-a" href="%s">Al Ahly\'s games</a></p>'
         % (EL(RESULTS), EL(SCHED), EL(TEAMS_PAGE), EL(AHLY_SLUG)))
b.append('</div>')
EN[STAND] = ('WBLA 2026 standings: the three groups | Egy Basketball',
             'The three group tables at the Women\'s Basketball League Africa 2026 in Cairo: points, wins, '
             'losses and point differential for every club, the ranking of the third-placed teams and how '
             'the quarter-final places are decided.',
             'WBLA 2026 standings: the three groups', ''.join(b))

# ---- 2. schedule ----
b = ['<div class="wbs" dir="ltr" style="text-align:left">', CSS,
     '<div class="wb-h"><h1>WBLA 2026 schedule: every game and the final</h1>'
     '<div class="sub2">Women\'s Basketball League Africa 2026 · 11-20 December 2026 · Cairo time</div>'
     '<div class="sub">18 group games · knockout rounds 17-20 December</div></div>',
     nav('sched', en=True),
     '<p>%s is played at the Prince Abdallah Al Faisal Sports Hall in Cairo. All times are Cairo time '
     '(UTC+2). The group phase runs 11-16 December, the knockout rounds 17-20 December, and the final is on '
     '20 December 2026.</p>' % NAMES_EN]
b.append('<h2>Al Ahly\'s three group games</h2>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>Game</th><th>Date</th><th>Time</th>'
         '<th>Group</th><th>Score</th></tr></thead><tbody>')
for m in AHLY_GAMES:
    opp = m['b'] if m['a'] == AHLY else m['a']
    mine = m['score_a'] if m['a'] == AHLY else m['score_b']
    theirs = m['score_b'] if m['a'] == AHLY else m['score_a']
    res = ('<td dir="ltr"><b>%d - %d</b></td>' % (mine, theirs)) if (
        m['status'] == 'finished' and mine is not None) else '<td>-</td>'
    b.append('<tr><td class="l"><a class="wb-a" href="wbla-match-%d.html">Al Ahly v %s</a></td>'
             '<td>%s</td><td>%s</td><td>%s</td>%s</tr>'
             % (m['id'], E(team_en(opp)), en_date(m['match_date']), m['match_time'],
                LETTER[m['group_id']], res))
b.append('</tbody></table></div>')
b.append('<h2>Group phase, day by day</h2>')
for d in days:
    b.append('<h3>%s</h3>' % en_date(d))
    b.append('<div class="tw"><table class="wb-t"><thead><tr><th>Time</th><th>Group</th>'
             '<th>Game</th><th>Score</th></tr></thead><tbody>')
    for m in [x for x in MATCHES if x['match_date'] == d]:
        score = ('%d - %d' % (m['score_a'], m['score_b'])) if m['status'] == 'finished' and m['score_a'] is not None else '-'
        b.append('<tr><td>%s</td><td>%s</td><td class="l">'
                 '<a class="wb-a" href="wbla-match-%d.html">%s</a> v '
                 '<a class="wb-a" href="wbla-match-%d.html">%s</a></td>'
                 '<td dir="ltr">%s</td></tr>'
                 % (m['match_time'], LETTER[m['group_id']], m['id'], E(team_en(m['a'])),
                    m['id'], E(team_en(m['b'])), score))
    b.append('</tbody></table></div>')
b.append('<h2>Knockout rounds and the final</h2>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>Round</th><th>Date</th>'
         '<th>Games</th></tr></thead><tbody>')
for rnd, d, n in KNOCKOUT_EN:
    b.append('<tr><td class="l">%s</td><td>%s</td><td>%s</td></tr>' % (E(rnd), d, n))
b.append('</tbody></table></div>')
b.append('<div class="wb-note">The final is on 20 December 2026 in Cairo. Knockout pairings follow the last '
         'group games on 16 December, and each game is added here with its own page and tip-off time as soon '
         'as it is set. Standings: <a class="wb-a" href="%s">the three groups</a>.</div>' % EL(STAND))
b.append('</div>')
EN[SCHED] = ('WBLA 2026 schedule: fixtures, times and the final | Egy Basketball',
             'Every game at the Women\'s Basketball League Africa 2026 in Cairo: the group phase day by day '
             'in Cairo time, the quarter-final, semi-final and final dates in December 2026, and Al Ahly\'s '
             'three group games.',
             'WBLA 2026 schedule: every game and the final', ''.join(b))

# ---- 3. results ----
b = ['<div class="wbs" dir="ltr" style="text-align:left">', CSS,
     '<div class="wb-h"><h1>WBLA 2026 results</h1>'
     '<div class="sub2">Women\'s Basketball League Africa 2026 · Cairo · 11-20 December 2026</div>'
     '<div class="sub">Every score is added when the game ends</div></div>',
     nav('res', en=True),
     '<p>%s runs at the Prince Abdallah Al Faisal Sports Hall in Cairo. This page lists every finished game '
     'with its score, date and a link to the game page, which carries both rosters and the player stats from '
     'the official scoresheet.</p>' % NAMES_EN]
if PLAYED:
    b.append('<h2>Results</h2>')
    for m in PLAYED:
        b.append('<div class="res"><div class="rh">%s · %s · %s</div><div class="rb">'
                 % (en_date(m['match_date']), _lbl(m, True), m['match_time']))
        for tid, sc in ((m['a'], m['score_a']), (m['b'], m['score_b'])):
            b.append('<div class="rt"><span>%s</span><em>%s</em><b>%d</b></div>'
                     % (E(team_en(tid)), E(country_en(tid)), sc))
        b.append('</div><p style="margin:8px 0 0;font-size:13px">'
                 '<a class="wb-a" href="wbla-match-%d.html">Game page and stats</a></p></div>' % m['id'])
else:
    b.append('<div class="wb-note">The first game is on 11 December 2026; every result is added here when it '
             'ends. The full fixture list is on the <a class="wb-a" href="%s">schedule page</a>.</div>' % EL(SCHED))
b.append('<h2>Results at a glance</h2>')
_GRP_EN = [m for m in MATCHES if m.get('group_id')]
_KO_EN = [m for m in MATCHES if not m.get('group_id')]
_grp_done_en = len([m for m in _GRP_EN if m['status'] == 'finished' and m['score_a'] is not None])
_ko_done_en = len([m for m in _KO_EN if m['status'] == 'finished' and m['score_a'] is not None])
b.append('<p><b>%d</b> of the %d group games have finished. Knockout and classification games finished: <b>%d</b> of %d. '
         'Standings after those results: <a class="wb-a" href="%s">the three groups</a>. '
         'Upcoming games: <a class="wb-a" href="%s">schedule</a>.</p>'
         % (_grp_done_en, len(_GRP_EN), _ko_done_en, len(_KO_EN), EL(STAND), EL(SCHED)))
b.append('</div>')
EN[RESULTS] = ('WBLA 2026 results: every score | Egy Basketball',
               'Results from the Women\'s Basketball League Africa 2026 in Cairo: every finished game with its '
               'score and date, links to the game pages with player stats, and Al Ahly\'s results.',
               'WBLA 2026 results', ''.join(b))

# ---- 4. teams ----
b = ['<div class="wbs" dir="ltr" style="text-align:left">', CSS,
     '<div class="wb-h"><h1>WBLA 2026 teams: the twelve clubs</h1>'
     '<div class="sub2">Women\'s Basketball League Africa 2026 · 12 clubs from 11 countries</div>'
     '<div class="sub">Al Ahly Sporting Club are the only Egyptian club in the field</div></div>',
     nav('teams', en=True),
     '<p>%s brings 12 clubs from 11 countries to Cairo, drawn into three groups of four. Al Ahly Sporting Club are the '
     'hosts, the 2025 champions and Egypt\'s only representative.</p>' % NAMES_EN]
for gid, gn, rows in TABLES:
    b.append('<h2>Group %s</h2>' % LETTER[gid])
    b.append('<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>Club</th><th>Country</th>'
             '<th>City</th></tr></thead><tbody>')
    for i, r in enumerate(rows, 1):
        d = TDATA[r['id']]
        b.append('<tr><td>%d</td><td class="l"><a class="wb-a" href="%s">%s</a></td>'
                 '<td>%s</td><td>%s</td></tr>'
                 % (i, team_slug(r['id']), E(d['en']), E(d['country_en']), E(d['city_en'])))
    b.append('</tbody></table></div>')
b.append('<h2>The clubs</h2>')
b.append('<p>Each of the twelve has its own page with the club data, its coach, its players and its games in '
         'the tournament: <a class="wb-a" href="%s">Al Ahly</a> · <a class="wb-a" href="%s">Ferroviário de '
         'Maputo</a> · <a class="wb-a" href="%s">Clube Desportivo 1° de Agosto</a> · <a class="wb-a" href="%s">CNSS</a> · '
         'the rest from the <a class="wb-a" href="%s">tournament hub</a>.</p>'
         % (team_slug(615), team_slug(619), team_slug(624), team_slug(616), HUB))
b.append('</div>')
EN[TEAMS_PAGE] = ('WBLA 2026 teams: the twelve clubs | Egy Basketball',
                  'The twelve clubs at the Women\'s Basketball League Africa 2026 in Cairo, with their official '
                  'names, countries and groups, and a page for each club with its roster and games.',
                  'WBLA 2026 teams: the twelve clubs', ''.join(b))

# ---- 5. watch ----
b = ['<div class="wbs" dir="ltr" style="text-align:left">', CSS,
     '<div class="wb-h"><h1>Where to watch WBLA 2026</h1>'
     '<div class="sub2">Women\'s Basketball League Africa 2026 · Cairo · 11-20 December 2026</div>'
     '<div class="sub">The streams and platforms carrying the tournament</div></div>',
     nav('watch', en=True),
     '<p>%s is played at the Prince Abdallah Al Faisal Sports Hall in Cairo. This page says where the games '
     'can be watched. <b>This site does not stream games and has no live video of its own</b>; it carries the '
     'fixtures, results, standings and game stats.</p>' % NAMES_EN]
b.append('<h2>Official online coverage</h2>')
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>Platform</th><th>What it carries</th>'
         '<th>Link</th></tr></thead><tbody>')
b.append('<tr><td class="l"><b>Okapi Sports Network (OSN)</b></td>'
         '<td class="l">The tournament\'s official broadcast partner: live coverage of every WBLA 2026 game, '
         'plus full-game replays.</td>'
         '<td dir="ltr" class="l"><a class="wb-a" href="https://watch.okapisports.com/" target="_blank" '
         'rel="noopener">watch.okapisports.com</a></td></tr>')
b.append('<tr><td class="l"><b>YouTube</b></td>'
         '<td class="l">Tournament games are published on YouTube; RubaiSport collects the live link for each '
         'game on its broadcasts page.</td>'
         '<td dir="ltr" class="l"><a class="wb-a" href="https://www.rubaisport.com/broadcasts" target="_blank" '
         'rel="noopener">rubaisport.com/broadcasts</a></td></tr>')
b.append('</tbody></table></div>')
b.append('<h2>Watching in the arena</h2>')
b.append('<p>Group games are played at the Prince Abdallah Al Faisal Sports Hall, Al Ahly\'s hall in Gezira, '
         'Cairo. Daily tip-off times are on the <a class="wb-a" href="%s">schedule page</a>, and Al Ahly\'s '
         'games on <a class="wb-a" href="%s">their own page</a>.</p>' % (EL(SCHED), EL(AHLY_SLUG)))
b.append('<h2>Scores as they land</h2>')
b.append('<p>We update the <a class="wb-a" href="%s">results page</a> when each game ends, and the '
         '<a class="wb-a" href="%s">group tables</a> move with every result. Each game page carries both '
         'rosters and the player stats from the official scoresheet.</p>' % (EL(RESULTS), EL(STAND)))
b.append('<div class="wb-note">This page is updated if the broadcast arrangements change. This site shows no '
         'stream and no game video, and is not responsible for playback problems on the platforms above.</div>')
b.append('</div>')
EN[WATCH] = ('Where to watch WBLA 2026: TV, streaming and the arena | Egy Basketball',
             'How to watch the Women\'s Basketball League Africa 2026: official live coverage on Okapi Sports '
             'Network, the YouTube feed for each game, and the arena in Cairo. This site does not stream the '
             'tournament.',
             'Where to watch WBLA 2026', ''.join(b))

SHELL_EN = ROOT + '/en/p/wbla-2026.html'
for slug, (title, desc, h1, body) in EN.items():
    url = '%s/en/p/en-%s' % (BASE, slug)
    ar_url = '%s/p/%s' % (BASE, slug)
    ld = ld_event('en', url) + ld_webpage(url, title, desc, 'en')
    n = shell(SHELL_EN, 'en/p/en-' + slug, body, title, desc, url, url, ar_url, ld)
    print('en', slug, n)


# ---------------------------------------------------------------- leaders page (from the stored box scores)
MIN_GAMES = 2


def _mins(t):
    if not t:
        return 0.0
    if ':' in str(t):
        a, b = str(t).split(':')[:2]
        return int(a) + int(b) / 60.0
    try:
        return float(t)
    except ValueError:
        return 0.0


_agg = {}
for _r in db.execute(
        "select b.name_en name, b.team_id team, b.match_id mid, b.pts, b.trb, b.ast, b.minutes, "
        "b.st, b.blk, b.fgm, b.fga, b.ftm, b.fta, b.tov, b.eff "
        "from box_scores b join matches m on m.id = b.match_id "
        "where m.tournament_id = 115 and b.row_type = 'player'"):
    k = (_r['name'], _r['team'])
    a = _agg.setdefault(k, dict(name=_r['name'], team=_r['team'], games=set(), pts=0, trb=0,
                                ast=0, mins=0.0, last=0))
    a['games'].add(_r['mid'])
    a['pts'] += _r['pts'] or 0
    a['trb'] += _r['trb'] or 0
    a['ast'] += _r['ast'] or 0
    a['mins'] += _mins(_r['minutes'])
    a['last'] = max(a['last'], _r['mid'])
    # official efficiency: stored on the row when the sheet carried it, otherwise from its own terms
    _eff = _r['eff']
    if _eff is None and _r['fga'] is not None and _r['fta'] is not None:
        _eff = ((_r['pts'] or 0) + (_r['trb'] or 0) + (_r['ast'] or 0) + (_r['st'] or 0)
                + (_r['blk'] or 0) - ((_r['fga'] or 0) - (_r['fgm'] or 0))
                - ((_r['fta'] or 0) - (_r['ftm'] or 0)) - (_r['tov'] or 0))
    # a line without the shooting terms cannot be rated honestly - it is left out, not guessed
    # a player whose earlier match carried no EFF keeps accumulating instead of crashing the page build
    a['eff'] = ((a.get('eff') or 0) + _eff) if _eff is not None else a.get('eff')
    if _eff is None:
        a['partial'] = True
LROWS = []
for a in _agg.values():
    g = len(a['games']) or 1
    a['g'] = g
    a['mpg'] = a['mins'] / g
    # the site's own rating: official efficiency per 40 minutes, players under 10 minutes not ranked
    a['rate'] = ((a['eff'] * 40.0 / a['mins'])
                 if (a['eff'] is not None and not a.get('partial') and a['mins'] >= 10) else None)
    LROWS.append(a)
QUAL = [r for r in LROWS if r['rate'] is not None]


def ltable(rows, key, ar_label, en_label, en=False):
    out = ['<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th class="gp">%s</th><th class="tc">%s</th>'
           '<th>%s</th><th>%s</th></tr></thead><tbody>'
           % ('Player' if en else 'اللاعبة', 'Team' if en else 'الفريق',
              'GP' if en else 'مباريات', ar_label if not en else en_label)]
    ranked = sorted(rows, key=lambda r: (-r[key], -r['g'], r['name']))[:10]
    for i, r in enumerate(ranked, 1):
        avg = '%.1f' % (r[key] / r['g']) if r['g'] else '0.0'
        out.append('<tr><td>%d</td><td class="l">%s<span class="tmm">· %s</span></td>'
                   '<td class="l tc"><a class="wb-a" href="%s">%s</a></td>'
                   '<td class="gp">%d</td><td><b>%d</b> <span style="font-size:11px;color:#8a6d3b">(%s)</span></td></tr>'
                   % (i, E(r['name']), E(team_en(r['team'])), team_slug(r['team']),
                      E(team_en(r['team'])), r['g'], r[key], avg))
    out.append('</tbody></table></div>')
    return ''.join(out)


def ltable_rate(rows, en=False):
    """The site's own best-player table: rating per game, then the three stats behind it."""
    out = ['<div class="tw"><table class="wb-t"><thead><tr><th>#</th><th class="gp">%s</th><th class="tc">%s</th>'
           '<th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>'
           % ('Player' if en else 'اللاعبة', 'Team' if en else 'الفريق', 'GP' if en else 'مباريات',
              'Rating' if en else 'التقييم', 'PTS' if en else 'النقاط', 'REB' if en else 'المتابعات',
              'AST' if en else 'التمريرات')]
    rows = [r for r in rows if r['rate'] is not None]
    ranked = sorted(rows, key=lambda r: (-r['rate'], -(r['mins'] or 0), r['name'] or ''))[:10]
    for i, r in enumerate(ranked, 1):
        out.append('<tr><td>%d</td><td class="l">%s<span class="tmm">· %s</span></td>'
                   '<td class="l tc"><a class="wb-a" href="%s">%s</a></td><td class="gp">%d</td>'
                   '<td><b>%.1f</b></td><td>%.1f</td><td>%.1f</td><td>%.1f</td></tr>'
                   % (i, E(r['name']), E(team_en(r['team'])), team_slug(r['team']),
                      E(team_en(r['team'])), r['g'],
                      r['rate'], r['pts'] / r['g'], r['trb'] / r['g'], r['ast'] / r['g']))
    out.append('</tbody></table></div>')
    return ''.join(out)


LEA_CSS = ('<style>'
           '.tmm{display:none}'
           '@media(max-width:600px){'
           '.wb-t{font-size:11.5px}'
           '.wb-t th{padding:3px 2px;font-size:9.5px;white-space:nowrap}'
           '.wb-t td.gp,.wb-t th.gp{display:none}'
           '.wb-t td{padding:3px 3px}'
           '.wb-t td.l{font-size:11.5px;padding:3px 4px;white-space:normal;'
           'overflow-wrap:anywhere;min-width:0}'
           '.wb-t td.tc,.wb-t th.tc{display:none}'
           '.tmm{display:block;font-size:10px;color:#8a6d3b;line-height:1.25;font-weight:400}'
           '}'
           '</style>')


b = ['<div class="wbs" dir="rtl">', CSS, LEA_CSS,
     '<div class="wb-h"><h1>هدافات وإحصاءات لاعبات بطولة إفريقيا للأندية لكرة السلة سيدات 2026</h1>'
     '<div class="sub2">WBLA 2026 · القاهرة · ١١ – ٢٠ ديسمبر ٢٠٢٦</div>'
     '<div class="sub">النقاط والمتابعات والتمريرات · المتوسط لكل مباراة · من الشيت الرسمي</div></div>',
     nav('leaders'),
     '<p>%s الأرقام هنا محسوبة من جداول اللاعبات اللي بتتنقل من الشيت الرسمي لكل مباراة، '
     'وبتتحدث بعد كل مباراة. القائمة الرئيسية بتشمل اللاعبات اللي لعبت %d مباريات على الأقل، '
     'عشان مباراة واحدة ما تتصدرش الجدول.</p>'
     '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:9px 12px;font-size:14px">'
     'ملاحظة: الترتيب محسوب من المباريات اللي عندنا بوكس سكور لاعبات ليها بس، فمش مقارنة كاملة لكل البطولة '
     'لحد ما باقي مباريات الفرق التانية تتسجل.</p>' % (NAMES_AR, MIN_GAMES)]
b.append('<h2>أفضل لاعبة حتى الآن</h2>')
if QUAL:
    b.append(ltable_rate(QUAL))
else:
    b.append('<div class="wb-note">الترتيب بيفتح لما كل لاعبة تلعب %d مباريات على الأقل. '
             'لحد دلوقتي اتلعب %d مباراة في البطولة، فالجدول ده أفضل رقم في مباراة واحدة '
             'لكل لاعبة، مش ترتيب تراكمي.</div>' % (MIN_GAMES, len(PLAYED)))
    b.append(ltable_rate(LROWS))
b.append('<div class="wb-note"><b>التقييم:</b> الكفاءة الرسمية (النقاط + المتابعات + التمريرات + '
         'السرقات + التصديات، ناقص الرميات الحرة والرميات من الملعب اللي ضاعت، وناقص فقدان الكرة) '
         'لكل ٤٠ دقيقة لعب؛ واللاعبة لازم تكون لعبت ١٠ دقايق على الأقل علشان تتحسب. '
         'ده تقييم الموقع، مش جائزة رسمية ولا ترتيب معتمد من البطولة.</div>')
if QUAL:
    b.append('<h2>الهدافات</h2>')
    b.append(ltable(QUAL, 'pts', 'النقاط', 'PTS'))
    b.append('<h2>أكثر متابعات</h2>')
    b.append(ltable(QUAL, 'trb', 'المتابعات', 'REB'))
    b.append('<h2>أكثر تمريرات حاسمة</h2>')
    b.append(ltable(QUAL, 'ast', 'التمريرات', 'AST'))
else:
    if LROWS:
        b.append('<h2>أفضل أرقام في المباريات الملعوبة</h2>')
        b.append(ltable(LROWS, 'pts', 'النقاط', 'PTS'))
        b.append(ltable(LROWS, 'trb', 'المتابعات', 'REB'))
        b.append(ltable(LROWS, 'ast', 'التمريرات', 'AST'))
b.append('<p>كل مباراة وصفحتها وإحصاءات فريقها: <a class="wb-a" href="%s">النتائج</a> · '
         '<a class="wb-a" href="%s">جدول المباريات</a> · <a class="wb-a" href="%s">الترتيب</a>.</p>'
         % (RESULTS, SCHED, STAND))
b.append('<div class="wb-note">الأرقام المنشورة هي اللي في الشيت: النقاط والمتابعات والتمريرات '
         'والدقايق. مفيش أرقام للسرقات أو الصدّ أو نسب التسديد على الصفحة لحد ما تتوفر في الشيت.</div>')
b.append('</div>')
AR[LEADERS] = ('هدافات وإحصاءات لاعبات بطولة إفريقيا للأندية لكرة السلة سيدات 2026 | Egy Basketball',
               'ترتيب هدافات بطولة إفريقيا للأندية للسيدات 2026: النقاط والمتابعات والتمريرات '
               'لكل لاعبة، ومتوسطها لكل مباراة وعدد مبارياتها، محسوبة من الشيت الرسمي لكل مباراة.',
               'هدافات وإحصاءات لاعبات البطولة', ''.join(b))

b = ['<div class="wbs" dir="ltr" style="text-align:left">', CSS, LEA_CSS,
     '<div class="wb-h"><h1>WBLA 2026 player stats: scoring, rebounds and assists</h1>'
     '<div class="sub2">Women\'s Basketball League Africa 2026 · Cairo · 11-20 December 2026</div>'
     '<div class="sub">Totals and per-game averages, from the official scoresheet of every game</div></div>',
     nav('leaders', en=True),
     '<p>The Women\'s Basketball League Africa 2026 (WBLA 2026) is the tournament behind this table. '
     'Every line below comes from the player table of an official scoresheet, and the page moves '
     'after each game. The main tables only include players with at least %d games, so one big game '
     'cannot top the list.</p>'
     '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:9px 12px;font-size:14px">'
     'Note: this ranking is computed only from the matches we hold player box scores for, so it is not a '
     'full-tournament comparison until the rest of the teams\' games are recorded.</p>' % MIN_GAMES]
b.append('<h2>Best player so far</h2>')
if QUAL:
    b.append(ltable_rate(QUAL, en=True))
else:
    b.append('<div class="wb-note">The ranking opens once every player has %d games. Only %d game '
             'has been played so far, so this table is the best single-game line per player, not a '
             'cumulative ranking.</div>' % (MIN_GAMES, len(PLAYED)))
    b.append(ltable_rate(LROWS, en=True))
b.append('<div class="wb-note"><b>Rating:</b> the official efficiency (points + rebounds + assists '
         '+ steals + blocks, minus missed field goals, missed free throws and turnovers) per 40 minutes; '
         'a player needs at least 10 minutes on court to be ranked. This is this site\'s own rating, '
         'not an official award and not a tournament ranking.</div>')
if QUAL:
    b.append('<h2>Scoring</h2>')
    b.append(ltable(QUAL, 'pts', 'النقاط', 'Points', en=True))
    b.append('<h2>Rebounding</h2>')
    b.append(ltable(QUAL, 'trb', 'المتابعات', 'Rebounds', en=True))
    b.append('<h2>Assists</h2>')
    b.append(ltable(QUAL, 'ast', 'التمريرات', 'Assists', en=True))
else:
    if LROWS:
        b.append('<h2>Best single-game lines</h2>')
        b.append(ltable(LROWS, 'pts', 'النقاط', 'Points', en=True))
        b.append(ltable(LROWS, 'trb', 'المتابعات', 'Rebounds', en=True))
        b.append(ltable(LROWS, 'ast', 'التمريرات', 'Assists', en=True))
b.append('<p><a class="wb-a" href="%s">Results</a> · <a class="wb-a" href="%s">Schedule</a> · '
         '<a class="wb-a" href="%s">Standings</a></p>' % (EL(RESULTS), EL(SCHED), EL(STAND)))
b.append('<div class="wb-note">Only what the sheet carries is published: points, rebounds, assists and '
         'minutes. Steals, blocks and shooting splits appear once a sheet that carries them is stored.</div>')
b.append('</div>')
EN[LEADERS] = ('WBLA 2026 player stats: points, rebounds and assists | Egy Basketball',
               'Player stats at the Women\'s Basketball League Africa 2026: scoring, rebounds and assists '
               'with per-game averages and games played, built from the official scoresheet of every game.',
               'WBLA 2026 player stats', ''.join(b))


for _slug in (LEADERS,):
    _url = '%s/p/%s' % (BASE, _slug)
    _en = '%s/en/p/en-%s' % (BASE, _slug)
    _t, _d, _h, _b = AR[_slug]
    print('ar', _slug, shell(SHELL_AR, 'p/' + _slug, _b, _t, _d, _url, _en, _url,
                             ld_event('ar', _url) + ld_webpage(_url, _t, _d, 'ar')))
    _t, _d, _h, _b = EN[_slug]
    print('en', _slug, shell(SHELL_EN, 'en/p/en-' + _slug, _b, _t, _d, _en, _en, _url,
                             ld_event('en', _en) + ld_webpage(_en, _t, _d, 'en')))

# ---------------------------------------------------------------- link the hub to the cluster
LAST_AR = LAST_EN = ''
FIN = sorted([m for m in MATCHES if m['status'] == 'finished' and m['score_a'] is not None],
             key=lambda m: (m['match_date'], m['match_time'] or ''))


def _fin_lines(en):
    out = []
    for m in FIN:
        a = E(team_en(m['a'])) if en else E(team_short(m['a']))
        b = E(team_en(m['b'])) if en else E(team_short(m['b']))
        d = en_date(m['match_date']) if en else ar_date(m['match_date'])
        out.append('<li><a class="wb-a" href="wbla-match-%d.html">%s <span dir="ltr">%d – %d</span> '
                   '%s</a> · %s</li>' % (m['id'], a, m['score_a'], m['score_b'], b, d))
    return ''.join(out)


if FIN:
    LAST_AR = ('<div class="wb-note" style="margin:10px 0 4px"><b>نتائج البطولة حتى الآن:</b>'
               '<ul style="margin:6px 0;padding-inline-start:20px">%s</ul>'
               '<a class="wb-a" href="%s">كل النتائج وترتيب المجموعة</a></div>'
               % (_fin_lines(False), RESULTS))
    LAST_EN = ('<div class="wb-note" style="margin:10px 0 4px"><b>Tournament results so far:</b>'
               '<ul style="margin:6px 0;padding-inline-start:20px">%s</ul>'
               '<a class="wb-a" href="%s">All results and the group table</a></div>'
               % (_fin_lines(True), EL(RESULTS)))

BLOCK_AR = ('<!--wblac-->' + LAST_AR +
            '<div class="wb-note" style="margin:10px 0 4px"><b>دليل البطولة:</b> '
            '<a class="wb-a" href="%s">الترتيب</a> · <a class="wb-a" href="%s">جدول المباريات '
            'وموعد النهائي</a> · <a class="wb-a" href="%s">النتائج</a> · '
            '<a class="wb-a" href="%s">الفرق المشاركة</a> · '
            '<a class="wb-a" href="%s">أين تشاهد البطولة</a> · '
            '<a class="wb-a" href="%s">تاريخ البطولة</a> · '
            '<a class="wb-a" href="%s">مباريات الأهلي</a></div><!--/wblac-->'
            % (STAND, SCHED, RESULTS, TEAMS_PAGE, WATCH, HIST, AHLY_SLUG))
BLOCK_EN = ('<!--wblac-->' + LAST_EN +
            '<div class="wb-note" style="margin:10px 0 4px"><b>Tournament guide:</b> '
            '<a class="wb-a" href="en-%s">standings</a> · <a class="wb-a" href="en-%s">schedule and final</a> · '
            '<a class="wb-a" href="en-%s">results</a> · <a class="wb-a" href="en-%s">teams</a> · '
            '<a class="wb-a" href="en-%s">where to watch</a> · <a class="wb-a" href="%s">history</a> · '
            '<a class="wb-a" href="%s">Al Ahly\'s games</a></div><!--/wblac-->'
            % (STAND, SCHED, RESULTS, TEAMS_PAGE, WATCH, HIST, 'en-' + AHLY_SLUG))


def insert_block(path, block, anchor):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<!--wblac-->.*?<!--/wblac-->', '', s, flags=re.S)
    if anchor in s:
        s = s.replace(anchor, block + anchor, 1)
    else:
        s = s.replace('</article>', block + '</article>', 1)
    open(path, 'w', encoding='utf-8').write(s)


insert_block(ROOT + '/p/wbla-2026.html', BLOCK_AR, '<h2>الترتيب</h2>')
insert_block(ROOT + '/en/p/wbla-2026.html', BLOCK_EN, '<h2>Standings</h2>')
print('hub blocks inserted')

# ---------------------------------------------------------------- sitemap
SM = ROOT + '/sitemap-pages.xml'
sm = open(SM, encoding='utf-8').read()
added = []
for slug in AR:
    for url in ('%s/p/%s' % (BASE, slug), '%s/en/p/en-%s' % (BASE, slug)):
        if '<loc>%s</loc>' % url not in sm:
            block = '<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (url, TODAY.isoformat())
            sm = sm.replace('</urlset>', block + '</urlset>')
            added.append(url)
open(SM, 'w', encoding='utf-8').write(sm)
print('sitemap: added %d urls' % len(added))

# ---- matches list: a WBLA 2026 block on p/matches.html and en/p/en-matches.html ----
# The fixtures block on that page is built by fixtures_seo.py and only carries the Cairo youth
# competitions, so the WBLA match pages were reachable only from the tournament pages. This adds
# a marked section in front of it: finished games with their score, then the upcoming ones.
def _mlist(en):
    rows = sorted(MATCHES, key=lambda m: (m['match_date'], m['match_time'] or ''))
    done = [m for m in rows if m['status'] == 'finished' and m['score_a'] is not None]
    todo = [m for m in rows if not (m['status'] == 'finished' and m['score_a'] is not None)]
    tname = (lambda t: E(team_en(t))) if en else (lambda t: E(team_short(t)))
    b = ['<section id="wbla-matches" dir="%s" style="margin:18px 0">' % ('ltr' if en else 'rtl')]
    b.append('<h2>%s</h2>' % ('WBLA 2026 matches' if en else 'مباريات بطولة إفريقيا للأندية سيدات 2026'))
    b.append('<p>%s</p>' % (
        'Every game of the tournament with its score and a link to the match page: line-ups, '
        'statistics and the group table. Cairo time.' if en else
        'كل مباريات البطولة بالنتيجة ولينك صفحة المباراة: التشكيل والإحصاءات وترتيب المجموعة. '
        'المواعيد بتوقيت القاهرة.'))
    head = ('<thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead>'
            % (('Date' if en else 'التاريخ'), ('Match' if en else 'المباراة'),
               ('Group' if en else 'المجموعة'), ('Score' if en else 'النتيجة')))
    style = 'style="width:100%;border-collapse:collapse;font-size:14px"'
    cell = 'style="border:1px solid #bbb;padding:5px 8px;background:#FFF3EA"'
    if done:
        b.append('<div class="tw"><table %s><caption style="text-align:start;font-weight:800;'
                 'padding:6px 0">%s</caption>%s<tbody>' % (style, 'Results' if en else 'النتائج', head))
        for m in done:
            b.append('<tr><td %s>%s</td><td %s><a class="wb-a" href="wbla-match-%d.html">%s × %s</a></td>'
                     '<td %s>%s</td><td %s dir="ltr"><b>%d - %d</b></td></tr>'
                     % (cell, en_date(m['match_date']) if en else ar_date(m['match_date']), cell,
                        m['id'], tname(m['a']), tname(m['b']), cell, LETTER[m['group_id']], cell,
                        m['score_a'], m['score_b']))
        b.append('</tbody></table></div>')
    if todo:
        b.append('<div class="tw"><table %s><caption style="text-align:start;font-weight:800;'
                 'padding:6px 0">%s</caption>%s<tbody>' % (style, 'Fixtures' if en else 'المباريات القادمة', head))
        for m in todo:
            b.append('<tr><td %s>%s</td><td %s><a class="wb-a" href="wbla-match-%d.html">%s × %s</a></td>'
                     '<td %s>%s</td><td %s>%s</td></tr>'
                     % (cell, en_date(m['match_date']) if en else ar_date(m['match_date']), cell,
                        m['id'], tname(m['a']), tname(m['b']), cell, LETTER[m['group_id']], cell,
                        m['match_time'] or '-'))
        b.append('</tbody></table></div>')
    b.append('<p><a class="wb-a" href="%s">%s</a> · <a class="wb-a" href="%s">%s</a></p>'
             % (('en-wbla-2026.html', 'The tournament hub', 'en-wbla-2026-standings.html', 'Standings')
                if en else ('wbla-2026.html', 'صفحة البطولة', 'wbla-2026-standings.html', 'ترتيب المجموعات')))
    b.append('</section>')
    return '<!--WBLA-M-START-->' + ''.join(b) + '<!--WBLA-M-END-->'


# The tournament finished on 20 Dec 2026. The user's rule for p/matches.html is that it carries
# today's and tomorrow's games only, and anything finished lives on the results pages, so the block
# is no longer inserted; the loop below only strips it from the pages that still carry it. The
# finished games stay reachable from wbla-2026-matches.html and the tournament hub.
for _en, _f in ((False, ROOT + '/p/matches.html'), (True, ROOT + '/en/p/en-matches.html')):
    if not os.path.exists(_f):
        continue
    _s = open(_f, encoding='utf-8').read()
    if '<!--WBLA-M-START-->' not in _s:
        continue
    _s = re.sub(r'<!--WBLA-M-START-->.*?<!--WBLA-M-END-->', '', _s, flags=re.S)
    open(_f, 'w', encoding='utf-8').write(_s)
    print('matches list: WBLA block removed from', _f)


# ---- the English hub under its twin name: a real page, not a "this page moved" stub ----
# The tournament hub is generated at en/p/wbla-2026.html and the English cluster links to
# en-wbla-2026.html. Rather than leave that URL as a 1.5 KB redirect, it carries the same page,
# with canonical and hreflang kept on the hub so search engines see one page, not two.
_hub_src = ROOT + '/en/p/wbla-2026.html'
_hub_dst = ROOT + '/en/p/en-wbla-2026.html'
if os.path.exists(_hub_src):
    _h = open(_hub_src, encoding='utf-8').read()
    _h = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>',
                '<link rel="canonical" href="https://egybasketball.com/en/p/wbla-2026.html"/>', _h, count=1)
    _h = re.sub(r'(<meta[^>]*(?:property|name)=["\']og:url["\'][^>]*content=["\'])[^"\']*(["\'])',
                lambda m: m.group(1) + 'https://egybasketball.com/en/p/wbla-2026.html' + m.group(2), _h, count=1)
    _h = re.sub(r'<link[^>]*hreflang=["\']en["\'][^>]*>',
                '<link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/wbla-2026.html"/>', _h, count=1)
    _h = re.sub(r'<link[^>]*hreflang=["\']x-default["\'][^>]*>',
                '<link rel="alternate" hreflang="x-default" href="https://egybasketball.com/p/wbla-2026.html"/>', _h, count=1)
    open(_hub_dst, 'w', encoding='utf-8').write(_h)
    print('english hub at en-wbla-2026.html: %d bytes' % len(_h))


# ---- the two finished games on the main results pages ----
# p/results.html carries the Egyptian league tables only, so the tournament was invisible on the
# page the front door links to. This puts a marked WBLA section at the top of the results list:
# every finished game with its score and a link to its match page, then the WBLA results page.
def _res_section(en):
    b = ['<!--wbla-res-->',
         '<section id="wbla-results" dir="%s" style="margin:18px 0">' % ('ltr' if en else 'rtl')]
    b.append('<h2>%s</h2>' % ('WBLA 2026: results' if en else
                              'بطولة إفريقيا للأندية لكرة السلة سيدات 2026: النتائج'))
    b.append('<p>%s</p>' % ('The finished games of the tournament, each with a link to its match '
                            'page. The rest of this page is the Egyptian league competitions.' if en else
                            'مباريات البطولة اللي خلصت، ولينك صفحة كل مباراة فيها التشكيل والإحصاءات. '
                            'باقي الصفحة دي نتائج المسابقات المصرية.'))
    b.append('<ul style="margin:6px 0;padding-inline-start:20px">%s</ul>' % _fin_lines(en))
    b.append('<p><a class="wb-a" href="%s">%s</a></p>' % (
        ('en-wbla-2026-results.html', 'All WBLA results and the group table') if en else
        ('wbla-2026-results.html', 'كل نتائج البطولة وترتيب المجموعة')))
    b.append('</section>')
    b.append('<!--/wbla-res-->')
    return ''.join(b)


def _insert_results_page(path, en):
    if not os.path.exists(path) or not FIN:
        return
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<!--wbla-res-->.*?<!--/wbla-res-->', '', s, flags=re.S)
    sec = _res_section(en)
    anchor = '<h2>Results</h2>' if en else '<h2>نتائج</h2>'
    if anchor in s:
        s = s.replace(anchor, sec + anchor, 1)
    else:
        m = re.search(r'</h1>', s)
        if not m:
            print('results page: no anchor in', path)
            return
        s = s[:m.end()] + sec + s[m.end():]
    open(path, 'w', encoding='utf-8').write(s)
    print('WBLA results section on', os.path.basename(path))


_insert_results_page(ROOT + '/p/results.html', False)
_insert_results_page(ROOT + '/en/p/en-results.html', True)


# ---- results SEO: a correct breadcrumb on the cluster pages, one SportsEvent per match ----
# The cluster pages inherit their head from a shell whose BreadcrumbList still named another
# competition ("بطولة الدقهلية ودمياط ..." under "المدربين"), and the results pages carried no
# per-match structured data at all. This rewrites the breadcrumb for the five cluster pages and
# adds a SportsEvent with the score for every group-phase match. Idempotent: it rewrites the same
# script tag each run, so a score entered in the DB shows up here on the next build.
_PAGES = [(RESULTS, False), (SCHED, False), (STAND, False), (TEAMS_PAGE, False), (WATCH, False),
          ('en-' + RESULTS, True), ('en-' + SCHED, True), ('en-' + STAND, True),
          ('en-' + TEAMS_PAGE, True), ('en-' + WATCH, True)]
_BC = {'ar': [('الرئيسية', '/'), ('بطولة إفريقيا للأندية لكرة السلة سيدات 2026', '/' + HUB)],
       'en': [('Home', '/'), ("FIBA Women's Basketball League Africa 2026", '/en/' + HUB)]}
_NAMES = {'ar': {'res': 'النتائج', 'sched': 'جدول المباريات', 'stand': 'ترتيب المجموعات',
                 'teams': 'الفرق المشاركة', 'watch': 'أين تُشاهد البطولة'},
          'en': {'res': 'Results', 'sched': 'Schedule', 'stand': 'Group standings',
                 'teams': 'Teams', 'watch': 'Where to watch'}}
_KEY = {'wbla-2026-results.html': 'res', 'wbla-2026-schedule.html': 'sched',
        'wbla-2026-standings.html': 'stand', 'wbla-2026-teams.html': 'teams',
        'wbla-2026-watch.html': 'watch'}


def _breadcrumb(fn, en):
    key = _KEY.get(fn.replace('en-', ''))
    if not key:
        return None
    lang = 'en' if en else 'ar'
    items = _BC[lang] + [(_NAMES[lang][key], '/' + ('en/p/' if en else 'p/') + fn)]
    o = {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n,
                              "item": "https://egybasketball.com" + u}
                             for i, (n, u) in enumerate(items)]}
    return json.dumps(o, ensure_ascii=False)


def _events_ld(en):
    out = []
    for m in MATCHES:
        finished = m['status'] == 'finished' and m['score_a'] is not None and m['score_b'] is not None
        a = team_en(m['a']) if en else team_short(m['a'])
        b = team_en(m['b']) if en else team_short(m['b'])
        sc = ('%d-%d' % (m['score_a'], m['score_b'])) if finished else None
        name = ('%s %s %s' % (a, sc, b)) if finished else ('%s vs %s' % (a, b))
        o = {"@context": "https://schema.org", "@type": "SportsEvent",
             "name": name + (' | WBLA 2026' if en else ' | WBLA 2026'),
             "startDate": '%sT%s:00+02:00' % (m['match_date'], m['match_time'] or '00:00'),
             "eventStatus": "https://schema.org/EventScheduled",
             "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
             "url": "https://egybasketball.com/%sp/wbla-match-%d.html" % ('en/' if en else '', m['id']),
             "location": {"@type": "Place", "name": "Prince Abdullah Al-Faisal Hall, Gezira, Cairo" if en else VENUE,
                          "address": {"@type": "PostalAddress", "addressLocality": "Cairo",
                                      "addressCountry": "EG"}},
             "competitor": [{"@type": "SportsTeam", "name": a}, {"@type": "SportsTeam", "name": b}],
             "organizer": {"@type": "Organization",
                           "name": "FIBA Africa" if en else "فيبا أفريقيا"}}
        if finished:
            o["description"] = ('Final score %s in the WBLA 2026 group phase, %s.'
                                % (sc, m['match_date'])) if en else ('النتيجة النهائية %s في دور المجموعات، %s.'
                                                                    % (sc, m['match_date']))
            o["additionalProperty"] = [{"@type": "PropertyValue", "name": "final score", "value": sc}]
        else:
            o["description"] = ('WBLA 2026 group-phase game, not played yet.' if en else
                                'مباراة في دور المجموعات، لسه ما اتلعبتش.')
        out.append('<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False))
    return ''.join(out)


def _patch_seo_pages():
    for fn, en in _PAGES:
        path = ROOT + ('/en/p/' if en else '/p/') + fn
        if not os.path.exists(path):
            continue
        s = open(path, encoding='utf-8').read()
        bc = _breadcrumb(fn, en)
        if bc:
            new = '<script type=\'application/ld+json\'>%s</script>' % bc
            s2, n = re.subn(r'<script type=\'application/ld\+json\'>\{"@context":"https://schema\.org","@type":"BreadcrumbList".*?</script>',
                            lambda m: new, s, count=1, flags=re.S)
            if n == 0:
                s2 = s.replace('<link data-logo-icons', new + '<link data-logo-icons', 1)
            s = s2
        if fn.replace('en-', '') == RESULTS:
            block = '<!--WBLA-EVENTS-->' + _events_ld(en) + '<!--/WBLA-EVENTS-->'
            s = re.sub(r'<!--WBLA-EVENTS-->.*?<!--/WBLA-EVENTS-->', '', s, flags=re.S)
            s = s.replace('</body>', block + '</body>', 1) if '</body>' in s else s + block
        open(path, 'w', encoding='utf-8').write(s)
        print('results SEO: %s' % fn)


_patch_seo_pages()
