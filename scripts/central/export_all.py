# -*- coding: utf-8 -*-
"""Export a tournament from a schema_v3 SQLite file to CSV, XLSX and Arabic RTL PDF. Reads only."""
import sqlite3,sys,os,csv,html,subprocess
import openpyxl
from openpyxl.styles import Font,PatternFill,Alignment
db,tid,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True)
n=sqlite3.connect(db)
tn=n.execute('select name_ar from tournaments where id=?',(tid,)).fetchone()[0]
STAT={'finished':'منتهية','scheduled':'قادمة','postponed':'مؤجلة','cancelled':'ملغاة'}
M=n.execute('''select st.ordinal,st.name_ar,coalesce(g.name_ar,''),m.match_date,coalesce(m.match_time,''),coalesce(v.name_ar,''),coalesce(ta.name_ar,m.slot_a),coalesce(tb.name_ar,m.slot_b),m.score_a,m.score_b,m.status,m.is_walkover
 from matches m join stages st on st.id=m.stage_id left join groups g on g.id=m.group_id left join teams ta on ta.id=m.team_a_id left join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id
 where m.tournament_id=? order by st.ordinal,st.id,g.ordinal,m.match_date is null,m.match_date,m.match_time,m.id''',(tid,)).fetchall()
S=n.execute('''select st.ordinal,st.name_ar,g.name_ar,s.rank,t.name_ar,s.played,s.wins,s.losses,s.pf,s.pa,s.diff,s.pts from standings s join groups g on g.id=s.group_id join stages st on st.id=g.stage_id join teams t on t.id=s.team_id where st.tournament_id=? order by st.ordinal,st.id,g.ordinal,s.rank''',(tid,)).fetchall()
D=n.execute('''select coalesce(g.name_ar,''),coalesce(t.name_ar,''),case d.field when 'pts' then 'النقاط' else d.field end,d.published_value,d.computed_value,d.reason from published_differences d left join groups g on g.id=d.group_id left join teams t on t.id=d.team_id where d.tournament_id=?''',(tid,)).fetchall()
hm=['المرحلة','المجموعة','التاريخ','الوقت','الملعب','الفريق الأول','الفريق الثاني','نتيجة الأول','نتيجة الثاني','الحالة','فوز بالانسحاب']
hs=['المرحلة','المجموعة','المركز','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط']
hd=['المجموعة','الفريق','الحقل','المنشور','المحسوب','السبب']
rows_m=[[r[1],r[2],r[3] or '',r[4],r[5],r[6],r[7],'' if r[8] is None else r[8],'' if r[9] is None else r[9],STAT[r[10]],'نعم' if r[11] else ''] for r in M]
rows_s=[[r[1],r[2]]+list(r[3:]) for r in S]
for name,h,rows in (('matches',hm,rows_m),('standings',hs,rows_s),('differences',hd,[list(r) for r in D])):
    with open('%s/%s.csv'%(out,name),'w',encoding='utf-8-sig',newline='') as f: w=csv.writer(f); w.writerow(h); w.writerows(rows)
wb=openpyxl.Workbook(); wb.remove(wb.active)
for name,title,h,rows in (('matches','المباريات',hm,rows_m),('standings','الترتيب',hs,rows_s),('differences','فروق عن المنشور',hd,[list(r) for r in D])):
    ws=wb.create_sheet(title); ws.sheet_view.rightToLeft=True; ws.append(h)
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1B2A41'); c.alignment=Alignment(horizontal='center')
    for r in rows: ws.append(r)
    for i,col in enumerate(ws.columns): ws.column_dimensions[col[0].column_letter].width=min(60,max(10,max(len(str(c.value or '')) for c in col)+2))
    ws.freeze_panes='A2'
wb.save(out+'/export.xlsx')
E=html.escape
def tbl(h,rows,cls=''): return '<table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'%(cls,''.join('<th>%s</th>'%E(x) for x in h),''.join('<tr>%s</tr>'%''.join('<td>%s</td>'%E(str(x)) for x in r) for r in rows))
parts=['<html dir="rtl" lang="ar"><head><meta charset="utf-8"><style>@page{size:A4;margin:12mm}html{direction:rtl}body{margin:0;width:100%;font-family:"Noto Naskh Arabic","DejaVu Sans",sans-serif;color:#1B2A41;font-size:12px}h1{background:#1B2A41;color:#fff;padding:10px;border-bottom:4px solid #E8590C}h2{color:#E8590C;margin:14px 0 4px;page-break-after:avoid}h3{background:#FFF4E8;padding:4px 8px;margin:10px 0 4px;page-break-after:avoid}table{width:100%;border-collapse:collapse;margin-bottom:8px;page-break-inside:auto}tr{page-break-inside:avoid}th{background:#eee}th,td{border:1px solid #bbb;padding:3px 5px;text-align:right}.note{background:#FFF4E8;border:1px solid #E8590C;padding:8px;margin:10px 0}</style></head><body>']
parts.append('<h1>%s</h1><p>تقرير من النظام المركزي (نسخة تجريبية). الفوز نقطتان والخسارة نقطة والانسحاب صفر.</p>'%E(tn))
if D:
    parts.append('<div class="note"><b>ملاحظات: فروق عن الجدول المنشور</b>'+''.join('<p>%s | %s | %s: المنشور %s والمحسوب %s. %s</p>'%(E(a),E(b),E(c),E(str(d_)),E(str(e)),E(f)) for a,b,c,d_,e,f in D)+'</div>')
parts.append('<h2>الترتيب</h2>'); cur=None
for r in S:
    k=(r[1],r[2])
    if k!=cur:
        if cur: parts.append('</tbody></table>')
        parts.append('<h3>%s: %s</h3><table><thead><tr>%s</tr></thead><tbody>'%(E(r[1]),E(r[2]),''.join('<th>%s</th>'%x for x in ['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط']))); cur=k
    parts.append('<tr>%s</tr>'%''.join('<td>%s</td>'%E(str(x)) for x in r[3:]))
parts.append('</tbody></table><h2>المباريات</h2>'); cur=None
for r in rows_m:
    k=(r[0],r[1])
    if k!=cur:
        if cur: parts.append('</tbody></table>')
        parts.append('<h3>%s %s</h3><table><thead><tr>%s</tr></thead><tbody>'%(E(r[0]),E(r[1]),''.join('<th>%s</th>'%x for x in ['التاريخ','الوقت','الملعب','الفريق الأول','نتيجته','نتيجته','الفريق الثاني','الحالة']))); cur=k
    st=r[9]+(' (فوز بالانسحاب)' if r[10] else '')
    parts.append('<tr>%s</tr>'%''.join('<td>%s</td>'%E(str(x)) for x in [r[2],r[3],r[4],r[5],r[7],r[8],r[6],st]))
parts.append('</tbody></table></body></html>')
open(out+'/report.html','w',encoding='utf-8').write(''.join(parts))
subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--no-pdf-header-footer','--user-data-dir=/tmp/cdp-pdf','--print-to-pdf='+out+'/report.pdf','file://'+os.path.abspath(out+'/report.html')],check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
print('exported',len(M),'matches',len(S),'standings rows',len(D),'differences ->',sorted(os.listdir(out)))
