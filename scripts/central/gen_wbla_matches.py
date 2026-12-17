# -*- coding: utf-8 -*-
"""WBLA 2026: tournament matches page + one match page per group-phase fixture (AR + EN).
Source of truth: matches table rows with status='scheduled' for tournament 115 (FIBA-published
group phase only). No scores, no standings, no lineups are invented: every section that has no
published data says so explicitly.
"""
import os, sqlite3, sys, html, re, datetime
R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/') + '/'
E = html.escape
sys.path.insert(0, '/tmp/central')
from wbla_team_data import DATA as TD

db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
TID = 115
GROUPS = [(g['id'], g['name_ar']) for g in db.execute(
    "select g.id,g.name_ar from groups g join stages s on s.id=g.stage_id where s.tournament_id=? order by g.id", (TID,))]
LETTER = {GROUPS[0][0]: 'A', GROUPS[1][0]: 'B', GROUPS[2][0]: 'C'}

class _LetterMap(dict):
    # knockout / classification matches have no group: never crash, show a dash
    def __missing__(self, k):
        return '—'
LETTER = _LetterMap(LETTER)
teams = {}
for r in db.execute("""select t.id,t.name_ar from group_teams gt join teams t on t.id=gt.team_id
                       join groups g on g.id=gt.group_id join stages s on s.id=g.stage_id where s.tournament_id=?""", (TID,)):
    teams[r['id']] = r['name_ar']

SCHED = db.execute("""select m.id,m.match_date,m.match_time,m.group_id,m.venue_id,m.team_a_id,m.team_b_id,
                      m.status,m.score_a,m.score_b,m.is_walkover
                      from matches m where m.tournament_id=? and m.status in ('scheduled','finished')
                      and m.team_a_id is not null and m.team_b_id is not null
                      order by m.match_date,m.match_time,m.id""", (TID,)).fetchall()
def at_group_ar(g):
    # a knockout/classification match has no group letter
    return 'الأدوار الإقصائية' if g == '—' else 'المجموعة %s' % g


VEN_AR = 'صالة الأمير عبد الله الفيصل – الجزيرة'
VEN_EN = 'Prince Abdullah Al-Faisal Hall, Gezira'
CITY_AR = 'القاهرة'
CITY_EN = 'Cairo'
COMP_AR = 'بطولة إفريقيا للأندية لكرة السلة سيدات 2026'
COMP_EN = "FIBA Women's Basketball League Africa 2026"

AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
EN_D = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
EN_M = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


CHIP = 'background:#E8590C;color:#fff;border-radius:8px;padding:2px 8px;font-size:13px;font-weight:800'
SEP = 'margin:0 9px;font-weight:800'


def has_result(m):
    return m['status'] == 'finished' and m['score_a'] is not None and m['score_b'] is not None


def score_chip_ar(m):
    if has_result(m):
        return '<span style="%s">%d مقابل %d</span>' % (CHIP, m['score_a'], m['score_b'])
    return '<span style="%s">×</span>' % SEP


def score_chip_en(m):
    if has_result(m):
        return '<span style="%s">%d - %d</span>' % (CHIP, m['score_a'], m['score_b'])
    return '<span style="%s">v</span>' % SEP


def done_ar(m):
    if not has_result(m): return ''
    st = MS.state(m['status'], m['score_a'], m['score_b'], m['is_walkover'], m['match_date'], 'ar')
    return '<b style="color:#E8590C">%s</b> · ' % st['label']


def done_en(m):
    if not has_result(m): return ''
    st = MS.state(m['status'], m['score_a'], m['score_b'], m['is_walkover'], m['match_date'], 'en')
    return '<b style="color:#E8590C">%s</b> · ' % st['label']


def d_obj(d):
    y, m, dd = [int(x) for x in d.split('-')]
    return datetime.date(y, m, dd)


def ar_date(d):
    o = d_obj(d)
    return '%s %d %s %d' % (AR_D[o.weekday()], o.day, AR_M[o.month - 1], o.year)


def en_date(d):
    o = d_obj(d)
    return '%s %d %s %d' % (EN_D[o.weekday()], o.day, EN_M[o.month - 1], o.year)


def ar_time(t):
    h, mi = [int(x) for x in t.split(':')]
    sfx = 'م' if h >= 12 else 'ص'
    h12 = h - 12 if h > 12 else (12 if h == 0 else h)
    return '%d:%02d %s' % (h12, mi, sfx)


def en_time(t):
    h, mi = [int(x) for x in t.split(':')]
    sfx = 'PM' if h >= 12 else 'AM'
    h12 = h - 12 if h > 12 else (12 if h == 0 else h)
    return '%d:%02d %s' % (h12, mi, sfx)


def en_name(tid, ar):
    d = TD.get(tid)
    return d['en'] if d else ar


def mslug(mid):
    return 'wbla-match-%d.html' % mid


def tslug(tid):
    return 'wbla-team-%d.html' % tid


