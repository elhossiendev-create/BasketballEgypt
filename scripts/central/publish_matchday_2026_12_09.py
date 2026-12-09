# -*- coding: utf-8 -*-
"""Match-day articles for Wednesday 9 December 2026: one article per region, from the DB only.
Every fact (teams, time, venue, standings, head-to-head, earlier results) is read from /tmp/central/multi_v3.db.
No player names, no predictions. A venue that is not recorded is left out. Every fixture links to its match page.
Writes: news rows (AR) -> news_pages.py builds the pages; data/en-twins/*.json for regions with full EN names.
Idempotent: re-running replaces the same slugs. Usage: publish_matchday_2026_12_09.py [ROOT]"""
import sqlite3, sys, os, json, html, re, datetime
sys.path.insert(0, '/tmp/central')
import en_names as EN

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TODAY = '2026-12-09'
E = html.escape
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو', 8: 'أغسطس', 9: 'سبتمبر',
      10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
MOE = {1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun', 7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct',
       11: 'Nov', 12: 'Dec'}
DISP = {'الاهلي': 'الأهلي'}  # display spelling only
dn = lambda s: DISP.get(s, s)


def atime(t):
    h, m = int(t[:2]), t[3:5]
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), m, 'م' if h >= 12 else 'ص')


def ad(d):
    x = datetime.date.fromisoformat(d)
    return '%d %s' % (x.day, MO[x.month])


def ed(d):
    x = datetime.date.fromisoformat(d)
    return '%d %s' % (x.day, MOE[x.month])


# regions: slug, label, hub page, match ids (lead fixture first), AR title, tournament line, keywords
REG = [
    dict(k='cairo-u20', ids=[2072, 2069, 2070, 2071], hub='z-cairo.html', rar='القاهرة', ren='Cairo',
         t_ar='الأهلي والجزيرة وجهًا لوجه، وأربع مباريات اليوم في شباب القاهرة تحت 20 سنة',
         t_en='Al Ahly meet Gezira in Cairo U20 young men: four games on the card today',
         kw='القاهرة, شباب تحت 20 سنة, الأهلي, الجزيرة, مباريات اليوم, كرة السلة'),
    dict(k='alexandria-u20g', ids=[4859, 4858], hub='z-alexandria.html', rar='الإسكندرية', ren='Alexandria',
         t_ar='سبورتنج أمام الأوليمبي وسموحة أمام الاتحاد السكندري في شابات الإسكندرية تحت 20 سنة',
         t_en='Sporting v Olympi and Smouha v Ittihad Alexandria in the Alexandria U20 young women championship',
         kw='الإسكندرية, شابات تحت 20 سنة, سبورتنج, الأوليمبي, سموحة, الاتحاد السكندري, مباريات اليوم'),
    dict(k='giza-u18', ids=[2910, 2918, 2911, 2919], hub='z-giza.html', rar='الجيزة', ren='Giza',
         t_ar='أربع مباريات في دوري النخبة للناشئين تحت 18 سنة بالجيزة اليوم، في مجموعتين',
         t_en='Four games in two groups of the Giza Nokhba League U18 boys today',
         kw='الجيزة, دوري النخبة, ناشئين تحت 18 سنة, مباريات اليوم, كرة السلة'),
    dict(k='dakahlia-u16', ids=[3847, 3843, 3841, 3845], hub='z-dakahlia.html', rar='الدقهلية ودمياط', ren=None,
         t_ar='المتصدر جزيرة الورد أ أمام جزيرة الورد ب، ومواجهة المركزين الثاني والثالث في الدقهلية ودمياط تحت 16',
         t_en=None,
         kw='الدقهلية, دمياط, تحت 16 سنة, بنين, جزيرة الورد, م ش دمياط, م ش ستاد المنصورة, مباريات اليوم'),
    dict(k='suez-u14g', ids=[4168], hub='z-suez-ismailia.html', rar='السويس والإسماعيلية', ren=None,
         t_ar='منتخب السويس يلاقي غزل السويس اليوم في دوري ناشئات تحت 14 سنة بالسويس والإسماعيلية',
         t_en=None, kw='السويس, الإسماعيلية, ناشئات تحت 14 سنة, منتخب السويس, غزل السويس, مباريات اليوم'),
    dict(k='sharqia-u16g', ids=[2739], hub='z-sharqia.html', rar='الشرقية', ren='Sharqia',
         t_ar='غار حراء يلاقي م ش أبو كبير اليوم في ناشئات الشرقية تحت 16 سنة',
         t_en='Ghar Hira face Abu Kebir Youth Center today in the Sharqia U16 girls league',
         kw='الشرقية, ناشئات تحت 16 سنة, غار حراء, م ش أبو كبير, مباريات اليوم'),
]


