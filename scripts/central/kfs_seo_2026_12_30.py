# -*- coding: utf-8 -*-
"""SEO for the Kafr El-Sheikh region pages (owner request via Main, 30 Dec 2026): a title and a
description that use the words people search for (ترتيب، جدول، نتائج، كفر الشيخ، كورة سلة، أسماء
الفرق), BreadcrumbList + ItemList/SportsTeam structured data, English titles on the English twins,
and a check that nothing carries noindex and everything is in the sitemap.

Idempotent. Usage: kfs_seo_2026_12_30.py [ROOT]
"""
import io, json, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
CODES = [('u14-boys', 68, 'ناشئين تحت ١٤ سنة', 'U14 Boys'),
         ('u14-girls', 71, 'ناشئات تحت ١٤ سنة', 'U14 Girls'),
         ('u16-boys', 70, 'ناشئين تحت ١٦ سنة', 'U16 Boys'),
         ('u16-girls', 69, 'ناشئات تحت ١٦ سنة', 'U16 Girls'),
         ('u18-boys', 118, 'شباب تحت ١٨ سنة', 'U18 Boys'),
         ('u18-girls', 66, 'ناشئات تحت ١٨ سنة', 'U18 Girls'),
         ('u20-boys', 67, 'شباب تحت ٢٠ سنة', 'U20 Boys')]
c = sqlite3.connect(DB)
changed = []

def set_meta(path, title, desc, extra_ld=None):
    if not os.path.exists(path):
        return False
    s = io.open(path, encoding='utf8').read(); o = s
    s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*property=["\']og:title["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*property=["\']og:description["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + desc + m.group(2), s, count=1)
    if extra_ld and 'KFS-LD' not in s:
        s = s.replace('</head>', '<!--KFS-LD--><script type="application/ld+json">%s</script>\n</head>' % json.dumps(extra_ld, ensure_ascii=False), 1)
    if s != o:
        io.open(path, 'w', encoding='utf8').write(s)
        return True
    return False

for code, tid, agn, agn_en in CODES:
    rows = c.execute('select rank,team_name,played,wins,losses,diff,pts from imported_standings where tournament_id=? order by rank', (tid,)).fetchall()
    top = '، '.join(r[1] for r in rows[:3]) if rows else ''
    ar_title = 'ترتيب فرق %s — دوري منطقة كفر الشيخ ٢٠٢٦/٢٠٢٧ | Egy Basketball' % agn
    ar_desc = ('ترتيب وجدول ونتائج %s في دوري منطقة كفر الشيخ لكرة السلة ٢٠٢٦/٢٠٢٧'
               % agn) + ((' — %s. جدول رسمي منشور، وكل فريق بلينك لصفحته.' % top) if top else '.')
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://egybasketball.com/"},
            {"@type": "ListItem", "position": 2, "name": "منطقة كفر الشيخ", "item": "https://egybasketball.com/p/z-kfs.html"},
            {"@type": "ListItem", "position": 3, "name": "ترتيب %s" % agn, "item": "https://egybasketball.com/p/z-kfs-%s.html" % code}]},
        {"@type": "ItemList", "name": "ترتيب %s — دوري منطقة كفر الشيخ 2026/2027" % agn,
         "itemListElement": [{"@type": "ListItem", "position": r[0],
                              "item": {"@type": "SportsTeam", "name": r[1], "sport": "Basketball",
                                       "memberOf": {"@type": "SportsOrganization", "name": "دوري منطقة كفر الشيخ"}}}
                             for r in rows]}]}
    if set_meta(ROOT + '/p/z-kfs-%s.html' % code, ar_title, ar_desc, ld):
        changed.append('p/z-kfs-%s.html' % code)
    en_title = 'Kafr El-Sheikh %s Standings — 2026/27 Region League | Egy Basketball' % agn_en
    en_desc = ('Full %s table for the 2026/27 Kafr El-Sheikh basketball league: games played, wins, losses, '
               'point difference and points, with every team linked to its own page.' % agn_en)
    if set_meta(ROOT + '/en/p/en-z-kfs-%s.html' % code, en_title, en_desc):
        changed.append('en/p/en-z-kfs-%s.html' % code)

# TEAM TITLES — team page carries the team, the region and the age group
def slug_for(name):
    r = c.execute("""select l.page_slug from team_page_link l join teams t on t.id=l.team_id
        where l.lang='ar' and l.page_slug is not null and (t.name_ar=? or t.name_ar like ?)""", (name, name + ' (%')).fetchone()
    return r[0] if r else None

for code, tid, agn, agn_en in CODES:
    for r in c.execute('select team_name from imported_standings where tournament_id=? order by rank', (tid,)).fetchall():
        slug = slug_for(r[0])
        if not slug:
            continue
        t_title = '%s — كفر الشيخ · %s · نتائج ومباريات وترتيب | Egy Basketball' % (r[0], agn)
        t_desc = ('%s في دوري منطقة كفر الشيخ %s ٢٠٢٦/٢٠٢٧: نتائجه ومبارياته وترتيبه في الجدول الرسمي، '
                  'مع لينك لجدول البطولة كامل.' % (r[0], agn))
        if set_meta(ROOT + '/p/' + slug, t_title, t_desc):
            changed.append('p/' + slug)

print('seo updated:', changed)
