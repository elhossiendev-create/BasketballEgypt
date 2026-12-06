# -*- coding: utf-8 -*-
"""Export matches + standings from central.db to Excel (.xlsx, RTL, Arabic headers) and CSV. Pilot: Giza."""
import sqlite3,os,csv,collections,sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/exports'; os.makedirs(OUT,exist_ok=True)
db=sqlite3.connect(HERE+'/central.db')
lab=dict(db.execute('select id,label_ar from age_groups')); comp=dict(db.execute('select id,age_group_id from competitions'))
name=dict(db.execute('select id,name_ar from teams'))
ST={'finished':'انتهت','scheduled':'لم تُلعب بعد','postponed':'مؤجلة','live':'مباشرة','cancelled':'ملغاة'}
WD=['الإثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
import datetime as dt
def dfmt(iso): d=dt.date.fromisoformat(iso); return '%s %02d/%02d/%d'%(WD[d.weekday()],d.day,d.month,d.year)
H_M=['الفئة','المرحلة','التاريخ','الوقت','الملعب (الكورت)','المكان','الفريق الأول','الفريق الثاني','نقاط الأول','نقاط الثاني','الحالة','ملاحظة','المعرّف']
rows=[]
for r in db.execute('''select m.competition_id,s.name_ar,m.match_date,m.match_time,m.court,m.venue,m.team_a_label,m.team_b_label,m.score_a,m.score_b,m.status,m.result_missing,m.walkover,m.id
  from matches m join stages s on s.id=m.stage_id join age_groups a on a.id=substr(m.competition_id,4) order by a.age,a.gender,s.ordinal,m.match_date,m.match_time,m.id'''):
    cid,stg,d,t,court,venue,la,lb,pa,pb,st,rm,wo,mid=r
    note=[]; 
    if rm: note.append('لم تُضف النتيجة بعد')
    if wo: note.append('فوز بالانسحاب (20-0)')
    rows.append([lab[comp[cid]],stg,dfmt(d),t or '',court or '',venue or 'يُعلن لاحقاً',la,lb,pa,pb,ST[st],'، '.join(note),mid])
# standings computed from the matches (site rule: win 2, loss 1)
H_S=['الفئة','المرحلة','الترتيب','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط']
srows=[]
q=db.execute('''select m.competition_id,s.name_ar,s.ordinal,m.team_a,m.team_b,m.team_a_label,m.team_b_label,m.score_a,m.score_b,m.walkover from matches m join stages s on s.id=m.stage_id where m.status='finished' ''').fetchall()
grp=collections.defaultdict(dict)
for cid,stg,o,a,b,la,lb,pa,pb,wo in q:
    for t,l,f,ag in ((a,la,pa,pb),(b,lb,pb,pa)):
        r=grp[(cid,stg,o)].setdefault(t,[l,0,0,0,0,0,0]); r[1]+=1; r[4]+=f; r[5]+=ag
        if f>ag: r[2]+=1; r[6]+=2
        else:
            r[3]+=1; r[6]+=0 if (wo and f<ag) else 1   # national rule: a walkover loser gets 0 points
ages=dict(db.execute('select id,age from age_groups'))
for (cid,stg,o),T_ in sorted(grp.items(),key=lambda x:(ages[comp[x[0][0]]],comp[x[0][0]],x[0][2])):
    if stg=='الدور قبل النهائي': continue   # the site shows no standings for semi-finals
    for i,(t,r) in enumerate(sorted(T_.items(),key=lambda kv:(-kv[1][6],-(kv[1][4]-kv[1][5]),-kv[1][4]))):
        srows.append([lab[comp[cid]],stg,i+1,r[0],r[1],r[2],r[3],r[4],r[5],r[4]-r[5],r[6]])
wb=Workbook(); hdr=PatternFill('solid',fgColor='1B2A41'); alt=PatternFill('solid',fgColor='FFF4E8'); thin=Side(style='thin',color='BBBBBB')
def sheet(ws,H,R,widths):
    ws.sheet_view.rightToLeft=True; ws.append(H)
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF',name='Arial'); c.fill=hdr; c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
    for r in R: ws.append(r)
    prev=None;shade=False
    for row in ws.iter_rows(min_row=2):
        key=(row[0].value,row[1].value)
        if key!=prev: shade=not shade; prev=key
        for c in row:
            c.alignment=Alignment(horizontal='right' if isinstance(c.value,str) else 'center',vertical='center'); c.font=Font(name='Arial',size=11); c.border=Border(top=thin,bottom=thin,left=thin,right=thin)
            if shade: c.fill=alt
    for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions; ws.row_dimensions[1].height=26
ws=wb.active; ws.title='المباريات'; sheet(ws,H_M,rows,[20,18,20,9,14,22,26,26,10,10,13,24,10])
ws2=wb.create_sheet('الترتيب'); sheet(ws2,H_S,srows,[20,18,9,28,7,7,8,7,7,9,9])
ws3=wb.create_sheet('ملاحظات'); ws3.sheet_view.rightToLeft=True
for l in ['عينة تصدير تجريبية: منطقة الجيزة، موسم 2026/2027. مصدرها قاعدة البيانات الجديدة (نسخة تطوير)، وهي مستوردة من الصفحات المنشورة دون تعديلها.',
 'الترتيب محسوب من المباريات المنتهية بقاعدة الموقع الحالية: الفوز نقطتان والخسارة نقطة، ثم الفارق ثم نقاط له. الانسحاب: صفر للمنسحب.',
 'فئات 13 سنة وأصغر: مواعيد فقط، بلا نتائج ولا ترتيب.',
 'مرحلة قبل النهائي لا يُعرض لها ترتيب في الموقع، فلا يُصدَّر.',
 'قاعدة الانسحاب (20-0): الفائز نقطتان والمنسحب صفر نقطة، والنتيجة 20-0 تدخل في فارق النقاط. مطبّقة على كل مصر.']: ws3.append([l])
ws3.column_dimensions['A'].width=120
for c in ws3['A']: c.alignment=Alignment(horizontal='right',wrap_text=True); c.font=Font(name='Arial',size=11)
f=OUT+'/giza-2026-27-sample.xlsx'; wb.save(f)
for nm,H,R in (('matches',H_M,rows),('standings',H_S,srows)):
    with open(OUT+'/giza-2026-27-%s.csv'%nm,'w',encoding='utf-8-sig',newline='') as h: w=csv.writer(h); w.writerow(H); w.writerows(R)
print(f,len(rows),'match rows',len(srows),'standing rows')
