# -*- coding: utf-8 -*-
"""One page per WBLA 2026 club with its verified official name (FIBA), short code, country, city,
home venue and every common alternate spelling (AR/EN/FR/PT). Idempotent.
Usage: wbla_clubs_pages.py ROOT
"""
import sys, re, html, json, datetime, sqlite3, os

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
sys.argv = [sys.argv[0], ROOT]
src = open('/tmp/central/news_pages.py', encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E = html.escape
DATA = json.load(open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))
c = sqlite3.connect('/tmp/central/multi_v3.db')
HUB = 'wbla-2026.html'
today = datetime.date.today().isoformat()
TH = '<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th>'
TD = '<td style="padding:6px;border-bottom:1px solid #eee">%s</td>'


def group_of(tid):
    r = c.execute("""select g.name_ar from group_teams gt join groups g on g.id=gt.group_id
        join stages s on s.id=g.stage_id join tournaments t on t.id=s.tournament_id
        where gt.team_id=? and t.name_ar like '%WBLA%'""", (tid,)).fetchone()
    return r[0] if r else ''


def rows(cl):
    out = [('الاسم الرسمي (فيبا)', cl['en']), ('الاسم بالعربي', cl['ar_full']), ('الكود', cl['code']),
           ('البلد', '%s (%s)' % (cl['country_ar'], cl['country_en'])), ('المدينة', '%s (%s)' % (cl['city_ar'], cl['city_en']))]
    if cl.get('venue_ar'):
        out.append(('ملعب الفريق', cl['venue_ar']))
    g = group_of(cl['team_id'])
    if g:
        out.append(('المجموعة', g))
    return ''.join('<tr>' + TD % E(k) + TD % E(v) + '</tr>' for k, v in out)


for cl in DATA['clubs']:
    slug = 'wbla-club-%s.html' % cl['slug']
    U = 'https://egybasketball.com/p/' + slug
    T = '%s — WBLA 2026: الاسم الرسمي والمجموعة والمباريات' % cl['ar']
    H1 = '%s — %s' % (cl['ar'], cl['en'])
    D = ('%s (%s) فريق %s من %s في بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) بالقاهرة: '
         'الاسم الرسمي بالإنجليزي والعربي، الكود، المجموعة، وكل الأسماء اللي بيتكتب بيها.') % (
        cl['ar'], cl['en'], cl['country_ar'], cl['city_ar'])
    alt_all = '، '.join(cl['alt_en'] + cl['alt_ar'])
    body = ('<p>%s فريق %s بيلعب في بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) اللي بتستضيفها القاهرة من 11 إلى 20 ديسمبر 2026. '
            'الاسم الرسمي للفريق زي ما فيبا بتكتبه: <b dir="ltr">%s</b>، والكود المختصر <b dir="ltr">%s</b>.</p>' % (
                E(cl['ar_full']), E(cl['country_ar']), E(cl['en']), E(cl['code'])) +
            '<h2>بيانات الفريق</h2><table style="width:100%;border-collapse:collapse;margin:8px 0">'
            '<thead><tr>' + TH % 'البند' + TH % 'التفاصيل' + '</tr></thead><tbody>' + rows(cl) + '</tbody></table>' +
            '<h2>الأسماء اللي بتتكتب بيها الفريق</h2><p>%s</p>' % E(alt_all) +
            '<p style="background:#FFF4E8;border:1px solid #E2C4A0;border-radius:8px;padding:10px 12px;line-height:1.9">'
            'الأسماء الرسمية والبلد والمدينة مأخوذة من قائمة الفرق الرسمية على موقع فيبا وصفحات «Meet the Team» للبطولة (ديسمبر 2026). '
            'لو لقيت اسم تاني متداول للفريق في مصدر رسمي، بنضيفه هنا.</p>'
            '<h2>روابط</h2><p><a href="%s">صفحة البطولة المركزية: المواعيد والجدول والنتائج وترتيب المجموعات</a> — '
            '<a href="wbla-2026-ahly-women-basketball-schedule.html">جدول مباريات الأهلي</a></p>' % HUB +
            '<p class="dt">إعداد: الحسين محمود محمد</p>'
            '<p class="src">المصادر: <a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/teams" rel="noopener nofollow">قائمة فرق WBLA 2026 (فيبا)</a>، '
            '<a href="https://www.fiba.basketball/en/news/2026-wbla-meet-the-team-%s" rel="noopener nofollow">Meet the Team — %s (فيبا)</a>.</p>' % (
                cl['slug'] if cl['slug'] != 'al-ahly' else 'al-ahly-sc', E(cl['en'])))
    kw = '، '.join([cl['ar'], cl['en'], cl['code'], cl['country_ar'], cl['city_ar'], 'WBLA 2026', 'بطولة إفريقيا للأندية لكرة السلة سيدات'] + cl['alt_en'] + cl['alt_ar'])
    jl = json.dumps([
        {"@context": "https://schema.org", "@type": "SportsTeam", "name": cl['ar'],
         "alternateName": [cl['en']] + cl['alt_en'] + cl['alt_ar'], "sport": "Basketball",
         "url": U, "memberOf": {"@type": "SportsOrganization", "name": "FIBA Women's Basketball League Africa 2026"},
         "location": {"@type": "Place", "name": cl['city_ar'], "address": {"@type": "PostalAddress", "addressLocality": cl['city_en'], "addressCountry": cl['country_en']}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://egybasketball.com/index.html"},
            {"@type": "ListItem", "position": 2, "name": "WBLA 2026", "item": "https://egybasketball.com/p/" + HUB},
            {"@type": "ListItem", "position": 3, "name": cl['ar'], "item": U}]}], ensure_ascii=False)
    pg = mk(slug, T, D, '<div class="nw">%s</div>' % body, 'og-default.jpg', 1200, 630, kw, jl, today)
    crumbs = ('<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← '
              '<a href="https://egybasketball.com/p/%s">WBLA 2026</a> ← <span>%s</span></nav>' % (HUB, E(cl['ar'])))
    pg = pg.replace("<h1 class='post-title entry-title'>", crumbs + "<h1 class='post-title entry-title'>", 1)
    pg = re.sub(r"(<h1 class='post-title entry-title'>)(.*?)(</h1>)", lambda m: m.group(1) + E(H1) + m.group(3), pg, count=1, flags=re.S)
    pg = re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>', '', pg).replace('<!--seo-custom-->', '')
    pg = re.sub(r"<meta[^>]*(?:property=['\"]og:(?:title|description|type|url|locale)['\"]|name=['\"]twitter:(?:title|description)['\"]|name=['\"]description['\"])[^>]*>", '', pg)
    tag = ('<!--seo-custom--><link data-seo="1" rel="canonical" href="%s"><meta data-seo="1" name="description" content="%s">'
           '<meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:description" content="%s">'
           '<meta data-seo="1" property="og:type" content="article"><meta data-seo="1" property="og:url" content="%s">'
           '<meta data-seo="1" property="og:locale" content="ar_EG">'
           '<meta data-seo="1" name="twitter:title" content="%s"><meta data-seo="1" name="twitter:description" content="%s">') % (
        U, E(D, True), E(T, True), E(D, True), U, E(T, True), E(D, True))
    pg = pg.replace('</head>', tag + '</head>', 1)
    open(os.path.join(ROOT, 'p', slug), 'w', encoding='utf8').write(pg)
    print('page ok', slug, len(pg))
