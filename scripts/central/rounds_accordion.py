# -*- coding: utf-8 -*-
"""Accordion by rounds (جولات) for round-based competition pages.

Wraps every «<h2 id="rN">الجولة …</h2>» block into a collapsible section, and
puts a boxes bar above the rounds (round name, match count, state). The current
round (the first with unfinished matches, else the last with results) is open.
#rN links open their round.

Usage: rounds_accordion.py [ROOT] <page>
"""
import re, sys, html, sqlite3

ROOT = '/tmp/gm'
args = sys.argv[1:]
if args and args[0].startswith('/'):
    ROOT = args[0].rstrip('/'); args = args[1:]
PAGE = args[0]
E = html.escape
db = sqlite3.connect('/tmp/central/multi_v3.db')

CSS = """<style id="pv-css">
.pv-card{display:flex;gap:12px;flex-wrap:wrap;background:linear-gradient(90deg,#16233a,#22334f);color:#FFF4E8;border-radius:14px;padding:14px 16px;margin:10px 0 16px}
.pv-k{flex:1;min-width:140px}.pv-k span{display:block;font-size:12px;opacity:.75}.pv-k b{font-size:15px}
.pv-path{display:flex;gap:8px;overflow-x:auto;padding:4px 0 12px;scrollbar-width:thin}
.pv-step{flex:0 0 auto;display:flex;flex-direction:column;gap:2px;min-width:132px;border:2px solid #ccc;border-radius:12px;padding:8px 10px;text-decoration:none;color:#1B2A41;background:#fff}
.pv-step b{font-size:14px}.pv-step small{font-size:11px;color:#6b7280}.pv-step i{font-style:normal;font-size:11px;font-weight:700}
.pv-stg{border:1px solid #e5d5c2;border-radius:12px;margin:10px 0;background:#fff;scroll-margin-top:70px}
.pv-stg>summary{display:flex;justify-content:space-between;gap:10px;cursor:pointer;padding:12px 14px;font-weight:700;font-size:15px;color:#1B2A41}
.pv-stg>summary small{font-weight:400;font-size:12px}
.pv-stg>summary>span::after{content:'\u25be';font-size:12px;color:#6b7280;margin-inline-start:6px}
.pv-stg[open]>summary>span::after{content:'\u25b4'}
.pv-ms{padding:6px 12px 12px}
@media(max-width:760px){.pv-path{flex-wrap:nowrap}.pv-step{min-width:120px}.pv-stg>summary{font-size:14px;padding:11px 12px;gap:8px}}
</style>"""

JS = """<script id="pv-js">(function(){function o(){var m=(location.hash||'').match(/^#(r\\d+)$/);if(!m)return;var d=document.getElementById(m[1]);if(!d||d.tagName!=='DETAILS')return;document.querySelectorAll('details.pv-stg').forEach(function(x){x.open=false});d.open=true;try{d.scrollIntoView({block:'start'})}catch(e){}}document.addEventListener('DOMContentLoaded',o);window.addEventListener('hashchange',o);})();</script>"""


def plural(n, one, few, many):
    if n == 1: return one
    if 3 <= n <= 10: return few
    return many


path = ROOT + '/' + PAGE
h = open(path, encoding='utf8').read()

# collect round headings in order
heads = list(re.finditer(r'<h2[^>]*id="(r\d+)"[^>]*>(.*?)</h2>', h, re.S))
if not heads:
    sys.exit('no round headings in ' + PAGE)

# if already wrapped, unwrap first: strip details/summary around rounds
if '<details class="pv-stg" id="r' in h:
    def unwrap(m):
        inner = m.group(2)
        nm = re.search(r'<summary[^>]*>\s*<span>(.*?)</span>', inner, re.S)
        name = re.sub(r'<[^>]+>', '', nm.group(1)).strip() if nm else ''
        body = inner[inner.find('</summary>') + len('</summary>'):]
        body = re.sub(r'^\s*<div class="pv-ms">', '', body)
        body = re.sub(r'</div>\s*$', '', body.strip())
        return '<h2 id="%s">%s</h2>%s' % (m.group(1), name, body)
    h = re.sub(r'<details class="pv-stg" id="(r\d+)"[^>]*>(.*?)</details>', unwrap, h, flags=re.S)
    h = re.sub(r'<!--pvc-->.*?<!--/pvc-->', '', h, flags=re.S)
    heads = list(re.finditer(r'<h2[^>]*id="(r\d+)"[^>]*>(.*?)</h2>', h, re.S))

