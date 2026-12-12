# -*- coding: utf-8 -*-
"""Premier B women (t52): week-10 fixtures from the federation posters (no date, time or venue printed),
rendered as a marker block on c-premier-b-women.html, and drop the stale week-9 duplicate cards.
Idempotent. Usage: prembw_week10.py ROOT"""
import sqlite3, sys, re, html, os
ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
E = html.escape
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
G = {221:'المجموعة الأولى', 222:'المجموعة الثانية'}
TH='border:1px solid #bbb;padding:4px;background:#eee'; TD='border:1px solid #bbb;padding:4px'
rows = db.execute("""select m.id,m.group_id,ta.name_ar a,tb.name_ar b from matches m
                     join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                     where m.tournament_id=52 and m.status='scheduled' and m.match_date is null
                     order by m.group_id, m.id""").fetchall()
out=['<!--PBW10--><h2 style="color:#1B2A41;margin:16px 0 6px">مباريات الأسبوع 10 — الممتاز (ب) سيدات</h2>',
     '<p style="font-size:13px;color:#555">المواعيد من جداول الاتحاد. البوستر مافيهوش تاريخ ولا وقت ولا ملعب لأي مباراة، فمكتوب «غير معلن» لحد ما تُعلن.</p>',
     '<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><thead><tr>'
     + ''.join('<th style="%s">%s</th>'%(TH,h) for h in ('المجموعة','المباراة','الموعد')) + '</tr></thead><tbody>']
for r in rows:
    out.append('<tr>'+''.join('<td style="%s">%s</td>'%(TD,E(v)) for v in (G.get(r['group_id'],''),'%s × %s'%(r['a'],r['b']),'غير معلن'))+'</tr>')
out.append('</tbody></table></div><!--/PBW10-->')
BLOCK=''.join(out)
p=ROOT+'/p/c-premier-b-women.html'
s=open(p,encoding='utf-8').read()
if '<!--PBW10-->' in s:
    s=re.sub(r'<!--PBW10-->.*?<!--/PBW10-->', lambda m: BLOCK, s, flags=re.S); state='updated'
else:
    anchor='<h2 style="color:#1B2A41;margin:16px 0 6px">مباريات الممتاز (ب) سيدات</h2>'
    assert anchor in s
    s=s.replace(anchor, anchor+BLOCK, 1); state='inserted'
# drop the deleted duplicate cards
removed=[]
for mid in (4624,4625,4626,4628):
    pat=re.compile(r'<div class="mc" data-mu="m-%d\.html">.*?(?=<div class="mc"|<h2|</div></div>|$)'%mid, re.S)
    if pat.search(s):
        s=pat.sub('',s,count=1); removed.append(mid)
open(p,'w',encoding='utf-8').write(s)
print('block',state,'fixtures',len(rows),'cards removed',removed)
