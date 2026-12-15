"""Refresh both World Cup news pages after editing data/wc2027-news.json."""
from datetime import date
from html import escape
from pathlib import Path
import json
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
items = sorted(json.loads((root / 'data/wc2027-news.json').read_text()), key=lambda item: item['date'], reverse=True)
start, end = '<!--WCNEWS:BEGIN-->', '<!--WCNEWS:END-->'
months = 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split()
for lang, file in [('ar', 'p/wc2027-news.html'), ('en', 'en/p/en-wc2027-news.html')]:
    cards = []
    for item in items:
        d = date.fromisoformat(item['date'])
        stamp = f'{d.day} {months[d.month-1]} {d.year}' if lang == 'ar' else d.strftime('%d %B %Y').lstrip('0')
        path, img, title, desc = (escape(item[key], quote=True) for key in ('path', 'image', lang, f'desc_{lang}'))
        for asset in (item['path'], item['image']):
            assert (root / asset).is_file(), asset
        cards.append(f'<article class="wc-news-card"><a href="/{path}" hreflang="ar"><img src="/{img}" alt="{title}" width="1200" height="630"></a><h2><a href="/{path}" hreflang="ar">{title}</a></h2><time datetime="{d}">{stamp}</time><p>{desc}</p></article>')
    target = root / file
    h = target.read_text()
    assert h.count(start) == h.count(end) == 1, file
    before, after = h.split(start)[0], h.split(end)[1]
    target.write_text(before + start + ''.join(cards) + end + after)