CSS = ('<style>.wm-h{background:#1B2A41;color:#fff;border-radius:14px;padding:16px;margin:6px 0 14px}'
       '.wm-comp{font-size:13px;color:#FFF4E8;opacity:.95;margin-bottom:10px}'
       '.wm-mid{display:flex;align-items:center;justify-content:space-between;gap:10px}'
       '.wm-team{flex:1 1 0;min-width:0;text-align:center}'
       '.wm-team a{color:#fff;font-weight:800;font-size:20px;text-decoration:none;display:block;line-height:1.3}'
       '.wm-team small{color:#FFF4E8;opacity:.85;font-size:12px;display:block;margin-top:2px}'
       '.wm-sc{flex:0 0 auto;text-align:center;background:#FFF4E8;color:#1B2A41;border-radius:12px;padding:8px 14px;min-width:120px}'
       '.wm-sc b{display:block;font-size:22px;line-height:1.2}.wm-sc span{display:block;font-size:12px}'
       '.wm-sc i{display:block;font-style:normal;font-size:12px;font-weight:700;color:#E8590C;margin-top:2px}'
       '.wm-t{width:100%;border-collapse:collapse;font-size:14px}.wm-t th{background:#FFF4E8;color:#1B2A41;border:1px solid #f2d9bf;padding:7px;width:30%}'
       '.wm-t td{border:1px solid #f2d9bf;padding:7px}'
       '.wm-note{background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px;color:#1B2A41;font-size:14px;margin:6px 0}'
       'a.wm-a{color:#E8590C;font-weight:700}'
       '.wm-chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 12px}'
       '.wm-chips button{font:inherit;font-size:13px;padding:8px 12px;border-radius:10px;border:1px solid #E8590C;background:#fff;color:#1B2A41;font-weight:700;cursor:pointer}'
       '.wm-chips button.on{background:#E8590C;color:#fff}'
       '.wm-bar{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}'
       '.wm-bar input,.wm-bar select{font:inherit;font-size:14px;padding:9px 11px;border:1px solid #E8590C;border-radius:10px;background:#fff;color:#1B2A41;min-width:0}'
       '.wm-bar input{flex:1 1 220px}'
       '.wm-day h3{background:#FFF4E8!important;color:#1B2A41!important;border-radius:10px;padding:8px 12px;margin:14px 0 8px;font-size:15px}'
       '.wm-mc{border:1px solid #f2d9bf;border-radius:12px;padding:10px 12px;margin:0 0 8px;background:#fff}'
       '.wm-mc a.wm-mt{display:flex;align-items:center;gap:10px;text-decoration:none;color:#1B2A41;font-weight:700;flex-wrap:wrap}'
       '.wm-mc .wm-tm{background:#1B2A41;color:#fff;border-radius:8px;padding:4px 9px;font-size:13px}'
       '.wm-mc .wm-g{color:#E8590C;font-size:12px;font-weight:800}'
       '.wm-mc .wm-v{font-size:13px;color:#1B2A41;margin-top:5px}'
       '.wm-cnt{font-size:13px;color:#555;margin:0 0 8px}'
       '.wm-two{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0}'
       '.wm-tmb{flex:1 1 320px;border:1px solid #f2d9bf;border-radius:12px;padding:10px 12px;background:#fff}'
       '.wm-tmb h4{margin:0 0 6px;color:#1B2A41;font-size:16px}'
       '.wm-tmb h4 small{display:block;font-weight:400;color:#555;font-size:12px;margin-top:2px}'
       '.wm-tmb ul{margin:6px 0;padding-inline-start:20px;font-size:14px}'
       '.wm-tmb .wm-nw{font-size:14px}.wm-tmb .wm-nw a{color:#E8590C;font-weight:700}'
       '@media(max-width:600px){.wm-team a{font-size:16px}.wm-sc b{font-size:19px}}</style>')


def _has_published_result(path):
    """A match page that already carries a score card or player tables was built by the results/boxscore
    passes, not by this fixtures generator. Overwriting it would silently drop the result and the SEO title."""
    if not os.path.exists(path):
        return False
    t = open(path, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<div class="wm-sc"><b>([^<]*)</b>', t)
    return bool(m and re.match(r'^\s*\d+\s*[-–]\s*\d+\s*$', m.group(1)))


def shell(src, dst, body, title, desc, canon, en_href, ar_href):
    if re.search(r'/wbla-match-\d+\.html$', dst) and _has_published_result(dst) and os.environ.get('WBLA_FORCE_MATCH') != '1':
        return 0
    s = open(src, encoding='utf-8').read()
    a = s.find('<article'); a = s.find('>', a) + 1
    z = s.find('</article>')
    out = s[:a] + body + s[z:]
    selfurl = re.search(r'<link data-seo="1" rel="canonical" href="([^"]+)"', s)
    selfurl = selfurl.group(1) if selfurl else None
    out = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), out, count=1, flags=re.S)
    out = re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*', lambda m: m.group(1) + E(desc), out, count=1)
    out = re.sub(r'(<meta data-seo="1" property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), out, count=1)
    out = re.sub(r'(<meta name="twitter:title" content=")[^"]*', lambda m: m.group(1) + E(title), out, count=1)
    out = re.sub(r'(<meta name="twitter:description" content=")[^"]*', lambda m: m.group(1) + E(desc), out, count=1)
    out = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + E(desc), out, count=1)
    if selfurl:
        out = out.replace(selfurl, canon)
    out = re.sub(r'(<link data-seo="1" rel="canonical" href=")[^"]*', lambda m: m.group(1) + canon, out, count=1)
    alt = '<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>' % (ar_href, en_href)
    out = out.replace('</head>', alt + '</head>', 1)
    open(dst, 'w', encoding='utf-8').write(out)
    return len(out)


