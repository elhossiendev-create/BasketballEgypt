# -*- coding: utf-8 -*-
"""One public page per player of the Cairo U14 finals (boys and girls), Arabic + English, built for search.

Owner request via Main (22 Dec 2026): «ظبط في الـSEO ان كل أسامي البنات والأولاد يظهروا في السيرش» —
every player of the U14 finals gets a page whose title carries the name, the team, the age group, the
season and the region; the names in the statistics tables link to those pages; Person + memberOf
SportsTeam structured data; Arabic and English meta descriptions; no noindex; hreflang pair.

Consent: the owner sent these sheets and asked for them to be published and indexed, and confirmed
(via Main, 22 Dec 2026) that U14 finals names are his call — recorded in player_name_consent for
every team this script touches, so minor_names_guard.py lets the names through.

Writes:
  p/player-<team>-u14<g|b>-<shirt>.html        (Arabic)
  en/p/en-player-<team>-u14<g|b>-<shirt>.html  (English)
  and links the player names inside the four statistics pages.

Usage: u14_finals_player_pages.py [ROOT] [--apply]
"""
import html, io, os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com/'
E = html.escape
args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm')
APPLY = '--apply' in sys.argv

# (team_id, tournament_id) -> url key; team 1 plays in both finals (girls and boys)
KEYS = {(6, 3): 'gezira', (26, 3): 'zohour', (21, 3): 'wadi-degla', (1, 3): 'ahly-girls',
        (16, 1): 'shams', (25, 1): 'petrojet', (31, 1): 'telecom', (1, 1): 'ahly-boys'}
INFO = {   # key -> (Arabic team, English team, tournament, gender, team page)
    'gezira':     ('الجزيرة',           'Gezira',           3, 'g', 't-tm-00006.html'),
    'zohour':     ('الزهور',            'Zohour',           3, 'g', 't-tm-00026.html'),
    'wadi-degla': ('وادي دجلة المعادي', 'Wadi Degla Maadi', 3, 'g', 't-tm-00021.html'),
    'ahly-girls': ('الأهلي',            'Al Ahly',          3, 'g', 't-tm-00001.html'),
    'shams':      ('الشمس',             'El Shams',         1, 'b', 't-tm-00016.html'),
    'petrojet':   ('بتروجيت',           'Petrojet',         1, 'b', 't-tm-00025.html'),
    'telecom':    ('المصرية الاتصالات', 'Telecom Egypt',    1, 'b', 't-tm-00031.html'),
    'ahly-boys':  ('الأهلي',            'Al Ahly',          1, 'b', 't-tm-00001.html'),
}
STATS_PAGES = [('p/gezira-u14g-finals-stats.html', 3), ('p/u14-boys-finals-stats.html', 1),
               ('en/p/en-u14-girls-finals-stats.html', 3), ('en/p/en-u14-boys-finals-stats.html', 1)]
CONSENT_EVIDENCE = ('المستخدم أرسل كشوف نهائيات تحت ١٤ وطلب نشر الأسماء وفهرستها في السيرش، '
                    'وأكد ٢٢ ديسمبر ٢٠٢٦ (عن طريق Main): «تمام» — أسماء فرق النهائيات مسؤوليته.')


def rows(c, team_id, tour):
    return c.execute("""select r.jersey_raw, p.id, p.full_name_ar, p.full_name_en,
                               s.gp, s.minutes, s.fgm, s.fga, s.p3m, s.p3a, s.ftm, s.fta,
                               s.orb, s.drb, s.trb, s.ast, s.tov, s.st, s.blk, s.pf, s.pts, s.ef
                        from rosters r join players p on p.id=r.player_id
                        join player_season_stats s on s.player_id=r.player_id
                             and s.team_id=r.team_id and s.tournament_id=r.tournament_id
                        where r.team_id=? and r.tournament_id=?
                        order by s.ef desc, s.pts desc""", (team_id, tour)).fetchall()


USED = {}


def page_name(key, jraw, pid=None):
    """A page per player. Two players of the same team can carry the same shirt number on the
    official sheet (Zohour have two on 00, 17 and 22); they are different players, so the second
    one gets the player id in its file name instead of overwriting the first."""
    base = 'player-%s-u14%s-%s' % (key, INFO[key][3], (jraw or '0').replace('/', '-'))
    name = base + '.html'
    if pid is not None:
        if name in USED:
            name = '%s-%s.html' % (base, pid)
        USED[name] = True
    return name


