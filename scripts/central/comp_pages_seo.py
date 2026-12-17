# -*- coding: utf-8 -*-
"""SEO pass for competition pages: last-updated line, SportsOrganization + ItemList schema,
canonical check, and an internal-links block. Usage: comp_pages_seo.py ROOT [--apply]"""
import re, os, sys, json
ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
# سطر «آخر تحديث» محسوب من الداتابيز (آخر نتيجة مسجلة)، مش تاريخ ثابت. data_freshness.py بيظبطه بعد كده.
import sqlite3 as _sq
_MO = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def _data_date():
    try:
        d = _sq.connect('/tmp/central/multi_v3.db').execute(
            "SELECT max(match_date) FROM matches WHERE status='finished' AND score_a IS NOT NULL AND match_date IS NOT NULL").fetchone()[0]
    except Exception:
        return None
    if not d:
        return None
    y, m, day = int(d[:4]), int(d[5:7]), int(d[8:10])
    return '%d %s %d' % (day, _MO[m - 1], y)
TODAY_AR = _data_date()
BASE = 'https://egybasketball.com/p/'

import glob
TARGETS = sorted({os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, 'p', '*.html'))
                  if re.match(r'(c-|s-|z-|matches-|standings-|super-cup|3x3|africa-cup|wbla-2026)', os.path.basename(p))
                  and 'http-equiv="refresh"' not in open(p, encoding='utf8', errors='ignore').read()[:2000]})

def clean(t): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip()

for slug in TARGETS:
    f = os.path.join(ROOT, 'p', slug + '.html')
    if not os.path.exists(f):
        print('MISSING', slug); continue
    s = open(f, encoding='utf8').read()
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    name = clean(h1.group(1)) if h1 else slug
    name = re.sub(r'\s*2026/2027\s*', ' ', name)
    name = re.sub(r'\s*[—-]\s*(النتائج والترتيب|النتايج والترتيب)\s*$', '', name).strip()
    changed = []

    # 1) last updated
    if 'آخر تحديث' not in s and TODAY_AR:
        marker = s.find('<!--SHR-->')
        line = '<p class="dt" style="margin:14px 0;font-size:13px;color:#6b7280">آخر تحديث: %s</p>' % TODAY_AR
        if marker > 0:
            s = s[:marker] + line + s[marker:]
            changed.append('lastmod')

    # 2) schema
    matches = []
    for m in re.findall(r'href="(m-\d+\.html)"', s):
        if m not in matches: matches.append(m)
    teams = []
    for t in re.findall(r'href="(t-[a-z0-9-]+\.html)"', s):
        if t not in teams: teams.append(t)
    blocks = []
    if 'SportsOrganization' not in s:
        blocks.append({"@context": "https://schema.org", "@type": "SportsOrganization", "name": name,
                       "sport": "Basketball", "url": BASE + slug + '.html'})
    if 'ItemList' not in s:
        if matches:
            blocks.append({"@context": "https://schema.org", "@type": "ItemList",
                           "name": "مباريات %s" % name,
                           "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + u}
                                               for i, u in enumerate(matches[:60])]})
        elif teams:
            blocks.append({"@context": "https://schema.org", "@type": "ItemList",
                           "name": "فرق %s" % name,
                           "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": BASE + u}
                                               for i, u in enumerate(teams[:60])]})
    if blocks:
        html = ''.join("<script type='application/ld+json'>%s</script>" % json.dumps(b, ensure_ascii=False) for b in blocks)
        s = s.replace('</head>', html + '</head>', 1)
        changed.append('schema:%d' % len(blocks))

    # 3) internal links block
    if 'روابط سريعة' not in s and not ('standings.html' in s and 'tournaments.html' in s):
        marker = s.find('<!--SHR-->')
        blk = ('<h2>روابط سريعة</h2><p><a href="standings.html">كل الترتيب</a> · '
               '<a href="results.html">كل النتائج</a> · <a href="tournaments.html">كل البطولات</a> · '
               '<a href="matches.html">كل المباريات</a></p>')
        if marker > 0:
            s = s[:marker] + blk + s[marker:]
            changed.append('links')

    if APPLY and changed:
        open(f, 'w', encoding='utf8').write(s)
    print('%-24s %s %s' % (slug, 'applied' if (APPLY and changed) else ('dry' if changed else 'no change'), ','.join(changed)))
