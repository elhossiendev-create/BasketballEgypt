# -*- coding: utf-8 -*-
"""Make every match page carry the short title stored in seo_pages (owner via Main 2026-12-14:
the database is the source; a page whose title differs gets the short one).

Syncs <title>, og:title and twitter:title to seo_pages.seo_title for p/m-<id>.html. Descriptions are
left alone. Idempotent. Usage: sync_match_titles.py ROOT [--apply]
"""
import glob, html, os, re, sqlite3, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
APPLY = '--apply' in sys.argv
db = sqlite3.connect('/tmp/central/multi_v3.db')
seo = {r[0]: (r[1] or '').strip() for r in db.execute("select page_key,seo_title from seo_pages where page_key like 'm-%'")}
TITLE = re.compile(r'<title>(.*?)</title>', re.S)
OG = re.compile(r'(<meta[^>]*property="og:title"[^>]*content=")([^"]*)(")')
TW = re.compile(r'(<meta[^>]*name="twitter:title"[^>]*content=")([^"]*)(")')

changed = 0
samples = []
for f in sorted(glob.glob(os.path.join(ROOT, 'p', 'm-*.html'))):
    key = 'm-' + re.search(r'm-(\d+)\.html', f).group(1)
    want = seo.get(key)
    if not want:
        continue
    s = open(f, encoding='utf8').read()
    m = TITLE.search(s)
    if not m or m.group(1).strip() == want:
        continue
    old = m.group(1).strip()
    esc = html.escape(want, quote=True)
    s2 = TITLE.sub(lambda _: '<title>%s</title>' % html.escape(want, quote=False), s, count=1)
    s2 = OG.sub(lambda x: x.group(1) + esc + x.group(3), s2, count=1)
    s2 = TW.sub(lambda x: x.group(1) + esc + x.group(3), s2, count=1)
    if len(samples) < 3:
        samples.append((os.path.basename(f), old, want))
    changed += 1
    if APPLY:
        open(f, 'w', encoding='utf8').write(s2)

for page, old, new in samples:
    print('BEFORE %s: %s' % (page, old))
    print('AFTER  %s: %s' % (page, new))
print('%s: %d match page titles %s' % ('applied' if APPLY else 'would change', changed, 'changed' if APPLY else 'to change'))