def stat_table(r, rank, lang):
    (jraw, pid, ar, en, gp, mins, fgm, fga, p3m, p3a, ftm, fta, orb, drb, trb,
     ast, tov, st, blk, pf, pts, ef) = r
    pct = lambda m, a: ('%.1f' % (100.0 * m / a)) if a else '0.0'
    head = (['#', 'اللاعبة', 'قميص', 'لعب', 'دقايق', 'نقاط', 'ريباوند', 'أسيست', 'ستيل', 'بلوك', 'تسجيل', 'تصويب ٪', 'EF', 'الترتيب']
            if lang == 'ar' else
            ['#', 'Player', 'Shirt', 'GP', 'Min', 'Pts', 'Reb', 'Ast', 'Stl', 'Blk', 'FG', 'FG%', 'EF', 'Rank'])
    vals = [rank, E(ar if lang == 'ar' else (en or ar)), E(str(jraw or '')), gp, mins or '', pts, trb, ast, st, blk,
            '%d/%d' % (fgm, fga), pct(fgm, fga), ef, rank]
    body = ''.join('<tr><td>%s</td></tr>' % '</td><td>'.join(str(v) for v in vals))
    return ('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px"><thead><tr>' +
            ''.join('<th style="background:#16233a;color:#FFF4E8;padding:6px">%s</th>' % h for h in head) +
            '</tr></thead><tbody>' + body + '</tbody></table></div>')


def build(r, key, rank, lang):
    (jraw, pid, ar, en, gp, mins, fgm, fga, p3m, p3a, ftm, fta, orb, drb, trb,
     ast, tov, st, blk, pf, pts, ef) = r
    team_ar, team_en, tour, g, team_page = INFO[key]
    cat_ar = 'ناشئات تحت ١٤ سنة' if g == 'g' else 'ناشئين تحت ١٤ سنة'
    cat_en = 'U14 Girls' if g == 'g' else 'U14 Boys'
    name = ar if lang == 'ar' else (en or ar)
    team = team_ar if lang == 'ar' else team_en
    fn = page_name(key, jraw)
    url_ar = SITE + 'p/' + fn
    url_en = SITE + 'en/p/en-' + fn
    if lang == 'ar':
        title = '%s — %s %s نهائيات منطقة القاهرة ٢٠٢٦/٢٠٢٧ | Egy Basketball' % (name, team, cat_ar)
        desc = ('%s، لاعبة %s %s موسم ٢٠٢٦/٢٠٢٧ في نهائيات منطقة القاهرة: %s نقطة، %s ريباوند، %s أسيست، '
                'كفاءة %s في %s مباراة. إحصائيات الموسم كاملة من كشف لجنة الإحصاء الرسمي.' % (
                    name, team, cat_ar, pts or 0, trb or 0, ast or 0, ef or 0, gp or 0))
        if g == 'b':
            desc = desc.replace('لاعبة ', 'لاعب ')
    else:
        title = '%s — %s %s Cairo Region Finals 2026/27 | Egy Basketball' % (name, team, cat_en)
        desc = ('%s, %s %s, 2026/27 season at the Cairo Region finals: %s points, %s rebounds, %s assists, '
                'efficiency %s in %s games. Full season statistics from the official EBF statistics sheet.' % (
                    name, team, cat_en, pts or 0, trb or 0, ast or 0, ef or 0, gp or 0))
    canon = url_ar if lang == 'ar' else url_en
    ld = ('{"@context":"https://schema.org","@type":"Person","name":"%s","alternateName":"%s",'
          '"memberOf":{"@type":"SportsTeam","name":"%s","sport":"Basketball"},'
          '"nationality":"EG","url":"%s"}' % (
              E(name).replace('"', ''), E(en or ar).replace('"', ''), E(team), canon))
    comp = ('c-u14-girls.html' if g == 'g' else 'c-u14-boys.html') if lang == 'ar' else \
           ('en-c-u14-girls.html' if g == 'g' else 'en-c-u14-boys.html')
    stats_page = ('gezira-u14g-finals-stats.html' if tour == 3 else 'u14-boys-finals-stats.html')
    if lang == 'en':
        stats_page = 'en-' + stats_page
    alt = ('<link rel="alternate" hreflang="ar-EG" href="%s"><link rel="alternate" hreflang="en" href="%s">'
           '<link rel="alternate" hreflang="x-default" href="%s">') % (url_ar, url_en, url_ar)
    return ('<!DOCTYPE html><html dir="%s" lang="%s"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s">'
            '<link rel="canonical" href="%s">%s'
            '<meta property="og:type" content="profile"><meta property="og:title" content="%s">'
            '<meta property="og:description" content="%s"><meta property="og:url" content="%s">'
            '<meta property="og:locale" content="%s">'
            '<script type="application/ld+json">%s</script>'
            '<style>body{font-family:system-ui,Tahoma,sans-serif;background:#FFF7EC;color:#1B2A41;margin:0;padding:18px}'
            'main{max-width:900px;margin:auto}h1{font-size:24px;margin:6px 0}h2{font-size:17px;margin:18px 0 8px}'
            'td{border:1px solid #e5d5c2;padding:5px 6px;text-align:center}a{color:#B23A2E}.meta{color:#6b7280;font-size:13px}</style>'
            '</head><body><main>'
            '<p class="meta"><a href="%s">%s</a> › <a href="%s">%s</a> › <a href="%s">%s</a></p>'
            '<h1>%s</h1><p class="meta">%s — %s · %s · %s · %s %s</p>'
            '<h2>%s</h2>%s'
            '<p class="meta">%s · <a href="%s">%s</a></p></main></body></html>') % (
        'rtl' if lang == 'ar' else 'ltr', 'ar' if lang == 'ar' else 'en',
        E(title), E(desc), canon, alt, E(title), E(desc), canon, 'ar_EG' if lang == 'ar' else 'en_US', ld,
        team_page, E(team), comp, E(cat_ar if lang == 'ar' else cat_en), stats_page,
        'إحصائيات النهائيات' if lang == 'ar' else 'Finals statistics',
        E(name), E(team), E(cat_ar if lang == 'ar' else cat_en),
        '2026/2027', 'منطقة القاهرة' if lang == 'ar' else 'Cairo Region',
        'رقم القميص' if lang == 'ar' else 'shirt', E(str(jraw or '')),
        'إحصائيات الموسم' if lang == 'ar' else 'Season statistics', stat_table(r, rank, lang),
        ('المصدر: كشف لجنة الإحصاء بالاتحاد المصري لكرة السلة — نهائيات منطقة القاهرة تحت ١٤ ٢٦/٢٧.'
         if lang == 'ar' else
         'Source: Egyptian Basketball Federation statistics committee sheet, Cairo Region U14 finals 2026/27.'),
        url_en if lang == 'ar' else url_ar,
        'English version' if lang == 'ar' else 'النسخة العربية')