# ---------------- team data blocks ----------------
import glob

def load_news(lang):
    out = []
    pat = 'p/news-*.html' if lang == 'ar' else 'en/p/en-news-*.html'
    for f in sorted(glob.glob(R + pat)):
        s = open(f, encoding='utf-8', errors='ignore').read()
        tm = re.search(r'<title>(.*?)</title>', s, re.S)
        t = html.unescape(tm.group(1)) if tm else ''
        head = t.split('|')[0].strip()
        if '3×3' in head or '3x3' in f:
            continue
        if lang == 'ar':
            ok = ('إفريقيا' in head or 'WBLA' in head) and ('الأندية' in head or 'لسيدات' in head or 'WBLA' in head)
        else:
            ok = ('Africa' in head or 'WBLA' in head) and ('Women' in head or 'women' in head or 'WBLA' in head or 'Clubs' in head)
        if not ok:
            continue
        body = re.sub(r'<[^>]+>', ' ', s)
        out.append((f.split('/')[-1], head, body))
    return out

NEWS = {'ar': load_news('ar'), 'en': load_news('en')}


def news_for(tid, lang):
    d = TD.get(tid) or {}
    ar = teams.get(tid, '')
    keys = [ar] + ([d.get('en')] if d.get('en') else [])
    if tid == 616:
        keys.append('CNSS')
    if tid == 617:
        keys.append('FBA')
    hits = []
    for f, head, body in NEWS[lang]:
        if any(k and k in body for k in keys):
            hits.append((f, head))
    seen = set(); out = []
    for f, head in hits:
        if f in seen:
            continue
        seen.add(f); out.append((f, head))
    return out[:4]


def tbox_ar(tid, g):
    d = TD.get(tid) or {}
    rows = [('الاسم الرسمي', d.get('en')), ('الاسم العربي', teams.get(tid)), ('البلد', d.get('country_ar')),
            ('المدينة', d.get('city_ar')), ('الملعب', d.get('arena')), ('المدير الفني', d.get('coach_ar'))]
    rows = [(k, v) for k, v in rows if v]
    b = ['<div class="wm-tmb"><h4><a class="wm-a" href="%s">%s</a><small>%s</small></h4>' % (tslug(tid), E(teams.get(tid, '')), E(d.get('en', '')))]
    b.append('<div class="tw"><table class="wm-t"><tbody>' + ''.join('<tr><th>%s</th><td>%s</td></tr>' % (E(k), E(v)) for k, v in rows) + '</tbody></table></div>')
    pl = d.get('players_ar') or []
    if pl:
        b.append('<p style="margin:8px 0 4px;font-weight:700">لاعبات بارزات حسب فيبا</p><ul>' + ''.join('<li>%s%s</li>' % (E(n), (' — ' + E(r)) if r else '') for n, r in pl) + '</ul>')
    else:
        b.append('<p style="margin:8px 0 4px;font-weight:700">لاعبات بارزات حسب فيبا</p><div class="wm-note">فيبا ماذكرتش أسماء لاعبات للفريق ده.</div>')
    nw = news_for(tid, 'ar')
    if nw:
        b.append('<p style="margin:8px 0 4px;font-weight:700">أخبار الفريق على الموقع</p><ul class="wm-nw">' + ''.join('<li><a href="%s">%s</a></li>' % (f, E(h)) for f, h in nw) + '</ul>')
    b.append('<p style="margin:6px 0 0"><a class="wm-a" href="%s">صفحة الفريق كاملة</a></p></div>' % tslug(tid))
    return ''.join(b)


