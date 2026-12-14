# -*- coding: utf-8 -*-
"""OG/Twitter meta fixer (owner report 14 Dec 2026: a WhatsApp card showed another
article's title and image).

Cause: pages are built from a copied base page and keep its <head> meta; the OG and
Twitter block was never re-derived from the page itself, and some pages carry two
<meta name="description"> tags (the inherited one plus the page's own).

What it does, per page:
  og:title / twitter:title            <- the page's own <title>
  og:description / twitter:description <- the description that matches the page
                                           (word overlap with <title> + <h1>); if no
                                           description exists, the first long paragraph
  og:url                              <- canonical (or the file URL)
  twitter:card                        <- summary_large_image
  duplicate <meta name="description"> removed, the matching one kept
  og:image / twitter:image            <- kept unless empty, or overridden by --image path=URL

Usage:
  og_fix.py --dry                 report every page whose OG title disagrees with <title>
  og_fix.py --apply FILE [...]    fix the listed files
  og_fix.py --apply --cross       fix every page whose og:title belongs to another page
  og_fix.py --apply FILE --image path/rel.html=https://.../og.jpg
Exit code 1 only on write errors.
"""
import re, sys, html, glob, os, collections

ROOT = '/tmp/gm'
BASE = 'https://egybasketball.com/'
DEFAULT_IMG = BASE + 'img/og-default-ar.jpg'
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def unesc(s):
    return html.unescape(re.sub(r'\s+', ' ', s)).strip()

def esc(s):
    return html.escape(s, quote=True)

def metas(head):
    return [(m.start(), m.end(), m.group(0)) for m in re.finditer(r'<meta\b[^>]*>', head, re.I)]

def attr(tag, name):
    m = re.search(r"%s=['\"]([^'\"]*)['\"]" % re.escape(name), tag, re.I)
    return m.group(1) if m else None

def content(tag):
    m = re.search(r"content=['\"](.*?)['\"]", tag, re.S | re.I)
    return unesc(m.group(1)) if m else ''

def find(head, prop=None, name=None):
    out = []
    for _, _, tag in metas(head):
        if prop and attr(tag, 'property') == prop:
            out.append(tag)
        if name and attr(tag, 'name') == name:
            out.append(tag)
    return out

def words(s):
    s = unesc(re.sub(r'<[^>]+>', ' ', s)).translate(AR2EN)
    return set(w for w in re.split(r'[^\w\u0600-\u06FF]+', s) if len(w) > 2)

def page_title(s):
    m = re.search(r'<title[^>]*>(.*?)</title>', s, re.S | re.I)
    return unesc(m.group(1)) if m else ''

def h1(s):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S | re.I)
    return unesc(re.sub(r'<[^>]+>', '', m.group(1))) if m else ''

def first_para(s):
    body = s[s.find('<body'):] if '<body' in s else s
    body = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body, flags=re.S)
    for m in re.finditer(r'<p[^>]*>(.*?)</p>', body, re.S):
        t = unesc(re.sub(r'<[^>]+>', '', m.group(1)))
        if len(t) >= 60:
            return t
    return ''

def clip(t, n=200):
    if len(t) <= n:
        return t
    cut = t[:n]
    sp = cut.rfind(' ')
    return (cut[:sp] if sp > 80 else cut).rstrip('،,.;') + '…'

def set_content(tag, value):
    if re.search(r"content=['\"]", tag, re.I):
        return re.sub(r"content=['\"].*?['\"]", 'content="%s"' % esc(value), tag, count=1, flags=re.S | re.I)
    return tag[:-1] + ' content="%s">' % esc(value)

def build_tag(attr_name, key, value, template):
    style = re.search(r"%s=['\"]([^'\"]*)['\"]" % attr_name, template).group(0)
    return "<meta %s content=\"%s\">" % (style, esc(value))


def all_contents(tag):
    return [unesc(v) for v in re.findall(r"content=['\"](.*?)['\"]", tag, re.S | re.I)]

def clean_set(head, attr_name, key, value, template='<meta property="og:type">'):
    """Replace every tag for key with one clean tag carrying only the chosen content."""
    kind = 'property' if attr_name == 'property' else 'name'
    tags = find(head, prop=key if kind == 'property' else None, name=key if kind == 'name' else None)
    if len(tags) == 1:
        vals = all_contents(tags[0])
        if len(vals) == 1 and vals[0] == value:
            return head
    keep_extra = ''
    if tags:
        m = re.search(r'data-seo=["\']1["\']', tags[0])
        if m:
            keep_extra = ' ' + m.group(0)
    tag = '<meta %s="%s"%s content="%s">' % (kind, esc(key), keep_extra, esc(value))
    if tags:
        head = head.replace(tags[0], tag, 1)
        for t in tags[1:]:
            head = head.replace(t, '', 1)
    else:
        head = head + tag
    return head

