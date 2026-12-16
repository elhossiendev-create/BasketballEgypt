# -*- coding: utf-8 -*-
"""Fill the missing `item` field in BreadcrumbList structured data.

Google flags "Missing field item in itemListElement" as a critical breadcrumb
issue when a crumb that is not the last one has no URL. The WC2027 pages were
generated with the Home crumb carrying an empty href, which dropped its item.

Rules applied here (per Google's breadcrumb rules):
  * position 1 -> the site home for that language (AR: / , EN: /en/index.html)
  * last position -> the page's own canonical URL (allowed and removes the warning)
  * any other position -> left alone if no obvious URL can be derived (reported)

Usage: python3 scripts/central/fix_breadcrumb_items.py [--dry-run]
"""
import io, json, os, re, sys

ROOT = '/tmp/gm'
AR_HOME = 'https://egybasketball.com/'
EN_HOME = 'https://egybasketball.com/en/index.html'
BLOCK = re.compile(r'(<script[^>]*application/ld\+json[^>]*>)(.*?)(</script>)', re.S)
CANON = re.compile(r'<link[^>]*rel="canonical"[^>]*href="([^"]+)"')


def canon_of(s):
    m = CANON.search(s)
    return m.group(1) if m else None


def fix_file(path, dry):
    s = io.open(path, encoding='utf-8').read()
    en = '/en/' in path.replace('\\', '/') or os.path.basename(path).startswith('en-')
    home = EN_HOME if en else AR_HOME
    canon = canon_of(s)
    changed = 0
    out = []
    last = 0
    for m in BLOCK.finditer(s):
        head, body, tail = m.group(1), m.group(2), m.group(3)
        try:
            d = json.loads(body)
        except Exception:
            continue
        objs = d if isinstance(d, list) else [d]
        touched = False
        for o in objs:
            if not (isinstance(o, dict) and o.get('@type') == 'BreadcrumbList'):
                continue
            els = o.get('itemListElement') or []
            for i, e in enumerate(els):
                if not isinstance(e, dict) or 'item' in e:
                    continue
                if i == 0:
                    e['item'] = home
                    touched = True
                elif i == len(els) - 1 and canon:
                    e['item'] = canon
                    touched = True
                else:
                    print('  ! cannot derive item: %s position %d' % (path, e.get('position')))
        if touched:
            changed += 1
            new_body = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
            s = s.replace(head + body + tail, head + new_body + tail, 1)
    if changed and not dry:
        io.open(path, 'w', encoding='utf-8').write(s)
    return changed


def main():
    dry = '--dry-run' in sys.argv
    n_files = n_blocks = 0
    for r in ('p', 'en/p', 'fr/p'):
        d = os.path.join(ROOT, r)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith('.html'):
                continue
            c = fix_file(os.path.join(d, f), dry)
            if c:
                n_files += 1
                n_blocks += c
    print('%s files=%d blocks=%d' % ('DRY-RUN' if dry else 'FIXED', n_files, n_blocks))


if __name__ == '__main__':
    main()
