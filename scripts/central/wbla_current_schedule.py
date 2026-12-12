"""Keep the dedicated Ahly fixture lists and unlisted fixture URLs in sync with WBLA matches."""
import re, sqlite3, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm')
with sqlite3.connect('/tmp/central/multi_v3.db') as db:
    hidden = db.execute("select id from matches where tournament_id=115 and status='cancelled'").fetchall()
for (mid,) in hidden:
    for lang, prefix in (('ar', 'p'), ('en', 'en/p')):
        target = 'wbla-2026-matches.html'
        label = 'جدول مباريات البطولة' if lang == 'ar' else 'Tournament schedule'
        f = root / prefix / f'wbla-match-{mid}.html'
        f.write_text(f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0;url={target}"><title>{label}</title><p><a href="{target}">{label}</a></p></html>\n')
    for fn in ('sitemap-pages.xml', 'sitemap-matches.xml'):
        f = root / fn
        s = f.read_text()
        pat = rf'<url><loc>https://egybasketball\.com/(?:en/)?p/wbla-match-{mid}\.html</loc>(?:(?!</url>).)*</url>'
        n = re.sub(pat, '', s, flags=re.S)
        if s != n:
            f.write_text(n)
if (4879,) in hidden:
    for rel, marker in (
            ('p/wbla-2026-ahly-women-basketball-schedule.html', r'href="wbla-match-4879\.html"'),
            ('en/p/en-wbla-2026-ahly-women-basketball-schedule.html', r'BRAVEHEARTS Basketball Club \(Malawi\)')):
        f = root / rel
        h = f.read_text()
        h = re.sub(r'<tr\b[^>]*>(?:(?!</tr>).)*'+marker+r'(?:(?!</tr>).)*</tr>', '', h, count=1, flags=re.S)
        h = h.replace('Their three group fixtures are listed below.', 'Their currently listed group fixtures are below.')
        f.write_text(h)
