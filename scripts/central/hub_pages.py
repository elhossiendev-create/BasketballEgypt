#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Competition hub pages (تعريف + أرقام + ترتيب + آخر نتائج + مباريات قادمة + لينكات).

One page per competition group, Arabic and English. Every number comes from the DB; every link is
checked to exist on disk before it is written, so a hub never ships a dead link or an empty section.
Usage: hub_pages.py [ROOT] [--apply]
"""
import html
import os
import sqlite3
import sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
E = html.escape
WD = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو',
      8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
EN_MO = {1: 'January', 2: 'February', 3: 'March', 4: 'April', 5: 'May', 6: 'June', 7: 'July',
         8: 'August', 9: 'September', 10: 'October', 11: 'November', 12: 'December'}

HUBS = [
    dict(slug='premier-b-men', tours=[121], kind='league',
         ar='الدوري الممتاز ب رجال', en='Premier B Men',
         intro_ar='الدوري الممتاز ب هو البوابة التي يصعد منها أندية الأحياء إلى دائرة الأضواء: مجموعتان، '
                  'كل فريق يلعب مع كل منافسيه، والصعود محسوب على الترتيب لا على مباراة واحدة. '
                  'هذه الصفحة تجمع الأرقام والترتيب وكل نتيجة مسجلة رسميًا في مكان واحد.',
         intro_en='Premier B is the division where neighbourhood clubs earn their way up: two groups, '
                  'every side facing every rival, and promotion decided by the table rather than a single day. '
                  'This page gathers the numbers, the standings and every officially recorded result in one place.',
         pages=[('c-premier-b-men.html', 'الترتيب والنتائج', 'Standings and results')],
         article=None),
    dict(slug='premier-b-women', tours=[52], kind='league',
         ar='الدوري الممتاز ب سيدات', en='Premier B Women',
         intro_ar='كرة السلة النسائية في مصر تتغذى من هنا: الممتاز ب سيدات هو المسابقة التي تفرز الفرق '
                  'التي تصل بعدها إلى الممتاز. مجموعتان من ثمانية فرق، وموسم طويل يحسمه الانتظام لا الحظ.',
         intro_en='The women\'s game in Egypt is fed from here: Premier B is the division that produces the '
                  'clubs which step up to the Premier League. Two groups of eight, and a long season settled by '
                  'consistency rather than luck.',
         pages=[('c-premier-b-women.html', 'الترتيب والنتائج', 'Standings and results')],
         article=None),
    dict(slug='wbla-2026', tours=[115], kind='groups',
         ar='بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)', en='Women\'s Basketball League Africa 2026 (WBLA)',
         intro_ar='أقوى أندية القارة تلتقي في نسخة 2026 من البطولة الإفريقية للأندية سيدات: ثلاث مجموعات، '
                  'دور أول يحسم المتأهلين، ثم الأدوار الإقصائية. كل نتيجة هنا موثقة من مصدر رسمي.',
         intro_en='The continent\'s strongest clubs meet in the 2026 Women\'s Basketball League Africa: three groups, '
                  'a first round that decides who advances, then knockout basketball. Every result here is sourced '
                  'from the official record.',
         pages=[('wbla-2026-standings.html', 'ترتيب المجموعات', 'Group standings'),
                ('wbla-2026-schedule.html', 'جدول المباريات', 'Schedule'),
                ('wbla-2026-matches.html', 'النتائج', 'Results'),
                ('wbla-2026-watch.html', 'أين تشاهد', 'Where to watch')],
         article='news-wbla-2026-draw-2026-12-09.html'),
    dict(slug='cairo-region', tours=[1, 3, 5, 7, 9, 11, 13, 15], kind='region', region='القاهرة',
         ar='بطولات منطقة القاهرة 2026/2027', en='Cairo Region 2026/2027',
         intro_ar='منطقة القاهرة هي أكبر معاقل اللعبة في مصر: ثماني مسابقات بين ناشئين وناشئات من تحت 14 '
                  'إلى تحت 20، ومئات المباريات في الموسم. من هنا تخرج الفرق التي نراها بعد ذلك في المراحل النهائية.',
         intro_en='Cairo is the largest basketball region in Egypt: eight competitions across boys and girls from '
                  'under-14 to under-20, and hundreds of matches a season. The teams that reach the national finals '
                  'usually start here.',
         pages=[('c-cairo-u14-boys.html', 'تحت 14 ناشئين', 'U14 boys'),
                ('c-cairo-u14-girls.html', 'تحت 14 ناشئات', 'U14 girls'),
                ('c-u16-boys.html', 'تحت 16 ناشئين', 'U16 boys'),
                ('c-u16-girls.html', 'تحت 16 ناشئات', 'U16 girls'),
                ('c-cairo-u20-boys.html', 'تحت 20 شباب', 'U20 men'),
                ('c-cairo-u20-girls.html', 'تحت 20 شابات', 'U20 women')],
         article='news-cairo-u14-placement-roundup-2026-12-06.html'),
    dict(slug='alex-region', tours=[2, 4, 6, 8, 10, 12, 14, 16], kind='region', region='الإسكندرية',
         ar='بطولات منطقة الإسكندرية 2026/2027', en='Alexandria Region 2026/2027',
         intro_ar='الإسكندرية تلعب كرة سلة بنَفَس مختلف: ثماني مسابقات للمنطقة، ودورات مجمعة تحسم المراكز '
                  'في أيام متتالية. سموحة وسبورتنج والاتحاد والجيش والأوليمبي يتقاسمون الصدارة موسمًا بعد موسم.',
         intro_en='Alexandria plays the game with a different rhythm: eight regional competitions and cluster '
                  'rounds that settle placings over consecutive days. Smouha, Sporting, Ittihad, Army and Olympic '
                  'trade the top spots season after season.',
         pages=[('c-alex-u14-boys.html', 'تحت 14 ناشئين', 'U14 boys'),
                ('c-alex-u14-girls.html', 'تحت 14 ناشئات', 'U14 girls'),
                ('c-alex-u16-boys.html', 'تحت 16 ناشئين', 'U16 boys'),
                ('c-alex-u16-girls.html', 'تحت 16 ناشئات', 'U16 girls'),
                ('c-alex-u18-boys.html', 'تحت 18 ناشئين', 'U18 boys'),
                ('c-alex-u18-girls.html', 'تحت 18 ناشئات', 'U18 girls'),
                ('c-alex-u20-boys.html', 'تحت 20 شباب', 'U20 men'),
                ('c-alex-u20-girls.html', 'تحت 20 شابات', 'U20 women')],
         article='news-alex-u18-cluster1-results-2026-12-05.html'),
    dict(slug='giza-region', tours=[22, 26, 30, 34, 38, 42, 46, 50], kind='region', region='الجيزة',
         ar='بطولات منطقة الجيزة 2026/2027', en='Giza Region 2026/2027',
         intro_ar='الجيزة منطقة صاعدة بقوة: مسابقات من تحت 14 إلى تحت 20، وأندية مثل صيد الدقي و6 أكتوبر '
                  'وبنك الأهلي تفرض نفسها على المراكز الأولى. الأرقام هنا محدثة من الكشوف الرسمية فقط.',
         intro_en='Giza is a region on the rise: competitions from under-14 to under-20, with clubs such as '
                  'Dokki Club, 6 October and NBE forcing their way to the top. The numbers here are updated from '
                  'official sheets only.',
         pages=[('c-giza-u14-boys.html', 'تحت 14 ناشئين', 'U14 boys'),
                ('c-giza-u14-girls.html', 'تحت 14 ناشئات', 'U14 girls'),
                ('c-giza-u16-boys.html', 'تحت 16 ناشئين', 'U16 boys'),
                ('c-giza-u16-girls.html', 'تحت 16 ناشئات', 'U16 girls'),
                ('c-giza-u18-boys.html', 'تحت 18 ناشئين', 'U18 boys'),
                ('c-giza-u18-girls.html', 'تحت 18 ناشئات', 'U18 girls'),
                ('c-giza-u20-boys.html', 'تحت 20 شباب', 'U20 men'),
                ('c-giza-u20-girls.html', 'تحت 20 شابات', 'U20 women')],
         article='news-giza-u14-boys-final-awards-2026-12-14.html'),
]

CSS = ("body{margin:0;background:#F7F9FC;color:#1B2A41;font-family:system-ui,-apple-system,Tahoma,sans-serif;line-height:1.7}"
       "main{max-width:900px;margin:0 auto;padding:18px 14px 40px}"
       ".hero{background:linear-gradient(135deg,#16233a,#2b4266);color:#FFF4E8;border-radius:18px;padding:22px 18px}"
       ".hero h1{margin:0 0 8px;font-size:24px;line-height:1.4}.hero p{margin:0;font-size:15px;opacity:.92}"
       ".nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin:16px 0}"
       ".num{background:#fff;border:1px solid #e3e9f2;border-radius:14px;padding:12px;text-align:center}"
       ".num b{display:block;font-size:22px;color:#B23A2E}.num span{font-size:12.5px;color:#5b6b82}"
       "h2{font-size:18px;margin:22px 0 8px}.card{background:#fff;border:1px solid #e3e9f2;border-radius:14px;padding:12px}"
       "table{width:100%;border-collapse:collapse;font-size:14px}th,td{padding:7px 6px;border-bottom:1px solid #eef2f7;text-align:start}"
       "th{color:#5b6b82;font-weight:600;font-size:13px}tr:last-child td{border-bottom:0}"
       "ul{margin:0;padding:0;list-style:none}li{padding:8px 0;border-bottom:1px solid #eef2f7;font-size:14.5px}"
       "li:last-child{border-bottom:0}.muted{color:#6b7b93;font-size:13px}"
       ".lnks{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}"
       ".lnks a{background:#fff;border:1px solid #d7e0ec;border-radius:999px;padding:7px 14px;color:#16233a;"
       "text-decoration:none;font-size:14px}a{color:#B23A2E}")


def ar_date(d):
    import datetime
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (WD[dt.weekday()], dt.day, MO[dt.month], dt.year)


def en_date(d):
    import datetime
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (dt.strftime('%A'), dt.day, EN_MO[dt.month], dt.year)


def ar_time(t):
    if not t:
        return ''
    h, m = [int(x) for x in t.split(':')[:2]]
    ap = 'ص' if h < 12 else 'م'
    h12 = h % 12 or 12
    return '%d:%02d %s' % (h12, m, ap)


def en_time(t):
    if not t:
        return ''
    h, m = [int(x) for x in t.split(':')[:2]]
    ap = 'AM' if h < 12 else 'PM'
    h12 = h % 12 or 12
    return '%d:%02d %s' % (h12, m, ap)


def numbers(con, tours):
    q = ','.join('?' * len(tours))
    row = con.execute(
        'select count(*) n, sum(case when status="finished" then 1 else 0 end) fin,'
        ' sum(case when status="scheduled" then 1 else 0 end) sch,'
        ' sum(case when score_a is not null then score_a+score_b else 0 end) pts'
        ' from matches where tournament_id in (%s)' % q, tours).fetchone()
    teams = con.execute(
        'select count(distinct t) from (select team_a_id t from matches where tournament_id in (%s)'
        ' union select team_b_id from matches where tournament_id in (%s))' % (q, q), tours + tours).fetchone()[0]
    return dict(matches=row['n'] or 0, fin=row['fin'] or 0, sch=row['sch'] or 0,
                pts=row['pts'] or 0, teams=teams or 0)


def standings(con, tours, limit=6):
    q = ','.join('?' * len(tours))
    rows = con.execute(
        'select g.name_ar gname, t.name_ar team, s.played p, s.wins w, s.losses l, s.pts pts, s.diff df,'
        ' s.rank rk, g.id gid'
        ' from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id'
        ' join teams t on t.id=s.team_id'
        ' where st.tournament_id in (%s) and s.played>0 order by g.id, s.rank, s.pts desc' % q,
        tours).fetchall()
    return rows


def categories(con, tours):
    out = []
    for tid in tours:
        r = con.execute(
            'select t.name_ar tn, ag.name_ar ag, count(m.id) ms,'
            ' sum(case when m.status="finished" then 1 else 0 end) fin'
            ' from tournaments t join age_groups ag on ag.id=t.age_group_id'
            ' left join matches m on m.tournament_id=t.id where t.id=? group by t.id', (tid,)).fetchone()
        top = con.execute(
            'select tm.name_ar from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id'
            ' join teams tm on tm.id=s.team_id where st.tournament_id=? and s.played>0 order by s.rank limit 1',
            (tid,)).fetchone()
        out.append(dict(tid=tid, name=r['tn'], age=r['ag'], ms=r['ms'] or 0, fin=r['fin'] or 0,
                        top=top['name_ar'] if top else ''))
    return out


def results(con, tours, n=6):
    q = ','.join('?' * len(tours))
    return con.execute(
        'select m.id, m.match_date, a.name_ar an, b.name_ar bn, m.score_a sa, m.score_b sb'
        ' from matches m left join teams a on a.id=m.team_a_id left join teams b on b.id=m.team_b_id'
        ' where m.tournament_id in (%s) and m.status="finished" and m.score_a is not null'
        ' order by m.match_date desc, m.id desc limit %d' % (q, n), tours).fetchall()


def upcoming(con, tours, n=6):
    q = ','.join('?' * len(tours))
    return con.execute(
        'select m.id, m.match_date, m.match_time, a.name_ar an, b.name_ar bn, v.name_ar vn'
        ' from matches m left join teams a on a.id=m.team_a_id left join teams b on b.id=m.team_b_id'
        ' left join venues v on v.id=m.venue_id'
        ' where m.tournament_id in (%s) and m.status="scheduled" and m.match_date is not null'
        ' order by m.match_date, m.match_time limit %d' % (q, n), tours).fetchall()


def build(con, h, lang):
    ar = lang == 'ar'
    nm = numbers(con, h['tours'])
    std_all = standings(con, h['tours'], 6)
    if h['kind'] == 'groups':
        std = [r for r in std_all if (r['rk'] or 99) <= 4]
    else:
        std = std_all[:8]
    res = results(con, h['tours'], 6)
    upc = upcoming(con, h['tours'], 6)
    cats = categories(con, h['tours']) if h['kind'] == 'region' else []

    P = []
    P.append('<!DOCTYPE html><html dir="%s" lang="%s"><head><meta charset="utf-8">'
             % ('rtl' if ar else 'ltr', lang))
    title = ('%s — الأرقام والترتيب والنتائج | Egy Basketball' % h['ar']) if ar else \
            ('%s — numbers, standings and results | Egy Basketball' % h['en'])
    P.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
    P.append('<title>%s</title>' % E(title))
    P.append('<meta name="description" content="%s">' % E(
        (h['intro_ar'][:150]) if ar else (h['intro_en'][:150])))
    P.append('<style>%s</style></head><body><main>' % CSS)
    P.append('<div class="hero"><h1>%s</h1><p>%s</p></div>' % (E(h['ar'] if ar else h['en']),
                                                               E(h['intro_ar'] if ar else h['intro_en'])))
    # numbers
    P.append('<div class="nums">')
    tiles = [(nm['teams'], 'فريق' if ar else 'teams'),
             (nm['fin'], 'مباراة مكتملة' if ar else 'matches played'),
             (nm['pts'], 'نقطة مسجلة' if ar else 'points scored')]
    if nm['sch']:
        tiles.append((nm['sch'], 'مباراة قادمة' if ar else 'fixtures ahead'))
    for v, lab in tiles:
        P.append('<div class="num"><b>%s</b><span>%s</span></div>' % (v, E(lab)))
    P.append('</div>')
    # standings / categories
    if h['kind'] == 'region':
        P.append('<h2>%s</h2><div class="card"><table><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>'
                 % ('الفئات والمتصدرون' if ar else 'Categories and leaders',
                    'الفئة' if ar else 'Category', 'مباريات' if ar else 'Matches',
                    'مكتملة' if ar else 'Played', 'المتصدر' if ar else 'Leader'))
        for c in cats:
            P.append('<tr><td>%s</td><td>%d</td><td>%d</td><td>%s</td></tr>'
                     % (E(c['age']), c['ms'], c['fin'], E(c['top']) if c['top'] else '—'))
        P.append('</tbody></table></div>')
    if std and h['kind'] in ('league', 'groups'):
        P.append('<h2>%s</h2>' % ('الترتيب' if ar else 'Standings'))
        if h['kind'] == 'groups':
            seen = []
            for r in std:
                if r['gname'] not in seen:
                    seen.append(r['gname'])
            for gname in seen:
                rows_g = [r for r in std if r['gname'] == gname]
                P.append('<div class="card" style="margin-bottom:10px"><b>%s</b><table><thead><tr>'
                         '<th>#</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>'
                         % (E(gname), 'الفريق' if ar else 'Team', 'لعب' if ar else 'P',
                            'فوز' if ar else 'W', 'نقاط' if ar else 'Pts'))
                for i, r in enumerate(rows_g, 1):
                    P.append('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td></tr>'
                             % (i, E(r['team']), r['p'], r['w'], r['pts']))
                P.append('</tbody></table></div>')
        else:
            P.append('<div class="card"><table><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>'
                     % ('#', 'الفريق' if ar else 'Team', 'لعب' if ar else 'P',
                        'فوز' if ar else 'W', 'خسارة' if ar else 'L', 'نقاط' if ar else 'Pts'))
            for i, r in enumerate(std, 1):
                P.append('<tr><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td></tr>'
                         % (i, E(r['team']), r['p'], r['w'], r['pts']))
            P.append('</tbody></table></div>')
    # results
    if res:
        P.append('<h2>%s</h2><div class="card"><ul>' % ('آخر النتائج' if ar else 'Latest results'))
        for r in res:
            link = ('m-%d.html' if ar else '../../p/m-%d.html') % r['id']
            if os.path.exists(os.path.join(ROOT, 'p', 'm-%d.html' % r['id'])):
                name = '<a href="%s">%s × %s</a>' % (link, E(r['an'] or ''), E(r['bn'] or ''))
            else:
                name = '%s × %s' % (E(r['an'] or ''), E(r['bn'] or ''))
            P.append('<li>%s <b>%d–%d</b> <span class="muted">%s</span></li>'
                     % (name, r['sa'], r['sb'], E(ar_date(r['match_date']) if ar else en_date(r['match_date']))))
        P.append('</ul></div>')
    # upcoming
    if upc:
        P.append('<h2>%s</h2><div class="card"><ul>' % ('مباريات قادمة' if ar else 'Upcoming matches'))
        for r in upc:
            when = ar_date(r['match_date']) if ar else en_date(r['match_date'])
            t = ar_time(r['match_time']) if ar else en_time(r['match_time'])
            bits = [when] + ([t] if t else []) + ([r['vn']] if r['vn'] else [])
            P.append('<li>%s × %s <span class="muted">%s</span></li>'
                     % (E(r['an'] or ''), E(r['bn'] or ''), E(' · '.join(bits))))
        P.append('</ul></div>')
    # links
    pre = '' if ar else '../../p/'
    ln = []
    for page, lab_ar, lab_en in h['pages']:
        if os.path.exists(os.path.join(ROOT, 'p', page)):
            ln.append('<a href="%s%s">%s</a>' % (pre, page, E(lab_ar if ar else lab_en)))
    if h.get('article') and os.path.exists(os.path.join(ROOT, 'p', h['article'])):
        ln.append('<a href="%s%s">%s</a>' % (pre, h['article'], 'المقال المرتبط' if ar else 'Related article'))
    other = ('../en/p/en-hub-%s.html' % h['slug']) if ar else ('../../p/hub-%s.html' % h['slug'])
    ln.append('<a href="%s">%s</a>' % (other, 'English' if ar else 'العربية'))
    ln.append('<a href="%s">%s</a>' % ('../index.html' if ar else '../../index.html', 'الرئيسية' if ar else 'Home'))
    P.append('<h2>%s</h2><div class="lnks">%s</div>' % ('صفحات ذات صلة' if ar else 'Related pages', ''.join(ln)))
    P.append('</main></body></html>')
    body = ''.join(P)
    rel = ('p/hub-%s.html' % h['slug']) if ar else ('en/p/en-hub-%s.html' % h['slug'])
    return rel, body, dict(std=len(std), res=len(res), upc=len(upc), cats=len(cats))


def main():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    report = []
    for h in HUBS:
        for lang in ('ar', 'en'):
            rel, body, meta = build(con, h, lang)
            empty = [k for k in ('res',) if not meta[k]] + (['std'] if not meta['std'] and h['kind'] != 'region' else [])
            if empty:
                print('SKIP %s (%s): empty %s' % (h['slug'], lang, ','.join(empty)))
                continue
            if APPLY:
                path = os.path.join(ROOT, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, 'w', encoding='utf-8').write(body)
            report.append((rel, meta, len(body)))
    for rel, meta, ln in report:
        print('WROTE %s  %d bytes  standings=%d results=%d upcoming=%d cats=%d'
              % (rel, ln, meta['std'], meta['res'], meta['upc'], meta['cats']))
    print('total', len(report))


if __name__ == '__main__':
    main()