def tbox_en(tid, g):
    d = TD.get(tid) or {}
    rows = [('Official name', d.get('en')), ('Arabic name', teams.get(tid)), ('Country', d.get('country_en')),
            ('City', d.get('city_en')), ('Arena', d.get('arena')), ('Head coach', d.get('coach_en'))]
    rows = [(k, v) for k, v in rows if v]
    b = ['<div class="wm-tmb"><h4><a class="wm-a" href="%s">%s</a><small>%s</small></h4>' % (tslug(tid), E(d.get('en', teams.get(tid, ''))), E(teams.get(tid, '')))]
    b.append('<div class="tw"><table class="wm-t"><tbody>' + ''.join('<tr><th>%s</th><td>%s</td></tr>' % (E(k), E(v)) for k, v in rows) + '</tbody></table></div>')
    pl = d.get('players_en') or []
    if pl:
        b.append('<p style="margin:8px 0 4px;font-weight:700">Notable players named by FIBA</p><ul>' + ''.join('<li>%s%s</li>' % (E(n), (' - ' + E(r)) if r else '') for n, r in pl) + '</ul>')
    else:
        b.append('<p style="margin:8px 0 4px;font-weight:700">Notable players named by FIBA</p><div class="wm-note">FIBA did not name any players for this club.</div>')
    nw = news_for(tid, 'en')
    if nw:
        b.append('<p style="margin:8px 0 4px;font-weight:700">Club news on the site</p><ul class="wm-nw">' + ''.join('<li><a href="%s">%s</a></li>' % (f, E(h)) for f, h in nw) + '</ul>')
    b.append('<p style="margin:6px 0 0"><a class="wm-a" href="%s">Full team page</a></p></div>' % tslug(tid))
    return ''.join(b)


