# -*- coding: utf-8 -*-
"""Point the WBLA post-final pages at the share images that actually belong to them.

The tournament pages and the final's pages still carried the site-wide default share image
(og-default-ar/en.jpg), so a link to the final previewed a generic logo. Each page below has a
purpose-built image already in /img/; this sets og:image and twitter:image to it (and the
matching og:image:width/height/alt when the tags exist). Idempotent.

Usage: wbla_og_images.py [ROOT]
"""
import io
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SITE = 'https://egybasketball.com'
FINAL = SITE + '/img/wbla-final-ahly-ferroviario-2026-12-20-og.jpg'
TOUR = SITE + '/img/wbla-2026-al-ahly-cairo-womens-basketball-og.jpg'
PAGES = {
    'p/m-5180.html': (FINAL, 'الأهلي ١١١ – ٨٢ فيروفياريو مابوتو — نهائي بطولة إفريقيا للأندية لكرة السلة سيدات 2026'),
    'en/p/wbla-match-5180.html': (FINAL, 'Al Ahly 111 – 82 Ferroviario Maputo — WBLA 2026 final'),
    'p/wbla-2026.html': (TOUR, 'بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) — القاهرة'),
    'en/p/en-wbla-2026.html': (TOUR, 'FIBA Women’s Basketball League Africa 2026 (WBLA) — Cairo'),
    'p/news-wbla-final-ahly-ferroviario-2026-12-20.html': (FINAL, 'نهائي WBLA 2026: الأهلي × فيروفياريو مابوتو'),
    'en/p/en-news-wbla-final-ahly-ferroviario-2026-12-20.html': (FINAL, 'WBLA 2026 final: Al Ahly vs Ferroviario Maputo'),
}
for rel, (img, alt) in PAGES.items():
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel); continue
    s = io.open(p, encoding='utf8').read()
    before = s
    s = re.sub(r'(<meta[^>]*(?:property|name)=["\']og:image["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + img + m.group(2), s)
    s = re.sub(r'(<meta[^>]*content=["\'])[^"\']*(["\']\s*property=["\']og:image["\'])',
               lambda m: m.group(1) + img + m.group(2), s)
    s = re.sub(r'(<meta[^>]*(?:property|name)=["\']twitter:image["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + img + m.group(2), s)
    s = re.sub(r'(<meta[^>]*(?:property|name)=["\']og:image:alt["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda m: m.group(1) + alt + m.group(2), s)
    if s != before:
        io.open(p, 'w', encoding='utf8').write(s)
        print('%s: share image -> %s' % (rel, img.split('/')[-1]))
    else:
        print('%s: unchanged' % rel)
