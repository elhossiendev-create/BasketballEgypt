# -*- coding: utf-8 -*-
"""Build the missing Suez & Ismailia zone tournament pages (5) plus a zone hub, from the DB.
Shell cloned from an existing zone page so site chrome stays identical.
Usage: suez_zone_pages.py ROOT [--apply]"""
import sqlite3, re, sys, os, html, json, datetime
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld


ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'
SHELL = clean_shell(open(os.path.join(ROOT, 'p', 'z-gz-u14-boys.html'), encoding='utf-8').read())
TODAY = datetime.date(2026, 12, 14)
TODAY_AR = '14 ديسمبر 2026'
E = html.escape

TOURS = [
    (102, 'z-suez-u14-girls', 'دوري منطقة السويس والإسماعيلية تحت 14 سنة ناشئات'),
    (103, 'z-suez-u14-boys', 'دوري منطقة السويس والإسماعيلية تحت 14 سنة ناشئين'),
    (104, 'z-suez-u16-girls', 'دوري منطقة السويس والإسماعيلية تحت 16 سنة ناشئات'),
    (105, 'z-suez-u16-boys', 'دوري منطقة السويس والإسماعيلية تحت 16 سنة ناشئين'),
    (106, 'z-suez-u18-girls', 'دوري منطقة السويس والإسماعيلية تحت 18 سنة ناشئات'),
]

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
CLUB = {'منتخب السويس': 'club-c330.html', 'هيئة قناة السويس': 'club-c331.html',
        'غزل السويس': 'club-c332.html', 'مركز شباب السلام بالسويس': 'club-c333.html'}
DAYS = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

def d_ar(iso):
    if not iso: return 'يُعلن لاحقاً'
    d = datetime.date.fromisoformat(iso)
    return '%s %d %s %d' % (DAYS[d.weekday()], d.day, MONTHS[d.month - 1], d.year)

def team_link(name):
    slug = CLUB.get(name)
    return '<a href="%s">%s</a>' % (slug, E(name)) if slug else E(name)

def matches_for(tid):
    return c.execute("""select m.id,m.match_date,m.match_time,m.score_a,m.score_b,m.status,m.is_walkover,
        coalesce(ta.name_ar,m.slot_a) na, coalesce(tb.name_ar,m.slot_b) nb,v.name_ar vn
        from matches m left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id
        left join venues v on v.id=m.venue_id where m.tournament_id=? order by m.match_date is null,m.match_date,m.match_time,m.id""", (tid,)).fetchall()

sys.path.insert(0, os.path.join(ROOT, 'scripts', 'central'))
import match_state

def score_cell(m):
    if m['status'] == 'finished' and m['score_a'] is not None:
        return '%s مقابل %s' % (m['score_a'], m['score_b']) + (' (انسحاب)' if m['is_walkover'] else '')
    lab = match_state.state_label(m['status'], m['match_date'], bool(m['score_a'] is not None),
                                 today_str=TODAY.isoformat())
    return lab or ''