# ---------------- match pages ----------------
n_ar = n_en = 0
for m in SCHED:
    mid = m['id']; g = LETTER[m['group_id']]
    a_ar, b_ar = teams[m['team_a_id']], teams[m['team_b_id']]
    a_en, b_en = en_name(m['team_a_id'], a_ar), en_name(m['team_b_id'], b_ar)
    ad, at = ar_date(m['match_date']), ar_time(m['match_time'])
    ed, et = en_date(m['match_date']), en_time(m['match_time'])
    # Arabic
    b = ['<div dir="rtl" style="text-align:right">', CSS]
    b.append('<p style="font-size:13px;margin:0 0 8px"><a class="wm-a" href="wbla-2026.html">%s</a> › <a class="wm-a" href="wbla-2026-matches.html">مباريات البطولة</a> › المجموعة %s</p>' % (COMP_AR, g))
    b.append('<div class="wm-h"><div class="wm-comp">%s · %s</div><div class="wm-mid">' % (COMP_AR, at_group_ar(g)))
    b.append('<div class="wm-team"><a href="%s">%s</a><small>%s</small></div>' % (tslug(m['team_a_id']), E(a_ar), E(a_en)))
    fin = has_result(m)
    if fin:
        b.append('<div class="wm-sc"><b dir="ltr" style="unicode-bidi:isolate">%d - %d</b><span>%s</span><i>%s</i></div>' % (m['score_a'], m['score_b'], ad, 'فسخ (فورفيت)' if m['is_walkover'] else 'انتهت'))
    else:
        b.append('<div class="wm-sc"><b>%s</b><span>%s</span><i>لم تبدأ</i></div>' % (at, ad))
    b.append('<div class="wm-team"><a href="%s">%s</a><small>%s</small></div>' % (tslug(m['team_b_id']), E(b_ar), E(b_en)))
    b.append('</div></div>')
    b.append('<div class="tw"><table class="wm-t"><tbody>'
             '<tr><th>الصالة</th><td>%s</td></tr>'
             '<tr><th>المدينة</th><td>%s</td></tr>'
             '<tr><th>المرحلة</th><td>%s</td></tr>'
             '<tr><th>التوقيت</th><td>القاهرة (UTC+2)</td></tr></tbody></table></div>' % (VEN_AR, CITY_AR, at_group_ar(g)))
    b.append('<h3>بيانات الفريقين</h3><div class="wm-two">%s%s</div>' % (tbox_ar(m['team_a_id'], g), tbox_ar(m['team_b_id'], g)))
    if fin:
        b.append('<h3>النتيجة</h3><div class="wm-note">%s %d - %d %s%s. النتيجة من صفحة مباريات فيبا الرسمية.</div>' % (E(a_ar), m['score_a'], m['score_b'], E(b_ar), ' — فسخ (فورفيت)' if m['is_walkover'] else ''))
        b.append('<h3>التشكيل</h3><div class="wm-note">مفيش تشكيل منشور من المصدر الرسمي.</div>')
        b.append('<h3>الأحداث</h3><div class="wm-note">مفيش أحداث نقطة بنقطة منشورة من المصدر الرسمي.</div>')
        b.append('<h3>إحصائيات المباراة</h3><div class="wm-note">إحصائيات اللاعبات بتظهر هنا بعد مراجعة ورقة المباراة الرسمية.</div>')
        b.append('<h3>ترتيب المجموعة %s</h3><div class="wm-note">الترتيب الكامل في <a class="wm-a" href="wbla-2026-standings.html">صفحة الترتيب</a>.</div>' % g)
    else:
        b.append('<h3>التشكيل</h3><div class="wm-note">لم تبدأ المباراة. مفيش تشكيل منشور من المصدر الرسمي.</div>')
        b.append('<h3>الأحداث</h3><div class="wm-note">لم تبدأ المباراة. النقاط والأخطاء والتايم أوت هتتسجل بعد ما تبدأ المباراة وتتأكد من المصدر الرسمي.</div>')
        b.append('<h3>إحصائيات المباراة</h3><div class="wm-note">لم تبدأ المباراة. الإحصائيات هتظهر بعد نهاية المباراة ومراجعة النتيجة.</div>')
        b.append('<h3>ترتيب المجموعة %s</h3><div class="wm-note">مفيش ترتيب منشور. ترتيب المجموعة هيظهر بعد بداية المباريات ومراجعة نتايجها.</div>' % g)
    b.append('<p style="font-size:13px;color:#555">المصدر: صفحة مباريات فيبا الرسمية لبطولة WBLA 2026. المواعيد بتوقيت القاهرة.</p>')
    b.append('<p><a class="wm-a" href="wbla-2026-matches.html">كل مباريات البطولة</a> · <a class="wm-a" href="wbla-2026.html">صفحة البطولة</a> · <a class="wm-a" href="%s">%s</a> · <a class="wm-a" href="%s">%s</a></p></div>' % (tslug(m['team_a_id']), E(a_ar), tslug(m['team_b_id']), E(b_ar)))
    if fin:
        _w, _l = (a_ar, b_ar) if m['score_a'] > m['score_b'] else (b_ar, a_ar)
        _hi, _lo = max(m['score_a'], m['score_b']), min(m['score_a'], m['score_b'])
        t_ar = '%s %d - %d %s | WBLA 2026' % (a_ar, m['score_a'], m['score_b'], b_ar)
        d_ar = 'مباراة %s و%s في دور المجموعات (المجموعة %s) يوم %s على %s في %s. وانتهت بفوز %s %d - %d.' % (
            a_ar, b_ar, g, ad, VEN_AR, CITY_AR, _w, _hi, _lo)
    else:
        t_ar = '%s × %s — %s | Egy Basketball' % (a_ar, b_ar, COMP_AR)
        d_ar = 'مباراة %s و%s في دور المجموعات (المجموعة %s) يوم %s الساعة %s بتوقيت القاهرة على %s في %s. المباراة لم تبدأ.' % (
            a_ar, b_ar, g, ad, at, VEN_AR, CITY_AR)
    sl = mslug(mid)
    shell(R + 'p/z-dk-u20-girls.html', R + 'p/' + sl, ''.join(b), t_ar, d_ar,
          'https://egybasketball.com/p/' + sl, 'https://egybasketball.com/en/p/' + sl, 'https://egybasketball.com/p/' + sl)
    n_ar += 1
    # English
    e = ['<div dir="ltr" style="text-align:left">', CSS]
    e.append('<p style="font-size:13px;margin:0 0 8px"><a class="wm-a" href="wbla-2026.html">%s</a> › <a class="wm-a" href="wbla-2026-matches.html">Tournament matches</a> › Group %s</p>' % (COMP_EN, g))
    e.append('<div class="wm-h"><div class="wm-comp">%s · Group phase — Group %s</div><div class="wm-mid">' % (COMP_EN, g))
    e.append('<div class="wm-team"><a href="%s">%s</a><small>%s</small></div>' % (tslug(m['team_a_id']), E(a_en), E(a_ar)))
    if fin:
        e.append('<div class="wm-sc"><b dir="ltr" style="unicode-bidi:isolate">%d - %d</b><span>%s</span><i>%s</i></div>' % (m['score_a'], m['score_b'], ed, 'Forfeit' if m['is_walkover'] else 'Final'))
    else:
        e.append('<div class="wm-sc"><b>%s</b><span>%s</span><i>Not started</i></div>' % (et, ed))
    e.append('<div class="wm-team"><a href="%s">%s</a><small>%s</small></div>' % (tslug(m['team_b_id']), E(b_en), E(b_ar)))
    e.append('</div></div>')
    e.append('<div class="tw"><table class="wm-t"><tbody>'
             '<tr><th>Venue</th><td>%s</td></tr>'
             '<tr><th>City</th><td>%s</td></tr>'
             '<tr><th>Stage</th><td>Group phase — Group %s</td></tr>'
             '<tr><th>Time zone</th><td>Cairo (UTC+2)</td></tr></tbody></table></div>' % (VEN_EN, CITY_EN, g))
    e.append('<h3>Both teams</h3><div class="wm-two">%s%s</div>' % (tbox_en(m['team_a_id'], g), tbox_en(m['team_b_id'], g)))
    if fin:
        e.append('<h3>Result</h3><div class="wm-note">%s %d - %d %s%s. The result is from the official FIBA games page.</div>' % (E(a_en), m['score_a'], m['score_b'], E(b_en), ' - forfeit' if m['is_walkover'] else ''))
        e.append('<h3>Line-ups</h3><div class="wm-note">No line-ups have been published by the official source.</div>')
        e.append('<h3>Events</h3><div class="wm-note">No play-by-play has been published by the official source.</div>')
        e.append('<h3>Match statistics</h3><div class="wm-note">Player statistics appear here once the official scoresheet is reviewed.</div>')
        e.append('<h3>Group %s standings</h3><div class="wm-note">The full table is on the <a class="wm-a" href="wbla-2026-standings.html">standings page</a>.</div>' % g)
    else:
        e.append('<h3>Line-ups</h3><div class="wm-note">The match has not started. No line-ups have been published by the official source.</div>')
        e.append('<h3>Events</h3><div class="wm-note">The match has not started. Points, fouls and time-outs are recorded once the game is played and verified against the official source.</div>')
        e.append('<h3>Match statistics</h3><div class="wm-note">The match has not started. Statistics appear after the game and once the result is verified.</div>')
        e.append('<h3>Group %s standings</h3><div class="wm-note">No standings are published. The group table appears once games are played and their results are verified.</div>' % g)
    e.append('<p style="font-size:13px;color:#555">Source: the official FIBA WBLA 2026 games page. All times are Cairo local.</p>')
    e.append('<p><a class="wm-a" href="wbla-2026-matches.html">All tournament matches</a> · <a class="wm-a" href="wbla-2026.html">Tournament page</a> · <a class="wm-a" href="%s">%s</a> · <a class="wm-a" href="%s">%s</a></p></div>' % (tslug(m['team_a_id']), E(a_en), tslug(m['team_b_id']), E(b_en)))
    if fin:
        _w, _l = (a_en, b_en) if m['score_a'] > m['score_b'] else (b_en, a_en)
        _hi, _lo = max(m['score_a'], m['score_b']), min(m['score_a'], m['score_b'])
        t_en = '%s %d - %d %s | WBLA 2026' % (a_en, m['score_a'], m['score_b'], b_en)
        d_en = '%s vs %s in Group %s on %s at %s, %s. Final: %s won %d - %d.' % (a_en, b_en, g, ed, VEN_EN, CITY_EN, _w, _hi, _lo)
    else:
        t_en = '%s vs %s — %s | Egy Basketball' % (a_en, b_en, COMP_EN)
        d_en = '%s vs %s in Group %s on %s at %s Cairo time at %s, %s. The match has not started.' % (a_en, b_en, g, ed, et, VEN_EN, CITY_EN)
    shell(R + 'en/p/en-c-u20-girls.html', R + 'en/p/' + sl, ''.join(e), t_en, d_en,
          'https://egybasketball.com/en/p/' + sl, 'https://egybasketball.com/en/p/' + sl, 'https://egybasketball.com/p/' + sl)
    n_en += 1

