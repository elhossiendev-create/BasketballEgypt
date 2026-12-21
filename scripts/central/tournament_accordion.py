# -*- coding: utf-8 -*-
"""Accordion + stage path bar for a merged tournament page (the c-u14-girls.html look).

Turns the «المباريات والنتائج» part of a tournament page into one collapsible
section per stage, and adds the boxes bar above it (stage name, team count,
match count, state). The current stage (the one with unfinished matches, else
the first) is open; the rest are closed. A #st<id> link opens its section.

Idempotent: re-running rebuilds both the bar and the sections from the page
itself and the DB.

Usage: tournament_accordion.py [ROOT] <page> <tournament_id>
       tournament_accordion.py /tmp/gm p/c-cairo-u20-girls.html 15
"""
import sqlite3, re, sys, html

ROOT = '/tmp/gm'
args = sys.argv[1:]
if args and args[0].startswith('/'):
    ROOT = args[0].rstrip('/'); args = args[1:]
PAGE, TID = args[0], int(args[1])
DB = '/tmp/central/multi_v3.db'
R = ROOT
E = html.escape

CSS = """<style id="pv-css">
.pv-card{display:flex;gap:12px;flex-wrap:wrap;background:linear-gradient(90deg,#16233a,#22334f);color:#FFF4E8;border-radius:14px;padding:14px 16px;margin:10px 0 16px}
.pv-k{flex:1;min-width:140px}.pv-k span{display:block;font-size:12px;opacity:.75}.pv-k b{font-size:15px}
.pv-path{display:flex;gap:8px;overflow-x:auto;padding:4px 0 12px;scrollbar-width:thin}
.pv-step{flex:0 0 auto;display:flex;flex-direction:column;gap:2px;min-width:150px;border:2px solid #ccc;border-radius:12px;padding:8px 10px;text-decoration:none;color:#1B2A41;background:#fff}
.pv-step b{font-size:14px}.pv-step small{font-size:11px;color:#6b7280}.pv-step i{font-style:normal;font-size:11px;font-weight:700}
.pv-stg{border:1px solid #e5d5c2;border-radius:12px;margin:10px 0;background:#fff;scroll-margin-top:70px}
.pv-stg>summary{display:flex;justify-content:space-between;gap:10px;cursor:pointer;padding:12px 14px;font-weight:700;font-size:15px;color:#1B2A41}
.pv-stg>summary small{font-weight:400;font-size:12px}
.pv-stg>summary>span::after{content:'▾';font-size:12px;color:#6b7280;margin-inline-start:6px}
.pv-stg[open]>summary>span::after{content:'▴'}
.pv-ms{padding:6px 12px 12px}
@media(max-width:760px){.pv-path{flex-wrap:nowrap}.pv-step{min-width:132px}.pv-stg>summary{font-size:14px;padding:11px 12px;gap:8px}.pv-ms .mc small{font-size:11px}}
</style>"""

JS = """<script id="pv-js">(function(){function o(){var m=(location.hash||'').match(/^#(st\\d+)$/);if(!m)return;var d=document.getElementById(m[1]);if(!d)return;document.querySelectorAll('details.pv-stg').forEach(function(x){x.open=false});d.open=true;try{d.scrollIntoView({block:'start'})}catch(e){}}document.addEventListener('DOMContentLoaded',o);window.addEventListener('hashchange',o);})();</script>"""


def plural(n, one, few, many):
    if n == 1: return one
    if 3 <= n <= 10: return few
    return many


db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row

stages = []
for st in db.execute("SELECT id,name_ar,ordinal FROM stages WHERE tournament_id=? ORDER BY ordinal,id", (TID,)):
    rows = db.execute("SELECT team_a_id,team_b_id,status FROM matches WHERE stage_id=?", (st['id'],)).fetchall()
    if not rows:
        continue
    total = len(rows)
    fin = sum(1 for r in rows if r['status'] == 'finished')
    teams = {r['team_a_id'] for r in rows} | {r['team_b_id'] for r in rows}
    teams.discard(None)
    if fin == total:
        state, col = 'انتهت', '#2e7d32'
    elif fin:
        state, col = 'جارية', '#E8590C'
    else:
        state, col = '', '#6b7280'
    stages.append(dict(id=st['id'], name=st['name_ar'], total=total, fin=fin,
                       teams=len(teams), state=state, col=col, ord=st['ordinal'] or 0))
def rank(nm):
    t = nm.replace('ال', '', 1) if nm.startswith('ال') else nm
    if 'التمهيدي' in nm: return 5
    if 'الثاني' in nm and 'قبل' not in nm: return 20
    if 'الثالث' in nm: return 30
    if 'الرابع' in nm: return 40
    if 'قبل النهائي' in nm: return 60
    if 'المجمعة' in nm: return 65
    if 'النهائي' in nm: return 70
    if 'تحديد المراكز' in nm or 'المراكز' in nm: return 90
    if 'الأول' in nm or 'الاول' in nm: return 10
    return 50

stages.sort(key=lambda s: (rank(s['name']), s.get('ord', 0)))

if not stages:
    sys.exit('no stages with matches for tournament %s' % TID)

# the open-by-default stage: the current one, else the first
cur = None
for s in stages:
    if s['state'] == 'جارية':
        cur = s['id']; break
if cur is None:
    cur = stages[0]['id']

