# -*- coding: utf-8 -*-
"""Standalone pages for merged tournaments, one region batch at a time.
Usage: merged_tournament_batches.py [ROOT] [region-slug ...]   (no slug = every configured batch; idempotent)
Builds each tournament page, links it from the region page, keeps sitemap-pages.xml in step.
"""
import os, re, sys, subprocess, sqlite3
from datetime import date

ROOT = '/tmp/gm'
args = sys.argv[1:]
if args and args[0].startswith('/'):
    ROOT = args[0].rstrip('/'); args = args[1:]
R = ROOT + '/'
S = ROOT + '/scripts/central/'

# slug -> (region name, region page, tournament ids)
BATCHES = {
    'alex': ('الإسكندرية', 'z-alexandria.html', [8, 4, 6, 2, 10, 12, 14, 16]),
    'giza': ('الجيزة', 'z-giza.html', [34, 26, 30, 22, 42, 38, 46, 50]),
    'sharqia': ('الشرقية', 'z-sharqia.html', [35, 31, 27, 23, 39, 43, 47]),
    'dk': ('الدقهلية ودمياط', 'z-dakahlia.html', [94, 92, 93, 91, 96, 97, 98, 95]),
    'cup': ('كأس مصر', None, [83, 82, 84, 86, 85]),
}
SLUGS = {'الإسكندرية': 'alex', 'القاهرة': 'cairo', 'الجيزة': 'giza', 'الدقهلية ودمياط': 'dk',
         'الغربية': 'gharbia', 'الشرقية': 'sharqia', 'البحيرة': 'beheira', 'كفر الشيخ': 'kfs',
         'بورسعيد': 'portsaid', 'أسيوط': 'assiut'}

db = sqlite3.connect('/tmp/central/multi_v3.db')
wanted = args or list(BATCHES)
for slug in wanted:
    region, rpage, tids = BATCHES[slug]
    env = dict(os.environ)
    if slug == 'dk': env['MTP_PAGE_PREFIX'] = 'z-dk-%s.html'
    if slug == 'cup': env['MTP_PAGE_PREFIX'] = 'c-cup-%s.html'
    subprocess.run(['python3', S + 'merged_tournament_page.py', ROOT] + [str(x) for x in tids], check=True, env=env)
    pages, seen = [], {}
    for tid in tids:
        r = db.execute("""select a.code,t.name_ar from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?""", (tid,)).fetchone()
        if not r: continue
        code, name = r
        fname = ('z-dk-%s.html' % code) if slug == 'dk' else (('c-cup-%s.html' % code) if slug == 'cup' else 'c-%s-%s.html' % (slug, code))
        if code in seen:                       # two tournaments share a code in this region
            fname = 'c-%s-%s-%d.html' % (slug, code, tid)
        seen[code] = tid
        pages.append((fname, name, tid))
    # rename any page the generator wrote under the plain name that collides
    for fname, name, tid in pages:
        plain = 'c-%s-%s.html' % (slug, re.search(r'-([a-z0-9-]+)$', fname[:-5]).group(1))
        if fname != plain and os.path.exists(R + 'p/' + plain):
            src = R + 'p/' + plain
            s = open(src, encoding='utf8').read()
            if name not in s:      # the plain file belongs to the other tournament; leave it alone
                continue
            s = s.replace(plain, fname)
            open(R + 'p/' + fname, 'w', encoding='utf8').write(s)
    # no dead team links: any target page that is not on disk becomes plain text
    for fname, name, tid in pages:
        fp = R + 'p/' + fname
        if not os.path.exists(fp): continue
        h = open(fp, encoding='utf8').read()
        def fix(m):
            slug, txt = m.group(1), m.group(2)
            return m.group(0) if os.path.exists(R + 'p/' + slug) else txt
        h2 = re.sub(r'<a class="tl" href="([a-z0-9-]+\.html)">([^<]*)</a>', fix, h)
        if h2 != h:
            open(fp, 'w', encoding='utf8').write(h2)
    # region page block
    p = R + 'p/' + rpage if rpage else None
    if p and os.path.exists(p):
        s = open(p, encoding='utf8').read()
        mk = '<!--MERGED-%s-->' % slug
        blk = mk + '<h2>صفحات البطولات الكاملة</h2><p>كل مراحل البطولة ونتائجها وترتيب كل مجموعة في صفحة واحدة:</p><ul style="line-height:2;font-size:15px">'
        for fname, name, tid in pages:
            blk += '<li><a class="tl" href="%s">%s — كل المراحل والنتائج والترتيب</a></li>' % (fname, name)
        blk += '</ul><!--/MERGED-%s-->' % slug
        s = re.sub(re.escape(mk) + r'.*?<!--/MERGED-%s-->' % slug, '', s, flags=re.S)
        m = re.search(r'(<h2>الترتيب</h2>)', s)
        s = s[:m.start()] + blk + s[m.start():] if m else s.replace('</div></div></div>', blk + '</div></div></div>', 1)
        open(p, 'w', encoding='utf8').write(s)
    # sitemap
    sp = R + 'sitemap-pages.xml'
    x = open(sp, encoding='utf8').read(); today = date.today().isoformat(); added = 0
    for fname, name, tid in pages:
        loc = 'https://egybasketball.com/p/' + fname
        if loc in x: continue
        x = x.replace('</urlset>', '<url><loc>%s</loc><lastmod>%s</lastmod></url>\n</urlset>' % (loc, today), 1)
        added += 1
    open(sp, 'w', encoding='utf8').write(x)
    print('batch %s: %d pages, sitemap +%d' % (slug, len(pages), added))