def mrow(i):
    return c.execute("""select m.*,ta.name_ar an,tb.name_ar bn,v.name_ar vn,t.name_ar tn,t.name_en ten,m.stage_id sid
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        join tournaments t on t.id=m.tournament_id left join venues v on v.id=m.venue_id where m.id=?""", (i,)).fetchone()


def page_exists(i):
    return os.path.exists('%s/p/m-%d.html' % (ROOT, i))


def played(tid, team):
    return c.execute("""select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id
        join teams tb on tb.id=m.team_b_id where m.tournament_id=? and (m.team_a_id=? or m.team_b_id=?)
        and m.status='finished' and m.score_a is not null and m.match_date<? and m.match_date>='2026-08-01'
        order by m.match_date,m.id""", (tid, team, team, TODAY)).fetchall()


def own(m, team):
    if m['team_a_id'] == team:
        return m['score_a'], m['score_b'], m['bn']
    return m['score_b'], m['score_a'], m['an']


def link(i, text, up='', lang='ar'):
    assert page_exists(i), 'no match page m-%d' % i
    return '<a href="%sm-%d.html">%s</a>' % (up, i, text)


def res_ar(m, team):
    s, o, opp = own(m, team)
    wo = ' بالانسحاب' if m['is_walkover'] else ''
    if s > o:
        t = 'فوز%s على %s بنتيجة %d مقابل %d' % (wo, dn(opp), s, o)
    else:
        t = 'خسارة%s أمام %s بنتيجة %d مقابل %d' % (wo, dn(opp), s, o)
    return '%s (%s)' % (t, link(m['id'], ad(m['match_date'])))


def res_en(m, team):
    s, o, opp = own(m, team)
    oppen = EN.team(opp)
    wo = ' by walkover' if m['is_walkover'] else ''
    t = ('beat %s %d-%d%s' % (oppen, s, o, wo)) if s > o else ('lost to %s %d-%d%s' % (oppen, s, o, wo))
    return '%s (%s)' % (t, link(m['id'], ed(m['match_date']), '../../p/'))


def record(tid, team):
    rs = played(tid, team)
    w = sum(1 for m in rs if own(m, team)[0] > own(m, team)[1])
    return len(rs), w, len(rs) - w


def h2h(tid, a, b, skip):
    return c.execute("""select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id
        join teams tb on tb.id=m.team_b_id where m.tournament_id=? and m.id<>? and m.status='finished'
        and m.score_a is not null and m.match_date<? and m.match_date>='2026-08-01'
        and ((m.team_a_id=? and m.team_b_id=?) or (m.team_a_id=? and m.team_b_id=?)) order by m.match_date""",
                     (tid, skip, TODAY, a, b, b, a)).fetchall()


def stand(gid, team):
    if not gid:
        return None
    return c.execute("select played,wins,losses,pts,rank from standings where group_id=? and team_id=?", (gid, team)).fetchone()


def tcount(tid):
    return c.execute("select count(*) from matches where tournament_id=? and status='finished' and score_a is not null and match_date<? and match_date>='2026-08-01'", (tid, TODAY)).fetchone()[0]