def fix_page(path, image=None):
    s = open(path, encoding='utf8').read()
    i = s.find('</head>')
    if i < 0:
        return s, 'no head'
    head, tail = s[:i], s[i:]
    title = page_title(s)
    if not title:
        return s, 'no title'
    h = h1(s)
    ref = words(title) | words(h)

    descs = find(head, name='description')
    cands = []
    for t in descs:
        cands.extend(all_contents(t))
    if cands:
        desc = clip(max(cands, key=lambda v: (len(words(v) & ref), len(v))))
        keep = (len(descs) == 1 and len(all_contents(descs[0])) == 1
                and clip(all_contents(descs[0])[0]) == desc)
        if not keep:
            for t in descs:
                head = head.replace(t, '', 1)
            head = head + '<meta name="description" content="%s">' % esc(desc)
    else:
        desc = clip(first_para(s))
        head = head + '<meta name="description" content="%s">' % esc(desc)

    canonical = None
    m = re.search(r'<link[^>]*rel=["\']canonical["\'][^>]*>', head, re.I)
    if m:
        c = re.search(r'href=["\']([^"\']+)["\']', m.group(0))
        canonical = c.group(1) if c else None
    url = canonical or (BASE + path)

    pairs = [('property', 'og:title', title), ('name', 'twitter:title', title)]
    if desc:
        pairs += [('property', 'og:description', desc), ('name', 'twitter:description', desc)]
    pairs += [('property', 'og:url', url), ('name', 'twitter:card', 'summary_large_image')]
    if image:
        pairs += [('property', 'og:image', image), ('name', 'twitter:image', image),
                  ('property', 'og:image:width', '1200'), ('property', 'og:image:height', '630')]

    for attr_name, key, value in pairs:
        head = clean_set(head, attr_name, key, value)

    # og:image / twitter:image must not be empty
    for attr_name, key in (('property', 'og:image'), ('name', 'twitter:image')):
        cur = find(head, prop=key if attr_name == 'property' else None,
                   name=key if attr_name == 'name' else None)
        vals = [c for t in cur for c in all_contents(t) if c.strip()]
        if not vals:
            head = clean_set(head, attr_name, key, DEFAULT_IMG)
    return head + tail, 'ok'

def og_title(s):
    t = find(s[:s.find('</head>')], prop='og:title')
    return content(t[0]) if t else ''

def all_pages():
    return sorted(glob.glob(os.path.join(ROOT, 'p', '*.html'))) + [os.path.join(ROOT, 'index.html')]

def main():
    args = sys.argv[1:]
    dry = '--dry' in args
    report = '--report' in args
    out = None
    for a in args:
        if a.startswith('--out='):
            out = a.split('=', 1)[1]
    apply_all = '--apply' in args
    cross = '--cross' in args
    images = {}
    for a in args:
        if a.startswith('--image='):
            for pair in a.split('=', 1)[1].split(','):
                p, u = pair.split('=', 1)
                images[os.path.join(ROOT, p.lstrip('/'))] = u
    files = [os.path.join(ROOT, a) if not a.startswith('/') else a
             for a in args if a.endswith('.html')]
    pages = files or all_pages()
    by_title = collections.defaultdict(list)
    for p in pages:
        by_title[page_title(open(p, encoding='utf8').read())[:40]].append(p)
    flagged = []
    for p in pages:
        s = open(p, encoding='utf8').read()
        t = page_title(s)
        o = og_title(s)
        same = not o or o[:25] == t[:25] or t[:25] in o or o[:25] in t
        if not same:
            flagged.append((p, o, t))
    print('pages %d | og:title mismatches %d' % (len(pages), len(flagged)))
    for p, o, t in flagged[:40]:
        print('  %-52s og=%-40s title=%s' % (os.path.relpath(p, ROOT), o[:40], t[:45]))
    if report:
        would = []
        for p in pages:
            before = open(p, encoding='utf8').read()
            after, _ = fix_page(p, image=images.get(p))
            if after != before:
                would.append(os.path.relpath(p, ROOT))
        lines = ['# og_fix report %s' % __import__('datetime').datetime.now().isoformat(timespec='seconds'),
                 'pages scanned: %d' % len(pages),
                 'pages that would change: %d' % len(would)] + would
        text = '\n'.join(lines)
        if out:
            open(out, 'w', encoding='utf8').write(text + '\n')
        print('\n'.join(lines[:3]))
        return 0
    if dry or not (apply_all or files):
        return 0
    targets = files if files else ([f[0] for f in flagged] if cross else [])
    changed = 0
    for p in targets:
        rel = os.path.relpath(p, ROOT)
        new, st = fix_page(p, image=images.get(p))
        if new != open(p, encoding='utf8').read():
            open(p, 'w', encoding='utf8').write(new)
            changed += 1
    print('fixed %d files' % changed)
    return 0

if __name__ == '__main__':
    sys.exit(main())
