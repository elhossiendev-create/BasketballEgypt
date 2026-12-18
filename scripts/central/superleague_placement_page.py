#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Competition centre for the men's Super League 2026/27 (tournament 132, placement stage 278).

One reference page per competition, built from the database only:
intro → standings → fixtures by round (with round jump links) → completed results →
next matches → club links. Every match and every team is linked to its own page.
Fixtures that are not published yet show «لم تُعلن» — no invented pairing, time or venue.

Reuses the shell of p/s-cairo-u14g.html for the site chrome, strips the shell's identity
(shell_head.clean_shell) and writes its own head, JSON-LD and breadcrumb.
Idempotent: rewrites the same file from the DB every run.
Usage: superleague_placement_page.py [ROOT]
"""
import datetime, html, io, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
TID = 132
E = html.escape
TODAY = datetime.date(2026, 12, 17)


def build(cfg):
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
    WIN, LOSS = rule['win_pts'], rule['loss_pts']

    ms = [dict(r) for r in c.execute("""
        SELECT m.id, m.match_date, m.match_time, m.round_no, m.status, m.score_a, m.score_b,
               ta.id ta, tb.id tb, ta.name_ar a, tb.name_ar b, ta.slug sa, tb.slug sb, v.name_ar venue
        FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
        LEFT JOIN venues v ON v.id=m.venue_id
        WHERE m.tournament_id=? AND m.stage_id=? AND m.status!='cancelled'
        ORDER BY COALESCE(m.round_no,999), m.match_date, m.match_time, m.id""", (TID, cfg['stage']))]

    teams = {}
    for r in ms:
        teams[r['ta']] = (r['a'], r['sa'])
        teams[r['tb']] = (r['b'], r['sb'])
    rec = {tid: dict(name=nm, slug=sl, p=0, w=0, l=0, pf=0, pa=0) for tid, (nm, sl) in teams.items()}
    for r in ms:
        if r['status'] == 'finished' and r['score_a'] is not None:
            a, b = rec[r['ta']], rec[r['tb']]
            a['p'] += 1; b['p'] += 1
            a['pf'] += r['score_a']; a['pa'] += r['score_b']
            b['pf'] += r['score_b']; b['pa'] += r['score_a']
            if r['score_a'] > r['score_b']:
                a['w'] += 1; b['l'] += 1
            else:
                b['w'] += 1; a['l'] += 1
    for v in rec.values():
        v['pts'] = v['w'] * WIN + v['l'] * LOSS
        v['diff'] = v['pf'] - v['pa']

    MO = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
    AR_D = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
    ORD = {1:'الأولى',2:'الثانية',3:'الثالثة',4:'الرابعة',5:'الخامسة',6:'السادسة',7:'السابعة',8:'الثامنة',
           9:'التاسعة',10:'العاشرة',11:'الحادية عشرة',12:'الثانية عشرة',13:'الثالثة عشرة',14:'الرابعة عشرة'}
    def fdate(d):
        dt = datetime.date.fromisoformat(d)
        return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)
    def ftime(t):
        if not t: return 'لم تُعلن'
        h, m = t.split(':')[:2]; h = int(h)
        return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), m, 'م' if h >= 12 else 'ص')

    rounds = {}
    for r in ms:
        rounds.setdefault(r['round_no'], []).append(r)
    per_round = max(1, len(teams) // 2)
    unknown_total = sum(max(0, per_round - len(v)) for v in rounds.values())
    no_time = sum(1 for r in ms if not r['match_time'])
    no_venue = sum(1 for r in ms if not r['venue'])
    n_time = len(ms) - no_time
    n_venue = len(ms) - no_venue
    first_date = min(r['match_date'] for r in ms) if ms else None
    last_date = max(r['match_date'] for r in ms) if ms else None
    played = [r for r in ms if r['status'] == 'finished' and r['score_a'] is not None]
    upcoming = sorted([r for r in ms if r['status'] == 'scheduled'],
                      key=lambda r: (r['match_date'], r['match_time'] or '99:99'))[:6]

    def row_teams(r):
        a, b = tlink(r['ta']), tlink(r['tb'])
        if r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None:
            return ('%s <b style="color:#1B2A41;font-size:15px">%d</b> '
                    '<span style="color:#98A2B3">×</span> '
                    '<b style="color:#1B2A41;font-size:15px">%d</b> %s') % (a, r['score_a'], r['score_b'], b)
        return '%s <span style="color:#98A2B3">×</span> %s' % (a, b)

    def row_badge(r):
        if r['status'] == 'finished' and r['score_a'] is not None:
            return 'انتهت'
        return ftime(r['match_time'])

    def tlink(tid):
        slug = teams[tid][1]
        return ('<a href="t-%s.html" style="color:#1B2A41;font-weight:700;text-decoration:none;'
                'border-bottom:2px solid #E8590C">%s</a>' % (E(slug), E(teams[tid][0])))

    CARD = ('<div style="border:1px solid #E6E9EF;border-radius:14px;padding:14px 16px;background:#fff;'
            'box-shadow:0 1px 3px rgba(16,24,40,.06);scroll-margin-top:90px">{body}</div>')
    MATCH = ('<div style="display:flex;gap:10px;align-items:flex-start;padding:9px 0;border-bottom:1px dashed #EDF0F4">'
             '<span style="flex:0 0 auto;background:#1B2A41;color:#fff;border-radius:8px;font-size:12px;font-weight:700;'
             'padding:3px 8px;white-space:nowrap">{time}</span>'
             '<span style="flex:1 1 auto;line-height:1.75">{teams}<br><span style="color:#667085;font-size:13px">'
             '{venue} · {date} · <a href="m-{mid}.html">صفحة الماتش</a></span></span></div>')
    H2 = '<h2 style="margin:%s;color:#1B2A41;font-size:20px">%s</h2>'

    h = ['<div class="wrap"><nav class="crumbs" aria-label="مسار التنقل">'
         '<a href="https://egybasketball.com/">الرئيسية</a> ← '
         '<a href="competitions-2026-27.html">البطولات</a> ← '
         '<a href="egyptian-basketball-superleague-men-2026-2027.html">دوري السوبر رجال</a> ← '
         '<span>المرحلة الترتيبية</span></nav>']

    # 1) intro
    h.append('<h2 style="margin:14px 0 6px;color:#1B2A41;font-size:20px">دوري السوبر المصري لكرة السلة رجال 2026–2027 — المرحلة الترتيبية — ' + cfg['group'] + '</h2>')
    h.append('<p class="upd">بطولة دوري السوبر المصري لكرة السلة رجال 2026–2027 بتلعب على مرحلتين: دور مجموعات '
             'بـ١٦ فريق على مجموعتين، بعدها المرحلة الترتيبية اللي بتحدد المراكز. الصفحة دي مركز البطولة '
             '(' + cfg['group'] + '): ترتيب الفرق الثمانية، جدول المباريات جولة بجولة، النتائج، والماتشات القادمة — '
             'كلها بتتولد من قاعدة بيانات الموقع أوتوماتيك.</p>')
    h.append(('<p class="upd"><b>الجدول الكامل ' + cfg['lam'] + ':</b> %d ماتش في %d جولة بين ٨ فرق، من %s إلى %s. '
             'المواعيد منشورة لـ<b>%d ماتش</b>. '
             + ('الصالات منشورة لـ<b>%d ماتش</b> — ' % n_venue if n_venue else '')
             + 'مفيش وقت أو صالة مفترضة. المصدر: منصة الاتحاد المصري لكرة السلة (Genius Sports، مسابقة 50668)'
             + cfg['src_note'] + '.</p>')
             % (len(ms), len(rounds), E(fdate(first_date)), E(fdate(last_date)), n_time))

    h.append('<p class="upd">الصفحة الرئيسية للبطولة (الترتيب والنتائج والماتشات القادمة للمجموعتين): '
             '<a href="egyptian-basketball-superleague-men-2026-2027.html"><b>دوري السوبر المصري لكرة السلة رجال '
             '2026–2027</b></a>.</p>')
    h.append('<p class="upd">تغطية الخبر: <a href="news-super-league-2026-12-18-opener.html"><b>'
             'دوري السوبر المصري لكرة السلة ينطلق الجمعة.. 112 مباراة تشعل صراع الكبار</b></a> — '
             'نظام البطولة والمواعيد المعلنة وأهم المواجهات.</p>')
    h.append('<p class="upd">المجموعة التانية في نفس البطولة: <a href="%s.html"><b>%s</b></a> — نفس البنية '
             '(ترتيب، جولات، نتائج، ماتشات قادمة).</p>' % (cfg['other'], cfg['other_name']))

    # 2) standings
    h.append('<h2 style="margin:24px 0 6px;color:#1B2A41;font-size:20px" id="standings">ترتيب دوري السوبر المصري — المرحلة الترتيبية — ' + cfg['group'] + '</h2>')
    if played:
        h.append('<p class="upd">الترتيب محسوب من نتائج المرحلة المسجلة (فوز %d نقطة، خسارة %d، ثم الفارق ثم المسجّل).</p>' % (WIN, LOSS))
    else:
        h.append('<p class="upd">المرحلة لسه ما بدأتش فكل الفرق صفر؛ الجدول بيتحدث تلقائيًا مع أول نتيجة تتسجل '
                 '(فوز %d نقطة وخسارة %d).</p>' % (WIN, LOSS))
    h.append('<style>.stt a{color:#1B2A41!important;text-decoration:none!important;font-weight:700}</style>')
    h.append('<div style="overflow-x:auto"><table class="stt"><thead><tr><th>#</th><th>الفريق</th><th>لعب</th>'
             '<th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفارق</th><th>النقاط</th></tr></thead><tbody>')
    order = sorted(rec.items(), key=lambda kv: (-kv[1]['pts'], -kv[1]['diff'], -kv[1]['pf'], kv[1]['name']))
    for i, (tid, v) in enumerate(order, 1):
        h.append('<tr><td>%d</td><td class="t"><a href="t-%s.html">%s</a></td><td>%d</td><td>%d</td><td>%d</td>'
                 '<td>%d</td><td>%d</td><td>\u200e%+d\u200e</td><td class="pt">%d</td></tr>'
                 % (i, E(v['slug']), E(v['name']), v['p'], v['w'], v['l'], v['pf'], v['pa'], v['diff'], v['pts']))
    h.append('</tbody></table></div>')

    # 3) fixtures by round + round jump links
    h.append('<p style="margin:26px 0 6px;color:#1B2A41;font-size:20px;font-weight:800" id="fixtures">'
             'جدول دوري السوبر لكرة السلة — المباريات حسب الجولات</p>')
    h.append('<div style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 14px">'
             + ''.join('<a href="#r%d" style="background:#FFF4E8;border:1px solid #E8590C;color:#1B2A41;'
                       'border-radius:14px;padding:3px 10px;font-size:13px;font-weight:700;text-decoration:none">ج%d</a>'
                       % (rnd, rnd) for rnd in sorted(rounds)) + '</div>')
    h.append('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px">')
    for rnd in sorted(rounds):
        ordn = ORD.get(rnd, str(rnd))
        body = ['<h2 style="font-size:17px;margin:0 0 8px;color:#1B2A41" id="r%d">الجولة %s – مواعيد ونتائج</h2>' % (rnd, ordn)]
        for r in rounds[rnd]:
            body.append(MATCH.format(time=E(row_badge(r)),
                                     teams=row_teams(r),
                                     venue=E(r['venue'] or ''), date=E(fdate(r['match_date'])), mid=r['id']))
        missing = max(0, per_round - len(rounds[rnd]))
        if missing:
            body.append('<div style="padding:9px 0;color:#B54708;font-size:13px">باقي ماتشات الجولة (%d): '
                        '<b>لم تُعلن</b></div>' % missing)
        h.append(CARD.format(body=''.join(body)))
    h.append('</div>')

    # 4) results
    h.append('<h2 style="margin:24px 0 6px;color:#1B2A41;font-size:20px" id="results">نتائج دوري السوبر رجال</h2>')
    if played:
        h.append('<ul class="fx">')
        for r in sorted(played, key=lambda r: r['match_date'], reverse=True):
            h.append('<li><span class="tm">%s</span> <a href="m-%d.html">%s \u200e%d – %d\u200e %s</a> '
                     '<span class="br">%s · %s</span></li>'
                     % (E(ftime(r['match_time'])), r['id'], E(r['a']), r['score_a'], r['score_b'], E(r['b']),
                        E(r['venue'] or 'لم تُعلن'), E(fdate(r['match_date']))))
        h.append('</ul>')
    else:
        h.append('<p class="upd">لسه مفيش نتائج مسجلة في المرحلة الترتيبية — أول ماتش معلن %s. '
                 'النتايج بتظهر هنا تلقائيًا بعد كل ماتش.</p>' % E(fdate(ms[0]['match_date']) if ms else ''))

    # 5) next matches
    h.append('<h2 style="margin:24px 0 6px;color:#1B2A41;font-size:20px" id="next">المباريات القادمة ومواعيدها</h2>')
    if upcoming:
        h.append('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px">')
        for r in upcoming:
            h.append('<div style="border:1px solid #E6E9EF;border-radius:12px;padding:12px 14px;background:#fff">'
                     '<div style="font-size:13px;color:#E8590C;font-weight:700">%s · %s</div>'
                     '<div style="margin:6px 0;line-height:1.8">%s <span style="color:#98A2B3">×</span> %s</div>'
                     '<div style="font-size:13px;color:#667085">%s · <a href="m-%d.html">صفحة الماتش</a></div></div>'
                     % (E(fdate(r['match_date'])), E(ftime(r['match_time'])), tlink(r['ta']), tlink(r['tb']),
                        E(r['venue'] or ''), r['id']))
        h.append('</div>')
    else:
        h.append('<p class="upd">مفيش ماتشات قادمة معلنة حاليًا.</p>')

    # 6) clubs
    h.append('<h2 style="margin:24px 0 6px;color:#1B2A41;font-size:20px" id="clubs">الأندية المشاركة في المرحلة الترتيبية</h2>')
    h.append('<ul class="fx" style="columns:2;column-gap:24px">')
    for tid, v in sorted(rec.items(), key=lambda kv: kv[1]['name']):
        h.append('<li><a href="t-%s.html">%s</a></li>' % (E(v['slug']), E(v['name'])))
    h.append('</ul>')
    h.append('<p style="margin:16px 0"><a href="egyptian-basketball-superleague-men-2026-2027.html">صفحة البطولة</a> · '
             '<a href="matches.html">كل المباريات</a> · <a href="results.html">النتائج</a> · '
             '<a href="tournaments.html">كل البطولات</a></p></div>')
    BODY = ''.join(h)

    # ---------------------------------------------------------------- JSON-LD
    def iso_start(r):
        return '%sT%s:00+02:00' % (r['match_date'], r['match_time']) if r['match_time'] else r['match_date']
    events = []
    for rnd in sorted(rounds):
        for r in rounds[rnd]:
            events.append({'@context': 'https://schema.org', '@type': 'SportsEvent',
                           'name': '%s × %s — دوري السوبر رجال 2026–2027، الجولة %s' % (r['a'], r['b'], ORD.get(rnd, rnd)),
                           'startDate': iso_start(r), 'eventStatus': 'https://schema.org/EventScheduled',
                           'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
                           'sport': 'Basketball', 'url': '%s/p/m-%d.html' % (SITE, r['id']),
                           'location': {'@type': 'Place', 'name': r['venue'] or 'لم تُعلن',
                                        'address': {'@type': 'PostalAddress', 'addressLocality': 'القاهرة', 'addressCountry': 'EG'}},
                           'homeTeam': {'@type': 'SportsTeam', 'name': r['a'], 'url': '%s/p/t-%s.html' % (SITE, r['sa'])},
                           'awayTeam': {'@type': 'SportsTeam', 'name': r['b'], 'url': '%s/p/t-%s.html' % (SITE, r['sb'])},
                           'organizer': {'@type': 'SportsOrganization', 'name': 'الاتحاد المصري لكرة السلة'},
                           'competitor': [{'@type': 'SportsTeam', 'name': r['a']}, {'@type': 'SportsTeam', 'name': r['b']}]})
    orgs = [{'@context': 'https://schema.org', '@type': 'SportsOrganization', 'name': v['name'],
             'url': '%s/p/t-%s.html' % (SITE, v['slug']), 'sport': 'Basketball'} for _, v in order]
    crumbs = [('الرئيسية', SITE + '/'), ('البطولات', SITE + '/p/competitions-2026-27.html'),
              ('دوري السوبر رجال', SITE + '/p/egyptian-basketball-superleague-men-2026-2027.html'),
              ('المرحلة الترتيبية', '%s/p/%s.html' % (SITE, cfg['slug']))]

    ALIAS_LINE = '<p class="also" style="margin:6px 0 10px;font-size:14px;color:#555">يُعرف أيضاً بـ: الدوري الممتاز لكرة السلة، دوري السوبر لكرة السلة، دوري اليانز لكرة السلة.</p>'
    ALT_JSON = '["الدوري الممتاز لكرة السلة", "دوري السوبر لكرة السلة", "دوري اليانز لكرة السلة", "الدوري التمهيدي لكرة السلة", "دوري السوبر المصري"]'
    shell = clean_shell(io.open(ROOT + '/p/s-cairo-u14g.html', encoding='utf-8').read())
    hero = ('<div class="hero"><div class="ribbon">دوري السوبر المصري رجال · <bdi>2026–2027</bdi></div>'
            '<h1>جدول مباريات دوري السوبر رجال <bdi>2026–2027</bdi> – ' + cfg['group'] + '</h1>' + ALIAS_LINE +
            '<p>مركز البطولة: الترتيب، جدول المباريات جولة بجولة، النتائج، والماتشات القادمة — '
            '%d ماتش في %d جولة بين ٨ فرق</p></div>' % (len(ms), len(rounds)))
    shell = re.sub(r'<div class="hero">.*?(?=<div class="wrap">)', hero, shell, count=1, flags=re.S)
    start = shell.find('<div class="wrap">')
    end = shell.find('<div class="foot">')
    assert start > 0 and end > start, 'shell markers not found'
    out = shell[:start] + BODY + '\n' + shell[end:]

    TITLE = ('جدول مباريات دوري السوبر رجال 2026–2027 – ' + cfg['group'] + ' (دوري اليانز – الدوري الممتاز)')
    DESC = ('دوري السوبر المصري لكرة السلة رجال 2026–2027: جدول دوري السوبر لكرة السلة جولة بجولة في ' + cfg['group'] +
            '، ترتيب دوري السوبر المصري، نتائج دوري السوبر رجال، الماتشات القادمة ومواعيدها — '
            'وهي نفس البطولة اللي بتتسمى الدوري الممتاز لكرة السلة ودوري اليانز لكرة السلة. الفرق: ' +
            '، '.join(v['name'] for _, v in order) + '.')
    CANON = '%s/p/%s.html' % (SITE, cfg['slug'])
    OGIMG = SITE + '/img/og-default.jpg'
    out = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % TITLE, out, count=1, flags=re.S)
    out = re.sub(r'(<meta name="description" content=").*?(")', lambda m: m.group(1) + DESC + m.group(2), out, count=1, flags=re.S)
    # clean_shell already removed the shell's identity tags; write this page's own set
    out = re.sub(r'<link rel="canonical"[^>]*>', '', out)
    out = re.sub(r'<meta[^>]*(?:property|name)=["\'](?:og:url|og:title|og:description|og:image|twitter:title|'
                 r'twitter:description|twitter:image|robots)["\'][^>]*>', '', out)
    HEAD = ('<link rel="canonical" href="%s">'
            '<meta name="robots" content="index,follow,max-image-preview:large">'
            '<meta property="og:url" content="%s">'
            '<meta property="og:title" content="%s">'
            '<meta property="og:description" content="%s">'
            '<meta property="og:image" content="%s">'
            '<meta name="twitter:title" content="%s">'
            '<meta name="twitter:description" content="%s">'
            '<meta name="twitter:image" content="%s">'
            % (CANON, CANON, E(TITLE), E(DESC), OGIMG, E(TITLE), E(DESC), OGIMG))
    out = out.replace('</head>', HEAD + '</head>', 1)
    LD = own_ld(CANON, TITLE, DESC, crumbs, lang='ar')
    LD = LD.replace('"@type": "WebPage",', '"@type": "WebPage", "alternateName": ' + ALT_JSON + ',', 1) + ''.join(
        '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False) for o in events + orgs)
    alt = ('<link rel="alternate" hreflang="ar" href="%s"/>'
           '<link rel="alternate" hreflang="x-default" href="%s"/>' % (CANON, CANON))
    out = out.replace('</head>', alt + LD + '</head>', 1)
    io.open(ROOT + '/p/' + cfg['slug'] + '.html', 'w', encoding='utf-8').write(out)
    print('wrote p/%s.html — %d rounds, %d matches, %d results, %d upcoming, %d unknown slots, %d teams, %d json-ld'
          % (cfg['slug'], len(rounds), len(ms), len(played), len(upcoming), unknown_total, len(teams), len(events) + len(orgs) + 2))


GROUPS = [
    dict(stage=278, slug='super-league-men-placement-2026-2027', group='المجموعة الثانية', lam='للمجموعة الثانية',
         other='super-league-men-group1-2026-2027', other_name='المجموعة الأولى',
         src_note='، ووقت وصالة ماتشات الزمالك من جدول النادي المعلن'),
    dict(stage=279, slug='super-league-men-group1-2026-2027', group='المجموعة الأولى', lam='للمجموعة الأولى',
         other='super-league-men-placement-2026-2027', other_name='المجموعة الثانية',
         src_note=''),
]
for cfg in GROUPS:
    build(cfg)
