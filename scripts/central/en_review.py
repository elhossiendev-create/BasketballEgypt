# -*- coding: utf-8 -*-
import sqlite3,en_fix,collections,sys
from openpyxl import Workbook
c=sqlite3.connect('/tmp/central/multi_v3.db')
rows=c.execute("select b.kind,b.id,b.name_ar,a.name_en,b.name_en,b.status from names_en b left join names_en_v1 a on a.kind=b.kind and a.id=b.id order by b.kind,b.name_ar,b.id").fetchall()
grp=collections.defaultdict(set)
for k,i,ar,old,new,st in rows: grp[(k,new)].add(ar)
KN={'club':'نادي','team':'فريق','venue':'ملعب/صالة','tournament':'بطولة'}
out=[]
for k,i,ar,old,new,st in rows:
    old=old or ''
    if old==new: ch='keep';why='سليم، من غير تغيير'
    elif len(grp[(k,new)])>1: ch='unify';why='كتابات عربية مختلفة لنفس الاسم، اتوحدت في اسم إنجليزي واحد'
    else:
        ch='fix'
        why='ترجمة حرفية اتبدلت باسم إنجليزي مفهوم' if st in('fix','check') else 'توحيد الشكل (A/B بدون أقواس / تصحيح إملاء)'
    if k=='tournament' and ch!='keep': why='مصطلحات موحدة: Championship / Region / U14 Girls / Boys / Fixtures Only'
    if k=='venue' and ch!='keep' and new.endswith(('Court','Hall','Youth Center','Club')): why='مصطلح موحد: Court / Hall / Youth Center / Club'
    if st=='check': ap='needs checking';why+=' | الاسم نفسه محتاج تأكيد منك'
    else: ap='approved'
    out.append([KN[k],i,ar,old,new,ch,why,ap])
wb=Workbook();ws=wb.active;ws.title='all';ws.sheet_view.rightToLeft=True
H=['النوع','ID (ثابت)','الاسم العربي (من غير تغيير)','الإنجليزي الحالي','الإنجليزي المعتمد','نوع التغيير','السبب','الحالة']
ws.append(H)
for r in out: ws.append(r)
w2=wb.create_sheet('needs checking');w2.sheet_view.rightToLeft=True;w2.append(['الاسم العربي','الإنجليزي المقترح','النوع','عدد السجلات'])
seen={}
for r in out:
    if r[7]=='needs checking': seen.setdefault((r[2],r[4]),[r[0],0]);seen[(r[2],r[4])][1]+=1
for (a,e),(k,n) in sorted(seen.items()): w2.append([a,e,k,n])
for w in (ws,w2):
    for col in 'ABCDEFGH': w.column_dimensions[col].width=34 if col in 'CDEG' else 16
wb.save('/downloads/en-names-review.xlsx')
print(len(out),collections.Counter(r[5] for r in out),collections.Counter(r[7] for r in out),len(seen))
for (a,e),(k,n) in sorted(seen.items()):print(a,'=>',e)
