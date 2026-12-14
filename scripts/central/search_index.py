# Build the client-side search index used by 404.html (and any page that wants it).
# Usage: search_index.py [ROOT]
# Writes <ROOT>/data/search-index.json : [[title, path], ...] for the Arabic canonical pages,
# skipping individual match pages (they are reachable from their team/competition pages) and
# any page carrying noindex.
import os, re, sys, json, html

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else '/tmp/gm'
OUT = os.path.join(ROOT, 'data', 'search-index.json')
TITLE = re.compile(r'<title>(.*?)</title>', re.I | re.S)
NOINDEX = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', re.I)
SKIP_PREFIX = ('m-', 'news-match-', 'news-preview-', 'en-v-', 'v-')
# entity pages worth searching; anything else is still indexed unless it is a match page
entries = []
for name in sorted(os.listdir(os.path.join(ROOT, 'p'))):
    if not name.endswith('.html'):
        continue
    if name.startswith(SKIP_PREFIX):
        continue
    fs = os.path.join(ROOT, 'p', name)
    try:
        txt = open(fs, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if NOINDEX.search(txt):
        continue
    m = TITLE.search(txt)
    if not m:
        continue
    title = html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip()
    title = re.sub(r'\s*\|\s*Egy Basketball\s*$', '', title)
    if not title:
        continue
    entries.append([title, '/p/' + name])

# a few English entry points so a search from an English page still finds something
for name, label in (('en-results.html', 'English: results'), ('en-matches.html', 'English: matches'),
                    ('en-clubs.html', 'English: clubs'), ('en-standings.html', 'English: standings'),
                    ('en-wbla-2026.html', 'English: WBLA 2026')):
    if os.path.exists(os.path.join(ROOT, 'en', 'p', name)):
        entries.append([label, '/en/p/' + name])

entries.sort(key=lambda e: e[0])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(entries, f, ensure_ascii=False, separators=(',', ':'))
print('search index entries', len(entries), 'bytes', os.path.getsize(OUT))
