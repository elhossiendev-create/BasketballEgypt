# -*- coding: utf-8 -*-
"""Publish the accepted «ارجع للباسكت» play requests as a public section on the two pages.
Reads the a: records from the basket-directory KV (Cloudflare API), keeps only status=contacted,
and writes first name + area + days + a short note. No phone, no email, nothing else.
Usage: play_requests_block.py   (reads the token from $VAULT or ~/.vault)"""
import json, os, re, html, urllib.request, urllib.parse
E = html.escape
TOK = open(os.environ.get('VAULT', os.path.expanduser('~/.vault')) + '/cloudflare-api-token-basket-egypt-directory-ac90cc/password').read().strip()
ACC = 'abbaf8b8a64822be51b9d7f961efe48a'
DIR = 'c48218ad045b4b6ead01cfdfd3e167af'
ROOT = '/tmp/gm'
B = 'https://api.cloudflare.com/client/v4/accounts/%s/storage/kv/namespaces/%s/' % (ACC, DIR)
H = {'Authorization': 'Bearer ' + TOK}


def items():
    out = []
    ks = json.load(urllib.request.urlopen(urllib.request.Request(B + 'keys?prefix=a%3A&limit=1000', headers=H)))['result']
    for k in ks:
        v = urllib.request.urlopen(urllib.request.Request(B + 'values/' + urllib.parse.quote(k['name'], safe=''), headers=H)).read().decode()
        try:
            out.append(json.loads(v))
        except Exception:
            pass
    return [x for x in out if x.get('status') == 'contacted' and x.get('name')]


def first_name(n):
    return str(n).strip().split()[0]


def areas(s, n=2):
    parts = [p.strip() for p in re.split(r'[،,]', str(s or '')) if p.strip()]
    if not parts or parts[0] in ('كل المناطق',):
        return ''
    return '، '.join(parts[:n]) + ('…' if len(parts) > n else '')


def clip(s, n=90):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    return (s[:n].rstrip() + '…') if len(s) > n else s


def block(rows, en):
    if not rows:
        return ''
    t = 'Play requests accepted' if en else 'طلبات لعب مقبولة'
    sub = ('These players asked to get back into basketball and their request was accepted. '
           'First name only, no contact details.') if en else \
          'لاعبين طلبوا يرجعوا يلعبوا وطلبهم اتقبل. الاسم الأول بس، من غير أي بيانات تواصل.'
    la, ld = ('Area', 'Days') if en else ('المنطقة', 'الأيام')
    h = ["<!--PRS--><section class='prs' data-prs='1' dir='%s'>" % ('ltr' if en else 'rtl')]
    h.append("<style>.prs{max-width:900px;margin:26px auto;padding:0 14px;font-family:inherit}"
             ".prs h2{color:#1B2A41;font-size:22px;margin:0 0 6px}.prs .ps{color:#555;font-size:14px;margin:0 0 14px}"
             ".prs .pl{list-style:none;padding:0;margin:0;display:grid;gap:10px}"
             ".prs .pl li{background:#FFF4E8;border:1px solid #E8590C;border-radius:14px;padding:12px 14px}"
             ".prs .pn{font-weight:800;color:#1B2A41;font-size:17px}"
             ".prs .pm{color:#333;font-size:14px;margin-top:4px;line-height:1.7}"
             ".prs .pm b{color:#8a4a17;font-weight:700}</style>")
    h.append('<h2>%s</h2><p class="ps">%s</p><ul class="pl">' % (E(t), E(sub)))
    for r in rows:
        bits = []
        a = areas(r.get('court_location'))
        if a:
            bits.append('<b>%s:</b> %s' % (la, E(a)))
        d = clip(r.get('days'), 60)
        if d:
            bits.append('<b>%s:</b> %s' % (ld, E(d)))
        note = clip(r.get('notes'))
        if not bits and not note:
            bits = ['(طلب عام — من غير تحديد منطقة أو أيام)' if not en else '(general request — no area or days given)']
        h.append('<li><div class="pn">%s</div><div class="pm">%s%s</div></li>' % (
            E(first_name(r['name'])), ' · '.join(bits), ('<br>' + E(note)) if note else ''))
    h.append('</ul></section><!--/PRS-->')
    return ''.join(h)


rows = sorted(items(), key=lambda x: -x.get('ts', 0))
for rel, en in [('p/return-to-basket.html', False), ('en/p/en-return-to-basket.html', True)]:
    p = os.path.join(ROOT, rel)
    s = open(p, encoding='utf8').read()
    new = block(rows, en)
    if '<!--PRS-->' in s:
        s = re.sub(r'<!--PRS-->.*?<!--/PRS-->', new, s, count=1, flags=re.S)
    elif new and '<div class="nsh">' in s:
        s = s.replace('<div class="nsh">', new + '<div class="nsh">', 1)
    else:
        print('skip', rel)
        continue
    open(p, 'w', encoding='utf8').write(s)
    print('wrote', rel, len(rows), 'rows')