def team_pages(i, names):
    """t-*.html links found on the match page whose h1 equals the team name exactly."""
    f = '%s/p/m-%d.html' % (ROOT, i)
    src = open(f, encoding='utf8').read()
    out = {}
    for h in sorted(set(re.findall(r'href="(t-[^"#]*\.html)"', src))):
        pf = '%s/p/%s' % (ROOT, h)
        if not os.path.exists(pf):
            continue
        t = open(pf, encoding='utf8').read()
        mm = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        if mm:
            out.setdefault(re.sub(r'<[^>]+>', '', mm.group(1)).strip(), h)
    return [(n, out[n]) for n in names if n in out]


def build_ar(r):
    ms = [mrow(i) for i in r['ids']]
    for m in ms:
        assert m['match_date'] == TODAY and m['status'] == 'scheduled', m['id']
    tn = ms[0]['tn']
    n = len(ms)
    P = []
    nwords = {1: 'مباراة واحدة', 2: 'مباراتان', 3: '3 مباريات', 4: '4 مباريات'}[n]
    lead = ''
    m0 = ms[0]
    if tcount(m0['tournament_id']) > 0:
        pa, wa_, la_ = record(m0['tournament_id'], m0['team_a_id'])
        pb, wb_, lb_ = record(m0['tournament_id'], m0['team_b_id'])
        sa0, sb0 = stand(m0['group_id'], m0['team_a_id']), stand(m0['group_id'], m0['team_b_id'])
        if sa0 and sb0:
            lead = ' أول لقاء في الجدول يجمع صاحب المركز %d (%s) وصاحب المركز %d (%s) في ترتيب المجموعة.' % (sa0['rank'], E(dn(m0['an'])), sb0['rank'], E(dn(m0['bn'])))
        elif pa and pb and la_ == 0 and lb_ == 0:
            lead = ' يتقدم البرنامج لقاء %s و%s، وكلاهما بلا أي خسارة في %s مسجلة في المسابقة.' % (E(dn(m0['an'])), E(dn(m0['bn'])), mw(min(pa, pb)))
    P.append('<p>تُلعب اليوم الأربعاء 9 ديسمبر 2026 %s ضمن %s.%s</p>' % (nwords, E(tn), lead))
    P.append('<h2>مباريات اليوم</h2><ul>')
    for m in ms:
        v = '، %s' % E(m['vn']) if m['vn'] else ''
        P.append('<li>%s: %s%s</li>' % (atime(m['match_time']), link(m['id'], '%s × %s' % (E(dn(m['an'])), E(dn(m['bn'])))), v))
    P.append('</ul>')
    for m in ms:
        tid = m['tournament_id']
        a, b = m['team_a_id'], m['team_b_id']
        P.append('<h2>%s</h2>' % link(m['id'], '%s × %s' % (E(dn(m['an'])), E(dn(m['bn'])))))
        meta = 'الموعد: %s' % atime(m['match_time'])
        if m['vn']:
            meta += '، المكان: %s' % E(m['vn'])
        if r['k'] == 'giza-u18' and m['group_id']:
            gname = c.execute('select name_ar from groups where id=?', (m['group_id'],)).fetchone()[0]
            meta += '، %s' % E(gname)
        P.append('<p>%s.</p>' % meta)
        tp = team_pages(m['id'], [m['an'], m['bn']])
        if tp:
            P.append('<p>صفحات الفرق: %s.</p>' % ' · '.join('<a href="%s">%s</a>' % (h, E(dn(n))) for n, h in tp))
        sa, sb = stand(m['group_id'], a), stand(m['group_id'], b)
        if sa and sb:
            P.append('<p>في ترتيب المجموعة: %s في المركز %d برصيد %d نقطة من %d مباراة (فاز %d وخسر %d)، و%s في المركز %d برصيد %d نقطة من %d مباراة (فاز %d وخسر %d).</p>' % (
                E(dn(m['an'])), sa['rank'], sa['pts'], sa['played'], sa['wins'], sa['losses'],
                E(dn(m['bn'])), sb['rank'], sb['pts'], sb['played'], sb['wins'], sb['losses']))
        if tcount(tid) > 0:
            hh = h2h(tid, a, b, m['id'])
            if hh:
                items = []
                for h in hh:
                    wa, la = (h['an'], h['bn']) if h['score_a'] > h['score_b'] else (h['bn'], h['an'])
                    ws, ls = max(h['score_a'], h['score_b']), min(h['score_a'], h['score_b'])
                    items.append('فاز %s على %s بنتيجة %d مقابل %d (%s)' % (E(dn(wa)), E(dn(la)), ws, ls, link(h['id'], ad(h['match_date']))))
                P.append('<p>التقى الفريقان %s في هذه المسابقة هذا الموسم: %s.</p>' % (
                    'مرة واحدة' if len(hh) == 1 else '%d مرات' % len(hh), '، '.join(items)))
            else:
                P.append('<p>لا توجد مواجهة سابقة بين الفريقين مسجلة في هذه المسابقة هذا الموسم.</p>')
            for team, nm in ((a, m['an']), (b, m['bn'])):
                rs = played(tid, team)
                if not rs:
                    continue
                pl, w, l = record(tid, team)
                last = rs[-3:][::-1]
                P.append('<p>%s: لعب %s مسجلة في المسابقة (فاز %d وخسر %d). آخر نتائجه: %s.</p>' % (
                    E(dn(nm)), mw(pl), w, l, '، '.join(res_ar(x, team) for x in last)))
    # closing links
    sid = ms[0]['sid']
    cl = []
    if os.path.exists('%s/p/st-%d.html' % (ROOT, sid)):
        cl.append('<a href="st-%d.html">صفحة المرحلة وترتيبها</a>' % sid)
    if os.path.exists('%s/p/%s' % (ROOT, r['hub'])):
        cl.append('<a href="%s">صفحة منطقة %s</a>' % (r['hub'], r['rar']))
    cl.append('<a href="matches.html">كل مباريات اليوم على الموقع</a>')
    P.append('<p>روابط سريعة: %s.</p>' % ' · '.join(cl))
    body = '<!--BY--><p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">إعداد: الحسين محمود محمد</p><p class="byc" style="margin:0 0 10px;font-size:13px;color:#6b7280">للتواصل: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a></p><!--/BY-->' + ''.join(P)
    first = '، '.join('%s × %s %s' % (dn(m['an']), dn(m['bn']), atime(m['match_time'])) for m in ms[:2])
    desc = ('%s اليوم الأربعاء 9 ديسمبر 2026 في %s: %s' % (nwords, tn, first))
    if len(desc) > 158:
        desc = desc[:155].rsplit(' ', 1)[0] + '...'
    return body, desc