def build(tid, slug, name):
    ms = matches_for(tid)
    teams = []
    for m in ms:
        for t in (m['na'], m['nb']):
            if t and t not in teams: teams.append(t)
    played = [m for m in ms if m['status'] == 'finished' and m['score_a'] is not None]
    # standings only from finished matches
    st = {t: dict(p=0, w=0, l=0, f=0, a=0) for t in teams}
    for m in played:
        a, b = m['na'], m['nb']
        if a not in st or b not in st: continue
        st[a]['p'] += 1; st[b]['p'] += 1
        st[a]['f'] += m['score_a']; st[a]['a'] += m['score_b']
        st[b]['f'] += m['score_b']; st[b]['a'] += m['score_a']
        if m['score_a'] > m['score_b']: st[a]['w'] += 1; st[b]['l'] += 1
        else: st[b]['w'] += 1; st[a]['l'] += 1
    order = sorted(teams, key=lambda t: (-st[t]['w'], -(st[t]['f'] - st[t]['a']), -st[t]['f']))
    title = '%s 2026/2027: النتايج والجدول والترتيب | Egy Basketball' % name
    desc = '%s 2026/2027: جدول المباريات ونتايج كل جولة وترتيب الفرق والملاعب. %d فرق و%d مباراة.%s' % (
        name, len(teams), len(ms), ' النتايج متاحة.' if played else ' النتايج لم تُنشر بعد.')
    desc = re.sub(r'\s+', ' ', desc)[:300]
    h = ["<h1>%s 2026/2027</h1>" % E(name),
         "<p>%s هي بطولة منطقة السويس والإسماعيلية لكرة السلة، وفيها %d فرق و%d مباراة في الداتا المسجلة عندنا. الصفحة دي أب لكل ماتشات البطولة وترتيبها.</p>" % (E(name), len(teams), len(ms)),
         '<h2>الجدول والنتايج</h2>',
         '<table style="border-collapse:collapse;width:100%;font-size:15px"><thead><tr>'
         '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">التاريخ</th>'
         '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">الماتش</th>'
         '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">النتيجة</th>'
         '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">الملعب</th></tr></thead><tbody>']
    for m in ms:
        h.append('<tr><td style="border:1px solid #bbb;padding:6px">%s</td>'
                 '<td style="border:1px solid #bbb;padding:6px"><a href="m-%d.html">%s × %s</a></td>'
                 '<td style="border:1px solid #bbb;padding:6px">%s</td>'
                 '<td style="border:1px solid #bbb;padding:6px">%s</td></tr>' % (
                     d_ar(m['match_date']), m['id'], team_link(m['na']), team_link(m['nb']),
                     score_cell(m), E(m['vn'] or '—')))
    h.append('</tbody></table>')
    h.append('<h2>الفرق المشاركة</h2><ul>' + ''.join('<li>%s</li>' % team_link(t) for t in teams) + '</ul>')
    h.append('<h2>الترتيب</h2>')
    if played:
        h.append('<table style="border-collapse:collapse;font-size:15px"><thead><tr>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">#</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">الفريق</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">لعب</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">فاز</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">خسر</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">له</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">عليه</th>'
                 '<th style="border:1px solid #bbb;padding:6px;background:#FFF3EA">الفارق</th></tr></thead><tbody>')
        for i, t in enumerate(order, 1):
            s = st[t]
            h.append('<tr><td style="border:1px solid #bbb;padding:6px">%d</td><td style="border:1px solid #bbb;padding:6px">%s</td>'
                     '<td style="border:1px solid #bbb;padding:6px">%d</td><td style="border:1px solid #bbb;padding:6px">%d</td>'
                     '<td style="border:1px solid #bbb;padding:6px">%d</td><td style="border:1px solid #bbb;padding:6px">%d</td>'
                     '<td style="border:1px solid #bbb;padding:6px">%d</td><td style="border:1px solid #bbb;padding:6px">%+d</td></tr>'
                     % (i, team_link(t), s['p'], s['w'], s['l'], s['f'], s['a'], s['f'] - s['a']))
        h.append('</tbody></table>')
    else:
        h.append('<p>مفيش نتايج منشورة للبطولة دي لحد دلوقتي، فمفيش ترتيب محسوب. الجدول فوق فيه كل المباريات بمواعيدها، والترتيب هيتحسب أول ما تظهر نتايج رسمية.</p>')
    h.append('<h2>روابط تخص البطولة</h2><ul><li><a href="z-suez.html">منطقة السويس والإسماعيلية: كل البطولات</a></li>'
             '<li><a href="tournaments.html">كل البطولات</a></li><li><a href="matches.html">كل المباريات</a></li></ul>')
    h.append('<p class="dt">آخر تحديث: %s</p>' % TODAY_AR)
    body = ''.join(h)
    return body, title, desc, ms

