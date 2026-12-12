# -*- coding: utf-8 -*-
"""Refresh the Alexandria U20 girls second-round block (stwrap data-st=243) on s-alexandria-u20.html
from the DB: standings of group 279 + every stage-243 match with its result. Idempotent.
Usage: alex_u20g_st243_refresh.py ROOT"""
import sqlite3, sys, re, html
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
p=ROOT+'/p/s-alexandria-u20.html'
s=open(p,encoding='utf-8').read()
i=s.find('<div class="stwrap" data-st="243"')
assert i>0
depth=0; j=i
rx=re.compile(r'<div\b|</div>')
while j<len(s):
    m=rx.search(s,j)
    if not m: break
    depth += 1 if m.group(0)=='<div' else -1
    j=m.end()
    if depth==0: break
old=s[i:j]
# keep the club links the page already uses
links={}
for m in re.finditer(r'<a class="tl" href="([^"]+)">([^<]+)</a>',old):
    links[m.group(2).strip()]=m.group(1)
rows=db.execute("""select st.rank,t.name_ar,st.played,st.wins,st.losses,st.pf,st.pa,st.diff,st.pts
                   from standings st join teams t on t.id=st.team_id where st.group_id=279 order by st.rank""").fetchall()
out=['<div class="stwrap" data-st="243" id="st243">',
     '<h2 style="margin:14px 0 2px;color:#1B2A41">الدورة المجموعة الثانية (شابات تحت 20)</h2>',
     '<p style="font-size:14px;color:#666;margin:0 0 8px">الترتيب محسوب من النتائج المسجّلة على الموقع بعد ماتشات ١١ ديسمبر ٢٠٢٦: فوز 2 نقطة، خسارة 1.</p>',
     '<div style="overflow-x:auto"><table class="stt" style="width:100%;border-collapse:collapse;font-size:12px;table-layout:fixed"><thead><tr>'
     '<th style="width:6%">#</th><th style="width:30%">الفريق</th><th>لعب</th><th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفرق</th><th>النقاط</th></tr></thead><tbody>']
for r in rows:
    href=links.get(r['name_ar'])
    team='<a class="tl" href="%s">%s</a>'%(href,E(r['name_ar'])) if href else E(r['name_ar'])
    diff='‎%s%d‎'%('+' if r['diff']>0 else '', r['diff'])
    out.append('<tr><td>%d</td><td class="t">%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%s</td><td class="pt">%d</td></tr>'
               %(r['rank'],team,r['played'],r['wins'],r['losses'],r['pf'],r['pa'],diff,r['pts']))
out.append('</tbody></table></div><h3 style="margin:14px 0 6px;color:#E8590C">مباريات المرحلة</h3>'
           '<div style="overflow-x:auto"><table class="stt" style="width:100%;border-collapse:collapse;font-size:12px;table-layout:fixed">'
           '<thead><tr><th>التاريخ</th><th>المباراة</th><th>النتيجة</th><th>الملعب</th></tr></thead><tbody>')
for m in db.execute("""select m.id,m.match_date,m.score_a,m.score_b,m.status,ta.name_ar a,tb.name_ar b,v.name_ar vn
                       from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                       left join venues v on v.id=m.venue_id where m.stage_id=243 order by m.match_date,m.match_time,m.id"""):
    sc='<b>‎%d-%d‎</b>'%(m['score_a'],m['score_b']) if m['score_a'] is not None else 'لم تُلعب بعد'
    out.append('<tr><td>%s</td><td class="t">%s ضد %s</td><td>%s</td><td>%s</td></tr>'
               %(E(m['match_date'] or ''),E(m['a']),E(m['b']),sc,E(m['vn'] or '')))
out.append('</tbody></table></div><p><a href="g-279.html">صفحة المجموعة كاملة ←</a></p></div>')
new=''.join(out)
if new==old:
    print('block unchanged'); sys.exit()
s=s[:i]+new+s[j:]
open(p,'w',encoding='utf-8').write(s)
print('block refreshed: standings',len(rows),'matches',db.execute("select count(*) from matches where stage_id=243").fetchone()[0])
