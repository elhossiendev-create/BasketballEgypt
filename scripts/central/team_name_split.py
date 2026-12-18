# -*- coding: utf-8 -*-
"""Keep mixed team names whole on phones (owner via Main, 2026-12-14).

A name like "Clube Desportivo 1° de Agosto (بريميرو دي أجوستو)" used to break mid-name on a
narrow screen and the two scripts reordered around the break. The Latin part and the Arabic
part now render as separate blocks on phones (one per line) and inline on wider screens.
Idempotent. Usage: team_name_split.py ROOT [--dry]
"""
import glob, io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
CSS = ('<!--TNS--><style>.tnl,.tna{display:block;line-height:1.45}'
       '@media(min-width:601px){.tnl,.tna{display:inline}.tna{margin-inline-start:4px}}'
       '@media(max-width:600px){.vs{flex-direction:column;align-items:stretch;gap:4px}'
       '.vs>.tb{display:flex;flex-direction:row;justify-content:space-between;align-items:center;gap:10px;width:100%;max-width:none;text-align:start}'
       '.vs>.tb>.tl,.vs>.tb>span:not(.sv){flex:1 1 auto;min-width:0}'
       '.vs>.vsm{display:none}.vs>.tb>b.sv,.vs>.tb>b{flex:0 0 auto;order:3}}'
       '.mc a.tl,.mc .tl{text-decoration:none!important;border-bottom:0!important}'
       '.mc small .fin{font-weight:700}'
       '</style><!--/TNS-->')
MIXED = re.compile(r'^(?P<lat>[^()<>]{2,}?)\s*\((?P<ar>[\u0600-\u06FF][^()<>]*)\)\s*$')


def split_inner(text):
    m = MIXED.match(text.strip())
    if not m:
        return None
    lat, ar = m.group('lat').strip(), m.group('ar').strip()
    if not lat or not ar:
        return None
    return ('<span class="tnl" dir="ltr">%s</span><span class="tna" dir="rtl">(%s)</span>' % (lat, ar))


def fix_links(s):
    def rep(m):
        inner = m.group(2)
        if 'class="tnl"' in inner:
            return m.group(0)
        plain = re.sub(r'<[^>]+>', '', inner).strip()
        new = split_inner(plain)
        if not new:
            return m.group(0)
        return m.group(1) + new + m.group(3)
    return re.sub(r'(<a class="tl"[^>]*>)(.*?)(</a>)', rep, s, flags=re.S)


def fix_spans(s):
    def rep(m):
        inner = m.group(2)
        if 'class="tnl"' in inner or '<' in inner:
            return m.group(0)
        new = split_inner(inner)
        if not new:
            return m.group(0)
        return m.group(1) + new + m.group(3)
    return re.sub(r'(<span>)([^<]{2,}?)(</span>)', rep, s, flags=re.S)


files = []
for d in ('p', 'en/p', 'fr/p'):
    files += glob.glob(os.path.join(ROOT, d, '*.html'))
files += [os.path.join(ROOT, 'index.html'), os.path.join(ROOT, 'en/index.html')]

changed = 0
for f in files:
    if not os.path.exists(f):
        continue
    s = io.open(f, encoding='utf8').read()
    if 'class="tb"' not in s and 'class="rt"' not in s and 'class="mc ' not in s:
        continue
    o = s
    if '<!--TNS-->' in s:
        s = re.sub(r'<!--TNS-->.*?<!--/TNS-->', lambda _m: CSS, s, count=1, flags=re.S)
    else:
        s = s.replace('</head>', CSS + '</head>', 1)
    s = fix_links(s)
    s = fix_spans(s)
    if s != o:
        changed += 1
        if not DRY:
            io.open(f, 'w', encoding='utf8').write(s)
print('pages with split names:', changed)
