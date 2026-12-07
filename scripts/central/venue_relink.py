# -*- coding: utf-8 -*-
"""Relink the venue rows on p/match-venues.html to the right venue page.

The page used to carry links assigned by position, so 171 of 194 rows pointed at a
different venue's page. This maps each row to a venue id by its own name (and by the
venue_alias table when the DB has one), links only when a page p/v-<id>.html exists,
and drops the link (keeps the plain name) when it cannot be matched.
Usage: venue_relink.py [--check]
"""
import os, re, sys, sqlite3, html

ROOT = '/tmp/gm'
PAGE = os.path.join(ROOT, 'p/match-venues.html')
DB = os.environ.get('CENTRAL_DB', '/tmp/central/multi_v3.db')
CHECK = '--check' in sys.argv


def norm(s):
    s = str(s or '').strip()
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)          # harakat + tatweel
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    s = s.replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'\s+', ' ', s)
    return s


db = sqlite3.connect(DB)
by_name = {}
for vid, name in db.execute('select id, name_ar from venues'):
    if os.path.exists(os.path.join(ROOT, 'p/v-%d.html' % vid)):
        by_name.setdefault(norm(name), vid)
has_alias = db.execute("select name from sqlite_master where type='table' and name='venue_alias'").fetchone()
if has_alias:
    cols = [r[1] for r in db.execute('pragma table_info(venue_alias)')]
    if 'alias' in cols and 'venue_id' in cols:
        for alias, vid in db.execute('select alias, venue_id from venue_alias'):
            if vid is not None and os.path.exists(os.path.join(ROOT, 'p/v-%d.html' % vid)):
                by_name.setdefault(norm(alias), vid)

s = open(PAGE, encoding='utf8').read()
rows = re.findall(r'(data-n="([^"]+)"[\s\S]{0,400}?<td>)<a href="v-(\d+)\.html"([^>]*)>([^<]*)</a>', s)
print('rows with links:', len(rows), '| alias table:', bool(has_alias))

fixed = dropped = kept = 0
out = s
for whole, name, cur, attrs, text in rows:
    want = by_name.get(norm(name))
    if want is None:
        key = norm(name)
        cand = [v for k, v in by_name.items() if k and (k in key or key in k) and len(k) > 5]
        want = cand[0] if len(set(cand)) == 1 else None
    if want is None:
        # no confident match -> no link at all
        out = out.replace('%s<a href="v-%s.html"%s>%s</a>' % (whole, cur, attrs, text), whole + text, 1)
        dropped += 1
    elif str(want) == cur:
        kept += 1
    else:
        out = out.replace('%s<a href="v-%s.html"%s>%s</a>' % (whole, cur, attrs, text),
                          '%s<a href="v-%d.html"%s>%s</a>' % (whole, want, attrs, text), 1)
        fixed += 1
print('relinked:', fixed, '| unlinked (no match):', dropped, '| already right:', kept)
if not CHECK:
    open(PAGE, 'w', encoding='utf8').write(out)
    print('written', PAGE)
