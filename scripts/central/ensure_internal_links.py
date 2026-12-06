# -*- coding: utf-8 -*-
"""Generator rule (owner via Main 2026-12-06): every news article must link the teams it talks about.

Scans news pages, finds club names mentioned in the body that are not linked, and appends a
"شوف كمان" (AR) / "See also" (EN) line just above the byline. Idempotent: a club already linked
in the body is skipped, and the block is not repeated.

Usage:
    python3 /tmp/central/ensure_internal_links.py ROOT [--apply] [--only-empty]
Without --apply it only reports.
"""
import os, re, sys

SKIP_LINK = re.compile(r'href="[^"]*club-[^"]*"')


def club_map(root, lang):
    """{club name in page language: club page slug} built from the site's own club pages."""
    m = {}
    d = os.path.join(root, 'p') if lang == 'ar' else os.path.join(root, 'en', 'p')
    if not os.path.isdir(d):
        return m
    for f in os.listdir(d):
        if not f.startswith('club-') or not f.endswith('.html'):
            continue
        s = open(os.path.join(d, f), encoding='utf8').read()
        t = re.search(r'<title>(.*?)</title>', s, re.S)
        if not t:
            continue
        name = re.split(r'[:|]', t.group(1))[0].strip()
        # strip parenthetical city suffixes such as "(الإسكندرية)"
        name = re.sub(r'\s*\([^)]*\)\s*', ' ', name).strip()
        name = re.sub(r'^(نادي|نادى)\s+', '', name).strip()
        if len(name) < 3 or len(name) > 40:
            continue
        if name in m and m[name] != f:
            continue  # ambiguous duplicate name: leave it out rather than guess
        m[name] = f
    return m


def body_of(s):
    i = s.find("class='post-body")
    if i < 0:
        return None, None, None
    j = s.find('post-bottom', i)
    if j < 0:
        j = s.find('</article>', i)
    return i, j, s[i:j]


def byline_pos(s, lang):
    pats = [r'<p class="dt">إعداد', r'<p style="font-size:14px">إعداد', r'<p class="dt">Prepared by',
            r'<p class="dt">By ', r'<div class="nsh"', r'<!--SHR-->']
    for p in pats:
        m = re.search(p, s)
        if m:
            return m.start()
    return -1


def main(root, apply=False, only_empty=False):
    total = changed = 0
    for lang, folder in (('ar', 'p'), ('en', os.path.join('en', 'p'))):
        cmap = club_map(root, lang)
        if not cmap:
            continue
        d = os.path.join(root, folder)
        for f in sorted(os.listdir(d)):
            if not f.endswith('.html'):
                continue
            if lang == 'ar' and not f.startswith('news-'):
                continue
            if lang == 'en' and not f.startswith('en-news-'):
                continue
            path = os.path.join(d, f)
            s = open(path, encoding='utf8').read()
            if 'noindex' in s or 'http-equiv="refresh"' in s:
                continue
            total += 1
            i, j, body = body_of(s)
            if body is None:
                continue
            text = re.sub(r'<[^>]+>', ' ', body)
            have = set(re.findall(r'href="((?:\.\./)?(?:p/)?(?:club-[^"#]+\.html))"', body))
            have = set(os.path.basename(x) for x in have)
            missing = []
            for name, slug in cmap.items():
                if name in text and slug not in have:
                    missing.append((name, slug))
            internal = [x for x in re.findall(r'href="([^"#]+\.html)"', body)
                        if not x.startswith('http')]
            if only_empty and internal:
                continue
            if not missing:
                continue
            missing = missing[:6]
            label = 'شوف كمان' if lang == 'ar' else 'See also'
            sep = ' · '
            links = sep.join('<a href="%s">%s</a>' % (slug, name) for name, slug in missing)
            line = '<p><b>%s:</b> %s</p>' % (label, links)
            pos = byline_pos(s, lang)
            if pos < 0:
                continue
            s2 = s[:pos] + line + s[pos:]
            changed += 1
            if apply:
                open(path, 'w', encoding='utf8').write(s2)
    print('news pages scanned %d | pages that would gain team links %d%s'
          % (total, changed, '' if apply else ' (dry run)'))
    return 0


if __name__ == '__main__':
    args = sys.argv[1:]
    root = args[0] if args and not args[0].startswith('-') else '.'
    sys.exit(main(root, '--apply' in args, '--only-empty' in args))
