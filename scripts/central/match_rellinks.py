# -*- coding: utf-8 -*-
"""Internal links: add a block of six sibling matches (same tournament) to match pages.
Usage: match_rellinks.py ROOT [limit]
Picks match pages that have no block yet, fewest inbound links first.
Idempotent: <!--RELLINKS--> ... <!--/RELLINKS-->.
"""
import glob, html, io, json, os, re, sqlite3, sys
R = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/') + '/'
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 250
E = html.escape
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
M = {}
for r in db.execute("""select m.id,m.tournament_id,m.stage_id,m.match_date,m.status,m.score_a,m.score_b,
    ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id"""):
    M[r['id']] = dict(r)
all_files = {int(re.search(r'm-(\d+)\.html', f).group(1)): f for f in glob.glob(R + 'p/m-*.html')}
done = {f for f in all_files.values() if '<!--RELLINKS-->' in io.open(f, encoding='utf-8').read()}
try: inbound = json.load(io.open('/tmp/inbound_after.json'))
except Exception: inbound = {}
todo = sorted([i for i, f in all_files.items() if f not in done], key=lambda i: inbound.get(all_files[i], 0))
def block(mid):
    me = M.get(mid)
    if not me: return ''
    pool = [m for m in M.values() if m['id'] != mid and m['id'] in all_files]
    sib = [m for m in pool if m['tournament_id'] == me['tournament_id']]
    if len(sib) < 3:  # small competition: widen to the same stage, then to the nearest dates overall
        sib = [m for m in pool if m['stage_id'] == me['stage_id']] or sib
    if len(sib) < 3:
        sib = sorted(pool, key=lambda m: abs((m['match_date'] or '') < (me['match_date'] or '')))[:12]
    # prefer siblings that are themselves short of inbound links, then the same stage, then nearby dates
    sib.sort(key=lambda m: (inbound.get(all_files.get(m['id'], ''), 0) >= 3,
                            m['stage_id'] != me['stage_id'], m['match_date'] or '', m['id']))
    sib = sib[:6]
    if not sib: return ''
    lis = ''
    for m in sib:
        sc = ''
        if m['status'] == 'finished' and m['score_a'] is not None: sc = ' — <b>%d-%d</b>' % (m['score_a'], m['score_b'])
        lis += '<li><a href="m-%d.html">%s × %s</a> · %s%s</li>' % (m['id'], E(m['an']), E(m['bn']), m['match_date'] or '', sc)
    return ('<!--RELLINKS--><h2>مباريات تانية في نفس البطولة</h2><ul style="line-height:1.9">%s</ul>'
            '<p><a href="matches.html">كل المباريات</a> · <a href="results.html">النتائج</a></p><!--/RELLINKS-->') % lis
n = 0; touched = []
for mid in todo:
    if n >= LIMIT: break
    f = all_files[mid]; s = io.open(f, encoding='utf-8').read(); b = block(mid)
    if not b: continue
    anchor = s.find('<style data-socftr')
    if anchor < 0: anchor = s.find('<footer')
    s = (s[:anchor] + b + s[anchor:]) if anchor > 0 else s.replace('</body>', b + '</body>', 1)
    io.open(f, 'w', encoding='utf-8').write(s); n += 1; touched.append(f)
json.dump(touched, io.open('/tmp/batch_last.json', 'w'))
print('pages updated:', n, '| remaining without block:', len(todo) - n)