def mw(n):
    return '%d %s' % (n, 'مباراة' if n > 10 or n == 1 else 'مباريات')


def sx(n, one, many):
    return one if n == 1 else many


def build_en(r):
    ms = [mrow(i) for i in r['ids']]
    names = set()
    for m in ms:
        names |= {m['an'], m['bn']}
    if any(EN.team(x) in (None, '') for x in names):
        return None
    tn_en = ms[0]['ten'] or EN.tournament(ms[0]['tn'])
    if not tn_en:
        return None
    n = len(ms)
    P = []
    P.append('<p>%s %s played today, Wednesday 9 December 2026, in the %s (%s region).</p>' % (
        {1: 'One match is', 2: 'Two matches are', 3: 'Three matches are', 4: 'Four matches are'}[n], '', tn_en, r['ren']))
    P[0] = P[0].replace(' played today', 'scheduled for today').replace('  ', ' ')
    P[0] = '<p>%s scheduled for today, Wednesday 9 December 2026, in the %s (%s region).</p>' % (
        {1: 'One match is', 2: 'Two matches are', 3: 'Three matches are', 4: 'Four matches are'}[n], tn_en, r['ren'])
    P.append('<h2>Today\'s matches</h2><ul>')
    for m in ms:
        P.append('<li>%s: %s</li>' % (m['match_time'][:5], link(m['id'], '%s v %s' % (EN.team(m['an']), EN.team(m['bn'])), '../../p/')))
    P.append('</ul>')
    P.append('<p>Venue names are given on each match page.</p>')
    for m in ms:
        tid = m['tournament_id']
        a, b = m['team_a_id'], m['team_b_id']
        P.append('<h2>%s</h2>' % link(m['id'], '%s v %s' % (EN.team(m['an']), EN.team(m['bn'])), '../../p/'))
        P.append('<p>Kick-off: %s.</p>' % m['match_time'][:5])
        if tcount(tid) > 0:
            hh = h2h(tid, a, b, m['id'])
            if hh:
                items = []
                for h in hh:
                    wa, la = (h['an'], h['bn']) if h['score_a'] > h['score_b'] else (h['bn'], h['an'])
                    ws, ls = max(h['score_a'], h['score_b']), min(h['score_a'], h['score_b'])
                    items.append('%s beat %s %d-%d (%s)' % (EN.team(wa), EN.team(la), ws, ls, link(h['id'], ed(h['match_date']), '../../p/')))
                P.append('<p>The two teams have met %s in this competition this season: %s.</p>' % (
                    'once' if len(hh) == 1 else '%d times' % len(hh), '; '.join(items)))
            else:
                P.append('<p>No earlier meeting between the two teams is recorded in this competition this season.</p>')
            for team, nm in ((a, m['an']), (b, m['bn'])):
                rs = played(tid, team)
                if not rs:
                    continue
                pl, w, l = record(tid, team)
                last = rs[-3:][::-1]
                P.append('<p>%s: %d recorded %s in the competition (%d won, %d lost). Latest results: %s.</p>' % (
                    EN.team(nm), pl, sx(pl, 'game', 'games'), w, l, '; '.join(res_en(x, team) for x in last)))
    P.append('<p>Quick links: <a href="../../p/matches.html">all matches on the site</a>.</p>')
    P.append('<p class="src">Source: competition fixtures and results recorded on Egy Basketball, 2026/27 season.</p>')
    first = '; '.join('%s v %s %s' % (EN.team(m['an']), EN.team(m['bn']), m['match_time'][:5]) for m in ms[:2])
    desc = '%d %s on Wednesday 9 December 2026 in the %s: %s' % (n, sx(n, 'match', 'matches'), tn_en, first)
    if len(desc) > 158:
        desc = desc[:155].rsplit(' ', 1)[0] + '...'
    return P, desc


