# -*- coding: utf-8 -*-
"""Replace the Arabic day-15 article (16 Days dossier) with the owner's own rewrite.

Source of truth: data/16days/day15-ar.md, the text he sent on WhatsApp on 9 December 2026
(message wamid...3EB0DF3657218ABA6FA70B), word for word. Nothing in it is edited here: the
markdown markers he used map onto the page's existing styles only.
  "# "        -> the page H1 (and <title>/og:title/JSON-LD headline)
  "* ... *"   -> the standfirst (first one) / italic line (closing one)
  "### "      -> <h2>
  "**X:** y"  -> <p><b>X:</b> y</p>
  plain line  -> <p>
Kept untouched: date/meta line, byline, contact line, share buttons (re-pointed at the new
title), hreflang, canonical, WBLA bar, breadcrumbs, linkbox/refbox/day navigation, sitemap.
Also updates the day-15 card (title + excerpt) on the Arabic hub page.
Idempotent. Usage: apply_16days_day15_2026_12_09.py [ROOT]
"""
import html
import os
import re
import sys
import urllib.parse as U

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SRC = ROOT + '/data/16days/day15-ar.md'
PAGE = ROOT + '/p/16days-day-15.html'
HUB = ROOT + '/p/16-days-activism.html'
SITE = 'https://egybasketball.com'
URL = SITE + '/p/16days-day-15.html'
SUFFIX = ' | ملف 16 يومًا من النشاط | Egy Basketball'
E = lambda s: html.escape(s, quote=False)


def parse(path):
    lines = [x.rstrip() for x in open(path, encoding='utf8').read().split('\n')]
    title, blocks, italics = None, [], []
    for ln in lines:
        if not ln.strip():
            continue
        if ln.startswith('# ') and title is None:
            title = ln[2:].strip()
            continue
        if ln.startswith('### '):
            blocks.append(('h2', ln[4:].strip()))
        elif ln.startswith('**') and ln.count('**') >= 2:
            body = ln.strip()
            close = body.index('**', 2)
            lead, rest = body[2:close], body[close + 2:].strip()
            blocks.append(('bold', (lead, rest)))
        elif ln.startswith('*') and ln.endswith('*') and not ln.startswith('**'):
            blocks.append(('em', ln.strip('*').strip()))
        else:
            blocks.append(('p', ln.strip()))
    return title, blocks


def render(title, blocks):
    out, em_seen = [], 0
    for kind, val in blocks:
        if kind == 'h2':
            out.append('<h2>%s</h2>' % E(val))
        elif kind == 'bold':
            lab, rest = val
            out.append('<p><b>%s</b>%s%s</p>' % (E(lab), ' ' if rest else '', E(rest)))
        elif kind == 'em':
            em_seen += 1
            if em_seen == 1:
                out.append('<p class="lead" style="font-size:18px;font-weight:600;color:#7A3A08">%s</p>' % E(val))
            else:
                out.append('<p style="font-style:italic">%s</p>' % E(val))
        else:
            out.append('<p>%s</p>' % E(val))
    return ''.join(out)


def share(title):
    txt = title + SUFFIX
    q = U.quote(txt, safe='')
    return ('<div class="nsh"><a class="wa" target="_blank" rel="noopener" href="https://wa.me/?text=%s%%0A%s">📲 واتساب</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u=%s">فيسبوك</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=%s&amp;url=%s">إكس</a>'
            '<a class="wa" target="_blank" rel="noopener" href="https://t.me/share/url?url=%s&amp;text=%s">تيليجرام</a>'
            '<button type="button" class="cp" data-u="%s" data-t="%s" data-l="🔗 نسخ الرابط" data-ok="✓ تم النسخ">🔗 نسخ الرابط</button></div>'
            % (q, URL, URL, q, URL, URL, q, URL, E(txt)))


def main():
    title, blocks = parse(SRC)
    assert title and blocks, 'empty source'
    desc = next(v for k, v in blocks if k == 'p')
    s = open(PAGE, encoding='utf8').read()
    orig = s

    # --- head: title, descriptions, social titles, JSON-LD headline ---
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title + SUFFIX), s, count=1, flags=re.S)
    for pat in ('name="description" content="', 'property="og:description" content="',
                'name="twitter:description" content="'):
        s = re.sub('(' + re.escape(pat) + ')[^"]*', lambda m: m.group(1) + E(desc).replace('"', '&quot;'), s, count=1)
    for pat in ('property="og:title" content="', 'name="twitter:title" content="'):
        s = re.sub('(' + re.escape(pat) + ')[^"]*', lambda m: m.group(1) + E(title + SUFFIX).replace('"', '&quot;'), s, count=1)
    s = re.sub(r'("headline":\s*")[^"]*', lambda m: m.group(1) + title.replace('"', '\\"'), s, count=1)
    s = re.sub(r'("description":\s*")[^"]*', lambda m: m.group(1) + desc.replace('"', '\\"'), s, count=1)

    # --- the hero band carries the same heading as the article H1 ---
    hero = s.find('<div class="hero"')
    if hero > 0:
        m = re.search(r'<h1[^>]*>.*?</h1>', s[hero:s.find('<div class="wrap"', hero)], re.S)
        if m:
            seg = s[hero:s.find('<div class="wrap"', hero)]
            seg2 = seg[:m.start()] + '<h1 style="font-size:24px">' + E(title) + '</h1>' + seg[m.end():]
            s = s[:hero] + seg2 + s[s.find('<div class="wrap"', hero):]

    # --- article body: badge + H1 + meta + his text, then the untouched furniture ---
    cnav = s.find('<nav class="crumbs"')
    i = s.find('</nav>', cnav) if cnav > 0 else -1   # end of the article breadcrumbs (not the header menu)
    j = s.find('<div class="linkbox">')
    assert 0 < cnav < i < j, 'page markers moved'
    head = s[:i + len('</nav>')]
    mid = s[i + len('</nav>'):j]
    badge = re.search(r'<span class="badge">.*?</span>', mid, re.S).group(0)
    meta = re.search(r'<div class="meta">.*?</div>', mid, re.S).group(0)
    new_mid = '\n' + badge + '\n<h1 style="font-size:24px">' + E(title) + '</h1>\n' + meta + '\n' + render(title, blocks) + '\n'
    s = head + new_mid + s[j:]

    # --- share block carries the title text ---
    s = re.sub(r'<div class="nsh">.*?</div>', lambda m: share(title), s, count=1, flags=re.S)

    if s != orig:
        open(PAGE, 'w', encoding='utf8').write(s)
        print('page written', PAGE, len(s))
    else:
        print('page unchanged')

    # --- Arabic hub card: title + excerpt ---
    h = open(HUB, encoding='utf8').read()
    oh = h
    card = ('<div class="day"><div class="num"><span>اليوم 15</span><small>9 ديسمبر</small></div>'
            '<div class="ax">المرأة في القيادة الرياضية</div>'
            '<h3><a href="16days-day-15.html">%s</a></h3><p>%s</p></div>' % (E(title), E(desc)))
    h2 = re.sub(r'<div class="day"><div class="num"><span>اليوم 15</span>.*?</p></div>', lambda m: card, h, count=1, flags=re.S)
    if h2 != h:
        open(HUB, 'w', encoding='utf8').write(h2)
        print('hub card updated')
    else:
        print('hub card unchanged')
    print('title:', title)
    print('desc len:', len(desc))


if __name__ == '__main__':
    main()
