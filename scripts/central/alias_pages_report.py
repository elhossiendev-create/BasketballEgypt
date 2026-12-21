# -*- coding: utf-8 -*-
"""List the alias pages: pages whose own canonical points at another page.

The owner's decision (21 Dec 2026, via Main): keep them as alternate names with a canonical to
the original page; do not merge, delete or redirect. But a monthly review must catch any of them
that has genuinely grown its own content: then it is a standalone page and should be promoted,
not left pointing at the original.

This script is the input for that review. It changes nothing.

Usage: alias_pages_report.py [ROOT] [--json]
"""
import html
import io
import json
import os
import re
import sys
from urllib.parse import urljoin

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
AS_JSON = '--json' in sys.argv
SITE = 'https://egybasketball.com'
DIRS = ('p', 'en/p', 'fr/p')


def visible_text(s):
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def page(f):
    if not os.path.isfile(f):
        return None
    s = io.open(f, encoding='utf8', errors='ignore').read()
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    return {
        'title': re.sub(r'\s+', ' ', html.unescape(m.group(1))).strip() if m else '',
        'h1': re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h1.group(1)))).strip() if h1 else '',
        'len': len(visible_text(s)),
        'canonical': (re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)["\']', s) or [None, None])[1]
        if re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)["\']', s) else None,
    }


rows = []
for d in DIRS:
    full = os.path.join(ROOT, d)
    if not os.path.isdir(full):
        continue
    for f in sorted(os.listdir(full)):
        if not f.endswith('.html'):
            continue
        rel = d + '/' + f
        me = page(os.path.join(ROOT, rel))
        if not me or not me['canonical']:
            continue
        own = SITE + '/' + rel
        target_url = urljoin(own, me['canonical'])
        if target_url.rstrip('/') == own.rstrip('/'):
            continue
        target_rel = target_url.replace(SITE + '/', '')
        other = page(os.path.join(ROOT, target_rel))
        if other is None:
            rows.append({'page': rel, 'canonical': target_rel, 'state': 'target-missing'})
            continue
        ratio = (me['len'] / other['len']) if other['len'] else 0
        # a thin page that canonicalises elsewhere is the intended alias; the review only cares
        # about an alias that has grown real content of its own
        stub = me['len'] < 600
        diverged = (not stub) and ((me['h1'] and other['h1'] and me['h1'] != other['h1']) or ratio < 0.7 or ratio > 1.4)
        rows.append({
            'page': rel, 'canonical': target_rel, 'state': 'diverged' if diverged else 'alias',
            'own_title': me['title'][:80], 'target_title': other['title'][:80],
            'own_text': me['len'], 'target_text': other['len'], 'ratio': round(ratio, 2),
        })

if AS_JSON:
    print(json.dumps(rows, ensure_ascii=False, indent=1))
else:
    bad = [r for r in rows if r['state'] != 'alias']
    print('alias pages: %d | stubs kept as aliases: %d | diverged or broken: %d'
      % (len(rows), sum(1 for r in rows if r['state'] == 'alias'), len(bad)))
    for r in bad:
        if r['state'] == 'target-missing':
            print('  MISSING TARGET  %s -> %s' % (r['page'], r['canonical']))
        else:
            print('  DIVERGED  %s -> %s (text %d vs %d, ratio %.2f)\n     own: %s\n     tgt: %s'
                  % (r['page'], r['canonical'], r['own_text'], r['target_text'], r['ratio'],
                     r['own_title'], r['target_title']))