MRK = {}
for r in REG[::-1]:  # inserted last = shown first on the homepage (Cairo last)
    slug = 'matchday-%s-2026-12-09' % r['k']
    body, desc = build_ar(r)
    U = 'https://egybasketball.com/p/news-%s.html' % slug
    jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle", "mainEntityOfPage": {"@type": "WebPage", "@id": U},
                     "headline": r['t_ar'][:110], "description": desc, "datePublished": TODAY + "T10:30:00+02:00",
                     "dateModified": TODAY + "T10:30:00+02:00", "inLanguage": "ar",
                     "image": {"@type": "ImageObject", "url": "https://egybasketball.com/img/og-default-ar.jpg", "width": 1200, "height": 630},
                     "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                     "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": "https://egybasketball.com/"}}, ensure_ascii=False)
    c.execute("delete from news where slug=?", (slug,))
    c.execute("""insert into news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,status,label,keywords,jsonld)
      values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (slug, r['t_ar'], desc, body, None, None, None, None, TODAY,
                                               'جداول ونتائج Egy Basketball 2026/2027', 'published', 'مباريات اليوم', r['kw'], jl))
    en = build_en(r) if r['t_en'] else None
    p = ROOT + '/data/en-twins/news-%s.json' % slug
    if en:
        blocks, edesc = en
        json.dump({'slug': 'news-' + slug, 'pub': TODAY, 'en_title': r['t_en'], 'en_desc': edesc, 'blocks': blocks},
                  open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    else:
        if os.path.exists(p):
            os.remove(p)
    print(slug, 'AR ok | EN', 'yes' if en else 'no (missing English names)')
c.commit()
