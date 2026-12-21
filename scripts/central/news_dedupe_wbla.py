# -*- coding: utf-8 -*-
"""One original per WBLA match report; the copies stay online but point at it.

Owner's decision via Main, 21 Dec 2026: no deletion. Each match keeps a single original page
(canonical on itself) and the duplicate reports keep their URL and content but carry a canonical
to the original, so only one of them is indexed. The pages that showed a wrong publication date
(2026-12-08, five days before the match) are corrected to the match date.

Day round-ups that cover several matches (the 13 December day-three page and the 13-14 December
results page) are not copies of one match and are left as their own pages.

Idempotent: canonical and dates are rewritten in place, nothing else is touched.

Usage: news_dedupe_wbla.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'

# match report groups: original -> copies
GROUPS = {
    # Al Ahly 85-68 FBA, 13 December 2026 20:00 (match 4873)
    'p/news-wbla-ahly-fba-result-2026-12-13.html': [
        'p/news-wbla-ahly-fba-video-2026-12-14.html',
    ],
    # Ferroviario Maputo 89-86 KPA, 13 December 2026 17:30 (match 4872)
    'p/news-wbla-cfm-kpa-2026-12-13.html': [
        'p/news-news-wbla-cfm-kpa-2026-12-13.html',
        'p/news-wbla-cfm-kpa-result-2026-12-13.html',
    ],
    'en/p/en-news-wbla-cfm-kpa-2026-12-13.html': [
        'en/p/news-news-wbla-cfm-kpa-2026-12-13.html',
    ],
}

# pages whose structured-data publication date was five days before the match
DATES = {
    'p/news-wbla-ahly-fba-result-2026-12-13.html': '2026-12-13T22:30:00+02:00',
    'en/p/en-news-wbla-ahly-fba-2026-12-13.html': '2026-12-13T22:30:00+02:00',
    'p/news-wbla-cfm-kpa-result-2026-12-13.html': '2026-12-13T19:30:00+02:00',
    'en/p/en-news-wbla-cfm-kpa-2026-12-13.html': '2026-12-13T19:30:00+02:00',
}


def set_canonical(rel, target_rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('  missing', rel)
        return
    s = io.open(p, encoding='utf8').read()
    own = SITE + '/' + rel
    target = SITE + '/' + target_rel
    seen = []

    def _c(m):
        if seen:
            return ''
        seen.append(1)
        return '<link rel="canonical" href="%s">' % target

    new = re.sub(r'<link[^>]*rel=["\']canonical["\'][^>]*>\s*', _c, s)
    if not seen:
        new = new.replace('</head>', '<link rel="canonical" href="%s">\n</head>' % target, 1)
    # the share tag must agree with the canonical, or a scraper still advertises the copy
    if re.search(r'<meta[^>]*property=["\']og:url["\'][^>]*>', new):
        new = re.sub(r'(<meta[^>]*property=["\']og:url["\'][^>]*content=["\'])[^"\']*',
                     lambda m: m.group(1) + target, new)
    else:
        new = new.replace('</head>', '<meta property="og:url" content="%s">\n</head>' % target, 1)
    if new != s:
        io.open(p, 'w', encoding='utf8').write(new)
        print('  %s -> canonical %s' % (rel, target_rel))
    else:
        print('  %s unchanged' % rel)


print('originals keep their own canonical; copies point at them:')
for orig, copies in GROUPS.items():
    p = os.path.join(ROOT, orig)
    if os.path.exists(p):
        s = io.open(p, encoding='utf8').read()
        if ('rel="canonical" href="%s/%s"' % (SITE, orig)) not in s:
            set_canonical(orig, orig)
        else:
            print('  %s is its own original' % orig)
    for c in copies:
        set_canonical(c, orig)

print('publication dates:')
for rel, iso in DATES.items():
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('  missing', rel)
        continue
    s = io.open(p, encoding='utf8').read()
    new = re.sub(r'("datePublished":\s*")[^"]*(")', lambda m: m.group(1) + iso + m.group(2), s)
    new = re.sub(r'("dateModified":\s*")[^"]*(")', lambda m: m.group(1) + iso + m.group(2), new)
    if new != s:
        io.open(p, 'w', encoding='utf8').write(new)
        print('  %s datePublished -> %s' % (rel, iso))
    else:
        print('  %s date already %s' % (rel, iso))