# ---------------- listing pages ----------------
dates = []
for m in SCHED:
    if m['match_date'] not in dates:
        dates.append(m['match_date'])
import datetime as _dt
import sys as _sys
_sys.path.insert(0,'/tmp/central')
import match_state as MS  # single source of truth for match state
TODAY = _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=2))).date().isoformat()
def _is_up(d):
    return d >= TODAY and any(x['match_date'] == d and not has_result(x) for x in SCHED)
UP_DATES = sorted([d for d in dates if _is_up(d)])
DONE_DATES = sorted([d for d in dates if d not in UP_DATES], reverse=True)
dates = UP_DATES + DONE_DATES


def card_ar(m):
    g = LETTER[m['group_id']]
    a_ar, b_ar = teams[m['team_a_id']], teams[m['team_b_id']]
    k = ' '.join([a_ar, b_ar, en_name(m['team_a_id'], a_ar), en_name(m['team_b_id'], b_ar)])
    sc = score_chip_ar(m)
    return ('<div class="wm-mc" data-g="%s" data-k="%s"><a class="wm-mt" href="%s">'
            '<span class="wm-tm">%s</span>%s<span class="wm-tm">%s</span>'
            '<span class="wm-g">%s</span></a><div class="wm-v">%s📍 %s — %s · %s</div></div>' % (
                g, E(k), mslug(m['id']), E(a_ar), sc, E(b_ar), at_group_ar(g), done_ar(m), VEN_AR, CITY_AR, ar_time(m['match_time'])))


def card_en(m):
    g = LETTER[m['group_id']]
    a_en, b_en = en_name(m['team_a_id'], teams[m['team_a_id']]), en_name(m['team_b_id'], teams[m['team_b_id']])
    k = ' '.join([a_en, b_en, teams[m['team_a_id']], teams[m['team_b_id']]])
    sc = score_chip_en(m)
    return ('<div class="wm-mc" data-g="%s" data-k="%s"><a class="wm-mt" href="%s">'
            '<span class="wm-tm">%s</span>%s<span class="wm-tm">%s</span>'
            '<span class="wm-g">%s</span></a><div class="wm-v">%s📍 %s — %s · %s</div></div>' % (
                g, E(k), mslug(m['id']), E(a_en), sc, E(b_en),
                'Knockout stage' if g == '—' else 'Group %s' % g,
                done_en(m), VEN_EN, CITY_EN, en_time(m['match_time'])))