path = R + '/' + PAGE
h = open(path, encoding='utf8').read()

# ---------- read the existing stage blocks ----------
m = re.search(r'<h2[^>]*>\s*المباريات والنتائج\s*</h2>', h)
if not m:
    sys.exit('results heading not found in ' + PAGE)
i0, after = m.start(), m.end()
j1 = h.find('<p class="dt"', after)
if j1 == -1:
    j1 = h.find('<h2', after)
if j1 == -1:
    j1 = len(h)
segment = h[after:j1]

blocks = []  # [(stage_id_or_None, name, body_html)]
if '<details class="pv-stg"' in segment:
    for dm in re.finditer(r'<details class="pv-stg"[^>]*id="st(\d+)"[^>]*>(.*?)</details>', segment, re.S):
        sid = int(dm.group(1))
        inner = dm.group(2)
        nm = re.search(r'<summary[^>]*>\s*<span>(.*?)</span>', inner, re.S)
        name = re.sub(r'<[^>]+>', '', nm.group(1)).strip() if nm else ''
        body = inner[inner.find('</summary>') + len('</summary>'):]
        body = re.sub(r'^\s*<div class="pv-ms">', '', body)
        body = re.sub(r'</div>\s*$', '', body.strip())
        blocks.append((sid, name, body))
else:
    parts = re.split(r'<h3[^>]*>(.*?)</h3>', segment, flags=re.S)
    lead = parts[0]
    if lead.strip():
        blocks.append((None, '', lead))
    for k in range(1, len(parts), 2):
        name = re.sub(r'<[^>]+>', '', parts[k]).strip()
        blocks.append((None, name, parts[k + 1]))

# map blocks to stage rows by name, then by order
byname = {s['name']: s for s in stages}
order = [s for s in stages]
out, used = [], set()
for sid, name, body in blocks:
    s = None
    if sid and sid in {x['id'] for x in stages}:
        s = [x for x in stages if x['id'] == sid][0]
    elif name in byname and byname[name]['id'] not in used:
        s = byname[name]
    else:
        for cand in order:
            if cand['id'] not in used:
                s = cand; break
    if s is None:
        out.append((None, name, body)); continue
    used.add(s['id'])
    out.append((s, name or s['name'], body))

# order the sections by the stage order (name-based), not by match dates
out.sort(key=lambda x: (rank(x[0]['name']) if x[0] else 999))

# ---------- build the new HTML ----------
def state_txt(s):
    bits = []
    if s['state']:
        bits.append(s['state'])
    bits.append('%d %s' % (s['teams'], plural(s['teams'], 'فريق', 'فرق', 'فريقًا')))
    bits.append('%d %s' % (s['total'], plural(s['total'], 'مباراة', 'مباريات', 'مباراة')))
    return ' · '.join(bits)


# Owner rule (22 Dec 2026): the bar may only link stages that this page actually shows — a step with no
# section under it is a dead anchor. Pages built by cairo_comp_gen may carry only some of a tournament's
# stages (the rest live on the competition page), so the bar follows the sections, not the DB alone.
shown = [x[0] for x in out if x[0] is not None]
if not shown:
    shown = stages
bar = ['<div class="pv-path">']
for s in shown:
    bar.append('<a class="pv-step" href="#st%d" style="border-color:%s"><b>%s</b><small>%d %s · %d %s</small><i style="color:%s">%s</i></a>' % (
        s['id'], s['col'], E(s['name']),
        s['teams'], plural(s['teams'], 'فريق', 'فرق', 'فريقًا'),
        s['total'], plural(s['total'], 'مباراة', 'مباريات', 'مباراة'),
        s['col'], E(s['state']) if s['state'] else '&nbsp;'))
bar.append('</div>')
barhtml = '\n'.join(bar)

card = ('<div class="pv-card"><div class="pv-k"><span>البطولة</span><b>%s</b></div>'
        '<div class="pv-k"><span>المراحل</span><b>%d</b></div>'
        '<div class="pv-k"><span>المباريات</span><b>%d</b></div></div>') % (
    E(db.execute("SELECT name_ar FROM tournaments WHERE id=?", (TID,)).fetchone()[0]),
    len(shown), sum(s['total'] for s in shown))

newseg = []
for s, name, body in out:
    if s is None:
        newseg.append(body)
        continue
    op = ' open' if s['id'] == cur else ''
    newseg.append('<details class="pv-stg" id="st%d"%s><summary><span>%s</span><small style="color:%s">%s</small></summary><div class="pv-ms">%s</div></details>' % (
        s['id'], op, E(name), s['col'], E(state_txt(s)), body.strip()))
newseg = '\n'.join(newseg)

h = h[:after] + newseg + h[j1:]

# ---------- card + bar above the results heading ----------
anchor = '<span id="results"></span>'
if anchor not in h:
    sys.exit('results anchor not found in ' + PAGE)
blk = '<!--pvc-->' + CSS + JS + card + barhtml + '<!--/pvc-->'
h = re.sub(r'<!--pvc-->.*?<!--/pvc-->', '', h, flags=re.S)
h = h.replace(anchor, anchor + blk, 1)

open(path, 'w', encoding='utf8').write(h)
print('%s: %d stages on page (of %d in the tournament), open st%d, %d matches' % (PAGE, len(shown), len(stages), cur, sum(s['total'] for s in shown)))
