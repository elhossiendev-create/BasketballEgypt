# -*- coding: utf-8 -*-
"""Remove the per-match news copies that duplicate the match page itself.

Owner decision (via Main, 19 Dec 2026): a news page that only restates one match is a duplicate of
that match's own page, so it goes, and its URL answers 301 to the match page.

What this does, in order:
  1. rewrites every internal link that pointed at the news copy so it points at the match page,
  2. drops home-page news cards (<!--CHN--> blocks) that were only about that copy,
  3. turns each old page into an instant redirect to the match page (GitHub Pages ignores _redirects) and still lists the 301 in _redirects for the Cloudflare mirror,
  4. removes the deleted URLs from sitemap.xml.

Usage:
    drop_match_news_copies.py ROOT [--apply]
"""
import os
import re
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
CHN = re.compile(r'<!--CHN-->.*?<!--/CHN-->', re.S)


def pairs():
    out = []
    for d, pre, mp in (('p', 'news-match-', 'm-'), ('en/p', 'en-news-match-', 'm-')):
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            continue
        for f in sorted(os.listdir(base)):
            if not (f.startswith(pre) and f.endswith('.html')):
                continue
            mid = f[len(pre):-5]
            if not mid.isdigit():
                continue
            target = '%s%s.html' % (mp, mid)
            if os.path.exists(os.path.join(base, target)):
                out.append((d, f, target))
    return out


def main():
    prs = pairs()
    removed_links = rewritten = cards = 0
    mapping = {}
    for d, f, target in prs:
        mapping['%s/%s' % (d, f)] = '%s/%s' % (d, target)

    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', 'scripts', 'data', '.github')]
        for f in files:
            if not f.endswith('.html'):
                continue
            path = os.path.join(base, f)
            rel_dir = os.path.relpath(base, ROOT).replace(os.sep, '/')
            html = open(path, encoding='utf-8', errors='ignore').read()
            new = html
            for old, tgt in mapping.items():
                if old not in new and os.path.basename(old) not in new:
                    continue
                # drop home-page cards that were only this copy
                def drop(m, tgt=tgt):
                    nonlocal cards
                    if tgt.split('/')[-1] in m.group(0):
                        cards += 1
                        return ''
                    return m.group(0)
                new = CHN.sub(drop, new)
                # rewrite links to the match page
                rel = os.path.relpath(os.path.join(ROOT, tgt), base).replace(os.sep, '/')
                for pat in ('../p/' + os.path.basename(old), '/p/' + os.path.basename(old), os.path.basename(old)):
                    if pat in new:
                        new = new.replace(pat, rel if not pat.startswith(('/')) else '/' + tgt)
                        rewritten += 1
            if new != html:
                removed_links += 1
                if APPLY:
                    open(path, 'w', encoding='utf-8').write(new)

    # redirects + delete + sitemap
    red_lines = []
    for d, f, target in prs:
        old_url = '/%s/%s' % (d, f)
        new_url = '/%s/%s' % (d, target)
        red_lines.append('%s %s 301' % (old_url, new_url))
    if APPLY:
        with open(os.path.join(ROOT, '_redirects'), 'a', encoding='utf-8') as fh:
            fh.write('\n# per-match news copies removed 19 Dec 2026 (duplicates of the match page)\n')
            fh.write('\n'.join(red_lines) + '\n')
        # GitHub Pages (the live host) ignores _redirects, so each old URL keeps a real page that
        # sends the visitor on to the match page: canonical + noindex + instant redirect.
        for d, f, tgt in prs:
            path = os.path.join(ROOT, d, f)
            title = 'النتيجة على صفحة الماتش | Egy Basketball'
            try:
                src = open(path, encoding='utf-8', errors='ignore').read()
                m = re.search(r'<title>(.*?)</title>', src, re.S)
                if m:
                    title = m.group(1).strip()
            except OSError:
                pass
            rel = os.path.basename(tgt)
            canon = 'https://egybasketball.com/%s/%s' % (d, tgt)
            open(path, 'w', encoding='utf-8').write(
                '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">\n'
                '<title>%s</title>\n<link rel="canonical" href="%s">\n'
                '<meta name="robots" content="noindex,follow">\n'
                '<meta http-equiv="refresh" content="0; url=%s">\n'
                '<script>location.replace(%r+location.hash);</script>\n'
                '</head><body style="font-family:system-ui;padding:24px">\n'
                '<p>النتيجة والتفاصيل على <a href="%s">صفحة الماتش</a>.</p>\n</body></html>\n'
                % (title, canon, rel, rel, rel))
        sm = os.path.join(ROOT, 'sitemap.xml')
        if os.path.exists(sm):
            s = open(sm, encoding='utf-8').read()
            for d, f, _t in prs:
                s = re.sub(r'\s*<url>\s*<loc>[^<]*/%s/%s</loc>.*?</url>' % (re.escape(d), re.escape(f)), '', s, flags=re.S)
            open(sm, 'w', encoding='utf-8').write(s)

    print('drop_match_news_copies: %d copies (%d AR + %d EN), %d pages had links, %d link rewrites, %d cards dropped%s'
          % (len(prs), sum(1 for p in prs if p[0] == 'p'), sum(1 for p in prs if p[0] == 'en/p'),
             removed_links, rewritten, cards, '' if APPLY else ' (dry run)'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