def listing_ar():
    b = ['<div dir="rtl" style="text-align:right">', CSS]
    b.append('<h1 style="margin:0 0 6px;font-size:23px;color:#1B2A41">مباريات %s</h1>' % COMP_AR)
    b.append(f'<p style="margin:0 0 6px;font-size:14px;color:#1B2A41"><b>القادمة أولاً</b>، وبعدها النتايج من الأحدث للأقدم · دور المجموعات في القاهرة من ١١ إلى ١٦ ديسمبر ٢٠٢٦ · {len(SCHED)} مباراة · المواعيد بتوقيت القاهرة. '
             '<a class="wm-a" href="wbla-2026.html">صفحة البطولة والفرق</a></p>')
    if UP_DATES or DONE_DATES:
        _u = '، '.join(ar_date(d) for d in UP_DATES) or '—'
        _d = (ar_date(DONE_DATES[-1]) + ' إلى ' + ar_date(DONE_DATES[0])) if len(DONE_DATES) > 1 else (ar_date(DONE_DATES[0]) if DONE_DATES else '—')
        b.append('<p style="margin:0 0 8px;font-size:14px;color:#1B2A41"><b style="color:#E8590C">مباريات قادمة:</b> %s &nbsp;·&nbsp; <b>نتائج:</b> %s</p>' % (_u, _d))
    b.append('<div class="wm-note">دي كل مباريات دور المجموعات المنشورة. الأدوار الإقصائية (١٧-٢٠ ديسمبر) أيامها وأرقام مبارياتها معروفة: تصنيف المراكز ٩-١٢ يوم ١٧، ربع النهائي يوم ١٨، تصفية ٥-٨ ونصف النهائي يوم ١٩، ومباريات النهائي والمركز الثالث يوم ٢٠ — لكن أطراف كل دور لسه بتتحدد بعد آخر مباريات المجموعات يوم ١٦ ديسمبر، وساعات البداية غير معلنة. الجدول كامل في <a class="wm-a" href="wbla-2026.html">صفحة البطولة</a> تحت «الأدوار الإقصائية».</div>')
    b.append('<div class="wm-bar" dir="rtl"><input type="search" id="wmq" placeholder="ابحث باسم فريق…" aria-label="بحث">'
             '<select id="wmg" aria-label="المجموعة"><option value="">كل المجموعات</option><option value="A">المجموعة A</option><option value="B">المجموعة B</option><option value="C">المجموعة C</option></select></div>')
    b.append('<div class="wm-chips" dir="rtl"><button type="button" class="on" data-d="all">كل الأيام</button>' +
             ''.join('<button type="button" data-d="%s">%s</button>' % (d, ar_date(d)) for d in dates) + '</div>')
    b.append('<p class="wm-cnt" id="wmc">%d مباراة</p>' % len(SCHED))
    for d in dates:
        _up = d in UP_DATES
        _lab = ('مباريات %s (قادمة)' if _up else 'نتائج %s') % ar_date(d)
        b.append('<div class="wm-day" data-d="%s"><h3%s>%s</h3>' % (d, ' style="color:#E8590C"' if _up else '', _lab))
        _ms = [x for x in SCHED if x['match_date'] == d]
        if not _up:
            _ms = sorted(_ms, key=lambda x: (x['match_time'] or '', x['id']), reverse=True)
        for m in _ms:
            b.append(card_ar(m))
        b.append('</div>')
    b.append('<script>(function(){var q=document.getElementById("wmq"),g=document.getElementById("wmg"),c=document.getElementById("wmc"),'
             'ch=[].slice.call(document.querySelectorAll(".wm-chips button")),ds=[].slice.call(document.querySelectorAll(".wm-day")),day="all";'
             'function f(){var t=(q.value||"").trim().toLowerCase(),gv=g.value,n=0;ds.forEach(function(d){var show=0;'
             '[].slice.call(d.querySelectorAll(".wm-mc")).forEach(function(m){var ok=(day==="all"||d.getAttribute("data-d")===day)&&(!gv||m.getAttribute("data-g")===gv)&&(!t||m.getAttribute("data-k").toLowerCase().indexOf(t)>=0);'
             'm.style.display=ok?"":"none";if(ok)show++;});d.style.display=show?"":"none";n+=show;});c.textContent=n+" مباراة";}'
             'q.addEventListener("input",f);g.addEventListener("change",f);ch.forEach(function(b){b.addEventListener("click",function(){ch.forEach(function(x){x.className=""});b.className="on";day=b.getAttribute("data-d");f();});});f();})();</script>')
    b.append('<p style="font-size:13px;color:#555">المصدر: صفحة مباريات فيبا الرسمية لبطولة WBLA 2026.</p></div>')
    return ''.join(b)


