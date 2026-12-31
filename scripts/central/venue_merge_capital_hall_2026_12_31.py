# -*- coding: utf-8 -*-
"""One record for «صالة جامعة العاصمة» (venue 166) — the hall that used to be «صالة نادي جامعة حلوان السابقة» (venue 194).

Owner via Main, 31 Dec 2026: merge the two records into one on the current name, move every match and
link to it, and keep the old links working.

What it does (idempotent):
  • every match on venue 194 moves to 166;
  • the old name becomes an alias of 166 (place 209), so a source that still says «حلوان السابقة»
    resolves to the same hall page;
  • venue 194 and its duplicate place 260 are removed (place 260 has no club listing);
  • p/v-260.html and en/p/en-v-260.html become redirects to the current venue page, so no old link 404s.

Usage: venue_merge_capital_hall_2026_12_31.py [ROOT] [--apply]
"""
import io, os, sqlite3, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
KEEP, DROP = 166, 194
KEEP_PLACE, DROP_PLACE = 209, 260
OLD_NAME = 'صالة نادي جامعة حلوان السابقة'

c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
keep = c.execute('select id,name_ar from venues where id=?', (KEEP,)).fetchone()
drop = c.execute('select id,name_ar from venues where id=?', (DROP,)).fetchone()
moved = c.execute('select count(*) from matches where venue_id=?', (DROP,)).fetchone()[0]
print('keep:', dict(keep) if keep else None, '| drop:', dict(drop) if drop else None, '| matches on %d: %d' % (DROP, moved))

REDIRECT = """<!DOCTYPE html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>
<title>صالة جامعة العاصمة — دليل الملاعب</title>
<link rel='canonical' href='https://egybasketball.com/p/v-%d.html'>
<meta http-equiv='refresh' content='0; url=v-%d.html'>
<meta name='robots' content='noindex'>
</head><body style="font-family:system-ui;direction:rtl;text-align:center;padding:40px">
<p>الصالة دي بقت بصفحة واحدة على الموقع:</p>
<p><a href="v-%d.html">صالة جامعة العاصمة</a></p>
<script>location.replace('v-%d.html');</script>
</body></html>"""
REDIRECT_EN = """<!DOCTYPE html><html dir='ltr' lang='en'><head><meta charset='utf-8'>
<title>Capital University Hall — venue directory</title>
<link rel='canonical' href='https://egybasketball.com/en/p/en-v-%d.html'>
<meta http-equiv='refresh' content='0; url=en-v-%d.html'>
<meta name='robots' content='noindex'>
</head><body style="font-family:system-ui;text-align:center;padding:40px">
<p>This venue now has a single page:</p>
<p><a href="en-v-%d.html">Capital University Hall</a></p>
<script>location.replace('en-v-%d.html');</script>
</body></html>"""

if APPLY:
    if moved:
        c.execute('update matches set venue_id=? where venue_id=?', (KEEP, DROP))
    # the old name keeps working, pointing at the hall's current page
    row = c.execute('select id from venue_alias where alias=? and venue_id=?', (OLD_NAME, KEEP)).fetchone()
    if row:
        c.execute('update venue_alias set place_id=? where id=?', (KEEP_PLACE, row['id']))
    elif c.execute('select 1 from venue_alias where alias=?', (OLD_NAME,)).fetchone():
        c.execute('update venue_alias set venue_id=?, place_id=? where alias=?', (KEEP, KEEP_PLACE, OLD_NAME))
    else:
        c.execute('insert into venue_alias(alias,place_id,venue_id,source) values(?,?,?,?)',
                  (OLD_NAME, KEEP_PLACE, KEEP, 'merge 2026-12-31'))
    c.execute('delete from venue_alias where venue_id=?', (DROP,))
    if c.execute('select 1 from club_venues where place_id=?', (DROP_PLACE,)).fetchone() is None:
        c.execute('delete from venue_places where id=?', (DROP_PLACE,))
    c.execute('delete from venues where id=?', (DROP,))
    c.commit()
    # old venue pages become redirects (the generator only writes pages for places that still exist)
    for path, body in ((os.path.join(ROOT, 'p', 'v-%d.html' % DROP_PLACE), REDIRECT % ((KEEP_PLACE,) * 4)),
                       (os.path.join(ROOT, 'en', 'p', 'en-v-%d.html' % DROP_PLACE), REDIRECT_EN % ((KEEP_PLACE,) * 4))):
        io.open(path, 'w', encoding='utf8').write(body)
        print('redirect written:', path)
print('done |', 'applied' if APPLY else 'dry run')