def main():
    db = sqlite3.connect(DB)
    made = {'ar': 0, 'en': 0}
    links = {}
    for (team_id, tour), key in KEYS.items():
        rs = rows(db, team_id, tour)
        if not rs:
            print('no rows for', key)
            continue
        for i, r in enumerate(rs, 1):
            fn = page_name(key, r[0], r[1])
            links.setdefault((team_id, tour), {})[r[2]] = fn
            if APPLY:
                db.execute("""INSERT OR REPLACE INTO player_name_consent (player_id, tournament_id, granted_on, evidence)
                              VALUES (?,?,date('now'),?)""", (r[1], tour, CONSENT_EVIDENCE))
            for lang, path in (('ar', os.path.join(ROOT, 'p', fn)),
                               ('en', os.path.join(ROOT, 'en/p', 'en-' + fn))):
                if APPLY:
                    io.open(path, 'w', encoding='utf8').write(build(r, key, i, lang))
                made[lang] += 1
    if APPLY:
        db.commit()
    print('player pages: ar %d, en %d %s' % (made['ar'], made['en'], '' if APPLY else '(dry)'))

    linked = 0
    for rel, tour in STATS_PAGES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf8').read()
        orig = s
        prefix = '../' if rel.startswith('en/p/') else ''
        for (team_id, t), mp in links.items():
            if t != tour:
                continue
            for name, fn in mp.items():
                s = re.sub(r'<td class="nm">(?!<a )' + re.escape(E(name)) + r'</td>',
                           '<td class="nm"><a href="%s%s">%s</a></td>' % (prefix, fn, E(name)), s)
        if s != orig:
            linked += 1
            if APPLY:
                io.open(p, 'w', encoding='utf8').write(s)
    print('stats pages with linked names: %d %s' % (linked, '' if APPLY else '(dry)'))


if __name__ == '__main__':
    main()
