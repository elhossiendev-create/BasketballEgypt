#!/usr/bin/env python3
"""Build-time normalisation (runs in STAGE B nightly):
   1) one share block per page: «مشاركة» + «نسخ الرابط» (was 5 social buttons)
   2) the match heading separator «×» -> «ضد» (Arabic pages only)
Idempotent: safe to run on every build.
"""
import os, re, sys, io, html
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
SKIP_DIRS = {'.git', 'assets', 'downloads', 'scripts', 'node_modules', 'img', 'images'}

NEW = ('<div class="nsh1">'
       '<a class="sh" target="_blank" rel="noopener" href="https://wa.me/?text=%s">مشاركة</a>'
       '<button class="cp" type="button" data-u="%s">نسخ الرابط</button>'
       '</div>')

def share_block(title, url):
    txt = html.escape(title, quote=True)
    from urllib.parse import quote
    return NEW % (quote(title + '\n' + url, safe=''), url)

def main():
    n_share = n_vs = 0
    for dirpath, dirnames, files in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, ROOT)
            is_en = rel.startswith('en/')
            try:
                s = io.open(p, encoding='utf-8').read()
            except Exception:
                continue
            orig = s
            if not is_en:
                _m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
                if _m and ' × ' in _m.group(1):
                    s = s[:_m.start(1)] + _m.group(1).replace(' × ', ' ضد ') + s[_m.end(1):]
                    n_vs += 1
            url = 'https://egybasketball.com/' + rel.replace(os.sep, '/')
            m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
            title = re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''
            if not title:
                mt = re.search(r'<title>(.*?)</title>', s, re.S)
                title = re.sub(r'\s+', ' ', mt.group(1)).strip() if mt else 'Egy Basketball'
            # 1) share block
            if 'class="nsh"' in s:
                _first = [True]
                def _rep(_m):
                    if _first[0]:
                        _first[0] = False
                        return share_block(title, url)
                    return ''
                s = re.sub(r'<div class="nsh">.*?</div>', _rep, s, flags=re.S)
                n_share += 1
            # 2) heading separator
            if not is_en and m:
                new_h1 = m.group(1).replace(' × ', ' ضد ')
                if new_h1 != m.group(1):
                    s = s[:m.start(1)] + new_h1 + s[m.end(1):]
                    n_vs += 1
            # refresh a stale share text on an .nsh1 block: the day pages carry «مباريات يوم <date>»
            # in their title, and a block written before the title changed kept the old date
            # (owner caught it 1 Jan 2027: the 2 Jan page shared as «1 يناير»).
            from urllib.parse import unquote as _uq
            msh = re.search(r'<div class="nsh1">.*?</div>', s, re.S)
            if msh and 'مباريات يوم' in _uq(msh.group(0)):
                _t = re.search(r'wa\.me/\?text=([^"]+)', msh.group(0))
                old_txt = _uq(_t.group(1)).split('\n')[0] if _t else ''
                if old_txt.strip() and old_txt.strip() != title.strip():
                    s = s[:msh.start()] + share_block(title, url) + s[msh.end():]
                    n_share += 1
            # keep a single .nsh1 block per page
            if s.count('class="nsh1"') > 1:
                _seen = [0]
                def _keep(m):
                    _seen[0] += 1
                    return m.group(0) if _seen[0] == 1 else ''
                s = re.sub(r'<div class="nsh1">.*?</div>', _keep, s, flags=re.S)
            if s != orig:
                io.open(p, 'w', encoding='utf-8').write(s)
    print('share blocks normalised:', n_share, '| headings fixed:', n_vs)

if __name__ == '__main__':
    main()