def listing_en():
    b = ['<div dir="ltr" style="text-align:left">', CSS]
    b.append('<h1 style="margin:0 0 6px;font-size:23px;color:#1B2A41">%s matches</h1>' % COMP_EN)
    b.append(f'<p style="margin:0 0 6px;font-size:14px;color:#1B2A41"><b>Upcoming first</b>, then results newest to oldest · group phase in Cairo, 11-16 December 2026 · {len(SCHED)} games · all times Cairo local. '
             '<a class="wm-a" href="wbla-2026.html">Tournament and teams</a></p>')
    if UP_DATES or DONE_DATES:
        _u = ', '.join(en_date(d) for d in UP_DATES) or '-'
        _d = (en_date(DONE_DATES[-1]) + ' to ' + en_date(DONE_DATES[0])) if len(DONE_DATES) > 1 else (en_date(DONE_DATES[0]) if DONE_DATES else '-')
        b.append('<p style="margin:0 0 8px;font-size:14px;color:#1B2A41"><b style="color:#E8590C">Upcoming:</b> %s &nbsp;·&nbsp; <b>Results:</b> %s</p>' % (_u, _d))
    b.append('<div class="wm-note">These are all the games FIBA has published. The quarter-finals, semi-finals, final and classification games (17-20 December) are not published and are not listed here. No results or standings before the games are played.</div>')
    b.append('<div class="wm-bar" dir="ltr"><input type="search" id="wmq" placeholder="Search a team…" aria-label="Search">'
             '<select id="wmg" aria-label="Group"><option value="">All groups</option><option value="A">Group A</option><option value="B">Group B</option><option value="C">Group C</option></select></div>')
    b.append('<div class="wm-chips" dir="ltr"><button type="button" class="on" data-d="all">All days</button>' +
             ''.join('<button type="button" data-d="%s">%s</button>' % (d, en_date(d)) for d in dates) + '</div>')
    b.append('<p class="wm-cnt" id="wmc">%d games</p>' % len(SCHED))
    for d in dates:
        _up = d in UP_DATES
        _lab = ('%s matches (upcoming)' if _up else 'Results: %s') % en_date(d)
        b.append('<div class="wm-day" data-d="%s"><h3%s>%s</h3>' % (d, ' style="color:#E8590C"' if _up else '', _lab))
        _ms = [x for x in SCHED if x['match_date'] == d]
        if not _up:
            _ms = sorted(_ms, key=lambda x: (x['match_time'] or '', x['id']), reverse=True)
        for m in _ms:
            b.append(card_en(m))
        b.append('</div>')
    b.append('<script>(function(){var q=document.getElementById("wmq"),g=document.getElementById("wmg"),c=document.getElementById("wmc"),'
             'ch=[].slice.call(document.querySelectorAll(".wm-chips button")),ds=[].slice.call(document.querySelectorAll(".wm-day")),day="all";'
             'function f(){var t=(q.value||"").trim().toLowerCase(),gv=g.value,n=0;ds.forEach(function(d){var show=0;'
             '[].slice.call(d.querySelectorAll(".wm-mc")).forEach(function(m){var ok=(day==="all"||d.getAttribute("data-d")===day)&&(!gv||m.getAttribute("data-g")===gv)&&(!t||m.getAttribute("data-k").toLowerCase().indexOf(t)>=0);'
             'm.style.display=ok?"":"none";if(ok)show++;});d.style.display=show?"":"none";n+=show;});c.textContent=n+" games";}'
             'q.addEventListener("input",f);g.addEventListener("change",f);ch.forEach(function(b){b.addEventListener("click",function(){ch.forEach(function(x){x.className=""});b.className="on";day=b.getAttribute("data-d");f();});});f();})();</script>')
    b.append('<p style="font-size:13px;color:#555">Source: the official FIBA WBLA 2026 games page.</p></div>')
    return ''.join(b)


print('list ar', shell(R + 'p/z-dk-u20-girls.html', R + 'p/wbla-2026-matches.html', listing_ar(),
                       'مباريات %s — المواعيد | Egy Basketball' % COMP_AR,
                       'مواعيد مباريات دور المجموعات في %s بالقاهرة ١١-١٦ ديسمبر ٢٠٢٦: %d مباراة بتوقيت القاهرة، بالمجموعات والصالة.' % (COMP_AR, len(SCHED)),
                       'https://egybasketball.com/p/wbla-2026-matches.html',
                       'https://egybasketball.com/en/p/wbla-2026-matches.html',
                       'https://egybasketball.com/p/wbla-2026-matches.html'))
print('list en', shell(R + 'en/p/en-c-u20-girls.html', R + 'en/p/wbla-2026-matches.html', listing_en(),
                       '%s fixtures — schedule | Egy Basketball' % COMP_EN,
                       'Group-phase schedule for %s in Cairo, 11-16 December 2026: %d games in Cairo time, with groups and venue.' % (COMP_EN, len(SCHED)),
                       'https://egybasketball.com/en/p/wbla-2026-matches.html',
                       'https://egybasketball.com/en/p/wbla-2026-matches.html',
                       'https://egybasketball.com/p/wbla-2026-matches.html'))
print('match pages ar/en', n_ar, n_en)