rounds = []
spans = []
for i, m in enumerate(heads):
    start, end = m.end(), (heads[i + 1].start() if i + 1 < len(heads) else len(h))
    body = h[start:end]
    total = body.count('class="mc')
    done = body.count('class="mc done"')
    if total == 0:
        ids = [int(x) for x in re.findall(r'href="m-(\d+)\.html"', body)]
        ids = sorted(set(ids))
        total = len(ids)
        if ids:
            q = 'select count(*) from matches where id in (%s) and status=\'finished\'' % ','.join('?' * len(ids))
            done = db.execute(q, ids).fetchone()[0]
    if done == total and total:
        state, col = '\u0627\u0646\u062a\u0647\u062a', '#2e7d32'
    elif done:
        state, col = '\u062c\u0627\u0631\u064a\u0629', '#E8590C'
    else:
        state, col = '', '#6b7280'
    name = re.sub(r'<[^>]+>', '', m.group(2)).strip()
    name = re.sub(r'\s*[\u2013-]\s*\u0645\u0648\u0627\u0639\u064a\u062f \u0648\u0646\u062a\u0627\u0626\u062c\s*$', '', name)
    rounds.append(dict(id=m.group(1), name=name, body=body, total=total, done=done, state=state, col=col))
    spans.append((m.start(), start, end))

cur = None
for r in rounds:
    if r['state'] != '\u0627\u0646\u062a\u0647\u062a':
        cur = r['id']; break
if cur is None:
    cur = rounds[-1]['id']

parts = []
parts.append(h[:spans[0][0]])
for i, r in enumerate(rounds):
    op = ' open' if r['id'] == cur else ''
    st = (r['state'] + ' \u00b7 ') if r['state'] else ''
    parts.append('<details class="pv-stg" id="%s"%s><summary><span>%s</span><small style="color:%s">%s%d %s</small></summary><div class="pv-ms">%s</div></details>' % (
        r['id'], op, E(r['name']), r['col'], st, r['total'],
        plural(r['total'], '\u0645\u0628\u0627\u0631\u0627\u0629', '\u0645\u0628\u0627\u0631\u064a\u0627\u062a', '\u0645\u0628\u0627\u0631\u0627\u0629'),
        r['body'].strip()))
parts.append(h[spans[-1][2]:])
h = ''.join(parts)

bar = ['<div class="pv-path">']
for r in rounds:
    bar.append('<a class="pv-step" href="#%s" style="border-color:%s"><b>%s</b><small>%d %s</small><i style="color:%s">%s</i></a>' % (
        r['id'], r['col'], E(r['name']), r['total'],
        plural(r['total'], '\u0645\u0628\u0627\u0631\u0627\u0629', '\u0645\u0628\u0627\u0631\u064a\u0627\u062a', '\u0645\u0628\u0627\u0631\u0627\u0629'),
        r['col'], E(r['state']) if r['state'] else '&nbsp;'))
bar.append('</div>')
card = ('<div class="pv-card"><div class="pv-k"><span>\u0627\u0644\u062c\u0648\u0644\u0627\u062a</span><b>%d</b></div>'
        '<div class="pv-k"><span>\u0627\u0644\u0645\u0628\u0627\u0631\u064a\u0627\u062a</span><b>%d</b></div></div>') % (len(rounds), sum(r['total'] for r in rounds))
blk = '<!--pvc-->' + CSS + JS + card + '\n'.join(bar) + '<!--/pvc-->'
first = h.find('<details class="pv-stg" id="' + rounds[0]['id'] + '"')
# keep the standings table directly under the bar when the page has one
mst = re.search(r'<h2[^>]*id="standings"', h)
if mst and mst.start() < first:
    first = mst.start()
h = h[:first] + blk + h[first:]
open(path, 'w', encoding='utf8').write(h)
print('%s: %d rounds, open %s' % (PAGE, len(rounds), cur))
