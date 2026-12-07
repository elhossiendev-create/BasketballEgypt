# -*- coding: utf-8 -*-
"""English placement-matches block for the Cairo U14 girls page, from the DB. Idempotent (marker block).
Usage: stage_final_en.py [ROOT] [page] [TID]"""
import sqlite3, sys, re, html, datetime
ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAGE = ROOT + '/en/p/' + (sys.argv[2] if len(sys.argv) > 2 else 'en-c-u14-girls.html')
TID = int(sys.argv[3]) if len(sys.argv) > 3 else 3
DB = '/tmp/central/multi_v3.db'
E = html.escape
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
EN = {(r['kind'], r['id']): r['name_en'] for r in c.execute("select kind,id,name_en from names_en where name_en is not null and name_en!=''")}
rows = [dict(r) for r in c.execute("""
 select m.id,m.match_date,m.match_time,m.score_a,m.score_b,m.notes,m.status,
        ta.id ta,ta.name_ar a,tb.id tb,tb.name_ar b
 from matches m join stages s on s.id=m.stage_id
 join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
 where s.name_ar like 'مرحلة تحديد المراكز%' and m.tournament_id=? and m.status!='cancelled'
 order by m.match_date,m.match_time,m.id""", (TID,))]
def en(tid, ar):
    return EN.get(('team', tid)) or EN.get(('club', tid)) or ar
def part(n):
    n = n or ''
    return '1-4' if ('الأول' in n and 'الرابع' in n) else ('5-8' if 'الخامس' in n else '?')
def rows_html(bp):
    out = ''
    for r in rows:
        if part(r['notes']) != bp: continue
        d = datetime.date.fromisoformat(r['match_date'])
        ds = d.strftime('%-d %B %Y')
        t = datetime.datetime.strptime(r['match_time'][:5], '%H:%M').strftime('%-I:%M %p')
        a, b = E(en(r['ta'], r['a'])), E(en(r['tb'], r['b']))
        if r['score_a'] is not None and r['score_b'] is not None:
            sc = '%d-%d' % (r['score_a'], r['score_b'])
        else:
            sc = 'not played yet'
        out += ('<tr><td style="padding:7px 6px;border-top:1px solid #f2d9bf">%s</td>'
                '<td style="padding:7px 6px;border-top:1px solid #f2d9bf">%s</td>'
                '<td style="padding:7px 6px;border-top:1px solid #f2d9bf">%s v %s</td>'
                '<td style="padding:7px 6px;border-top:1px solid #f2d9bf">%s</td></tr>') % (ds, t, a, b, sc)
    return out
blk = ('<!--FINALSTAGEEN--><h2 id="st-final">Cairo region finals: placement matches</h2>'
 '<p>These are placement matches, not the title match. Source: the Cairo region finals poster. '
 'The third-place result is from Cairo Basketball\'s official Facebook page (7 December 2026). '
 'The title match result is not published here until it is confirmed. '
 '<a href="../../p/s-cairo-u14g.html">Standings for places 1-4 and 5-8 (Arabic)</a>.</p>'
 '<h3 style="margin:22px 0 6px;color:#1B2A41">Places 1-4</h3>'
 '<table class="fin" style="width:100%%;border-collapse:collapse;margin:6px 0 10px"><thead><tr><th style="padding:8px 6px;text-align:left;background:#1B2A41!important;color:#fff!important">Date</th><th style="padding:8px 6px;text-align:left;background:inherit!important;color:inherit!important">Time</th><th style="padding:8px 6px;text-align:left;background:inherit!important;color:inherit!important">Match</th><th style="padding:8px 6px;text-align:left;background:inherit!important;color:inherit!important">Score</th></tr></thead><tbody>%s</tbody></table>'
 '<hr style="border:none;border-top:1px solid #1B2A41;opacity:.18;margin:26px 0 0">'
 '<h3 style="margin:22px 0 6px;color:#E8590C">Places 5-8</h3>'
 '<table class="fin" style="width:100%%;border-collapse:collapse;margin:6px 0 10px"><thead><tr><th style="padding:8px 6px;text-align:left;background:#E8590C!important;color:#fff!important">Date</th><th style="padding:8px 6px;text-align:left;background:inherit!important;color:inherit!important">Time</th><th style="padding:8px 6px;text-align:left;background:inherit!important;color:inherit!important">Match</th><th style="padding:8px 6px;text-align:left;background:inherit!important;color:inherit!important">Score</th></tr></thead><tbody>%s</tbody></table>'
 '<!--/FINALSTAGEEN-->') % (rows_html('1-4'), rows_html('5-8'))
s = open(PAGE, encoding='utf-8').read()
s = re.sub(r'<!--FINALSTAGEEN-->.*?<!--/FINALSTAGEEN-->', '', s, flags=re.S)
anchor = "<div class='post-bottom'"
if anchor not in s:
    raise SystemExit('anchor missing')
s = s.replace(anchor, blk + anchor, 1)
open(PAGE, 'w', encoding='utf-8').write(s)
print('EN finals block added:', len(rows), 'matches')