def write_page(slug, name, body, title, desc, ms):
    s = open(SHELL, encoding='utf8').read()
    s = s.replace('z-gz-u14-boys', slug).replace('مباريات منطقة الجيزة ناشئين تحت 14 سنة', name)
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % E(title), s, count=1)
    s = re.sub(r'(name="description" content=")[^"]*(")', lambda m: m.group(1) + E(desc) + m.group(2), s, count=1)
    for pat in [r'(property="og:title" content=")[^"]*(")', r'(name="twitter:title" content=")[^"]*(")']:
        s = re.sub(pat, lambda m: m.group(1) + E(title) + m.group(2), s, count=1)
    for pat in [r'(property="og:description" content=")[^"]*(")', r'(name="twitter:description" content=")[^"]*(")']:
        s = re.sub(pat, lambda m: m.group(1) + E(desc) + m.group(2), s, count=1)
    style = re.search(r"<style data-acc='1'>.*?</style>", s, re.S)
    style = style.group(0) if style else ''
    # drop every inherited JSON-LD block; ours are appended at the end
    s = re.sub(r"<script type='application/ld\+json'>.*?</script>", '', s, flags=re.S)
    i = s.find("<h1 class='post-title")
    j = s.find('<!--SHR-->', i)
    assert i > 0 and j > i
    s = s[:i] + style + body + s[j:]
    url = 'https://egybasketball.com/p/%s.html' % slug
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://egybasketball.com/"},
            {"@type": "ListItem", "position": 2, "name": "البطولات", "item": "https://egybasketball.com/p/tournaments.html"},
            {"@type": "ListItem", "position": 3, "name": "منطقة السويس والإسماعيلية", "item": "https://egybasketball.com/p/z-suez.html"},
            {"@type": "ListItem", "position": 4, "name": name, "item": url}]},
        {"@context": "https://schema.org", "@type": "SportsOrganization", "name": name, "sport": "Basketball",
         "url": url, "areaServed": {"@type": "AdministrativeArea", "name": "السويس والإسماعيلية"}},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "مباريات %s 2026/2027" % name,
         "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": "https://egybasketball.com/p/m-%d.html" % m['id']}
                             for n, m in enumerate(ms)]}]
    ld_html = ''.join("<script type='application/ld+json'>%s</script>" % json.dumps(o, ensure_ascii=False) for o in ld)
    if 'rel="canonical"' not in s:
        s = s.replace('</head>', '<link rel="canonical" href="%s">' % url + '</head>', 1)
    s = s.replace('</head>', ld_html + '</head>', 1)
    out = os.path.join(ROOT, 'p', slug + '.html')
    if APPLY: open(out, 'w', encoding='utf8').write(s)
    return out, len(s)

def build_hub(entries):
    h = ['<h1>منطقة السويس والإسماعيلية لكرة السلة 2026/2027</h1>',
         '<p>بطولات منطقة السويس والإسماعيلية في موسم 2026/2027، وكل بطولة ليها صفحتها بالجدول والنتايج والترتيب.</p>',
         '<h2>البطولات</h2><ul>']
    for slug, name, n, ms_count in entries:
        h.append('<li><a href="%s.html">%s</a> — %d فرق، %d مباراة</li>' % (slug, E(name), n, ms_count))
    h += ['</ul>', '<h2>الفرق</h2><ul>' + ''.join('<li><a href="%s">%s</a></li>' % (v, E(k)) for k, v in CLUB.items()) + '</ul>',
          '<h2>روابط</h2><ul><li><a href="tournaments.html">كل البطولات</a></li><li><a href="regions.html">كل المناطق</a></li><li><a href="matches.html">كل المباريات</a></li></ul>',
          '<p class="dt">آخر تحديث: %s</p>' % TODAY_AR]
    return ''.join(h)

entries = []
for tid, slug, name in TOURS:
    body, title, desc, ms = build(tid, slug, name)
    teams = set()
    for m in ms: teams.update([m['na'], m['nb']])
    out, size = write_page(slug, name, body, title, desc, ms)
    entries.append((slug, name, len(teams), len(ms)))
    print('%-22s %s (%d bytes) matches=%d teams=%d' % (slug, 'written' if APPLY else 'dry', size, len(ms), len(teams)))
body = build_hub(entries)
write_page('z-suez', 'منطقة السويس والإسماعيلية', body,
           'منطقة السويس والإسماعيلية لكرة السلة 2026/2027: البطولات والنتايج | Egy Basketball',
           'بطولات منطقة السويس والإسماعيلية لكرة السلة 2026/2027: الجداول والنتايج والترتيب والفرق المشاركة.', [])
print('z-suez hub', 'written' if APPLY else 'dry')
