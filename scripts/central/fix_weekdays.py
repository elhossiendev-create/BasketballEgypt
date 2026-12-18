# -*- coding: utf-8 -*-
import os, re, sys, datetime, collections
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
AR_WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
EN_WD=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
AR_MONTHS={'يناير':1,'فبراير':2,'مارس':3,'أبريل':4,'ابريل':4,'مايو':5,'يونيو':6,'يوليو':7,'أغسطس':8,'اغسطس':8,'سبتمبر':9,'أكتوبر':10,'اكتوبر':10,'نوفمبر':11,'ديسمبر':12}
EN_MONTHS={m:i+1 for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'])}
AR_RE=re.compile(r'(الاثنين|الثلاثاء|الأربعاء|الخميس|الجمعة|السبت|الأحد)\s*(\d{1,2})\s*('+'|'.join(AR_MONTHS)+r')\s*(\d{4})')
EN_RE=re.compile(r'(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),?\s*(\d{1,2})\s+('+'|'.join(EN_MONTHS)+r')\s+(\d{4})')
changed_files=0; changed_occ=0; log=[]
for dirpath,dirnames,files in os.walk(ROOT):
    if '/.git' in dirpath: continue
    for f in files:
        if not f.endswith('.html'): continue
        p=os.path.join(dirpath,f)
        try: t=open(p,encoding='utf-8').read()
        except Exception: continue
        orig=t
        def ar_sub(m):
            global changed_occ
            wd,d,mo,y=m.group(1),int(m.group(2)),AR_MONTHS[m.group(3)],int(m.group(4))
            try: real=datetime.date(y,mo,d)
            except ValueError: return m.group(0)
            want=AR_WD[real.weekday()]
            if wd!=want:
                changed_occ+=1; log.append((p.replace(ROOT,''),m.group(0),want))
                return m.group(0).replace(wd,want,1)
            return m.group(0)
        def en_sub(m):
            global changed_occ
            wd,d,mo,y=m.group(1),int(m.group(2)),EN_MONTHS[m.group(3)],int(m.group(4))
            try: real=datetime.date(y,mo,d)
            except ValueError: return m.group(0)
            want=EN_WD[real.weekday()]
            if wd!=want:
                changed_occ+=1; log.append((p.replace(ROOT,''),m.group(0),want))
                return m.group(0).replace(wd,want,1)
            return m.group(0)
        t=AR_RE.sub(ar_sub,t); t=EN_RE.sub(en_sub,t)
        if t!=orig:
            open(p,'w',encoding='utf-8').write(t); changed_files+=1
print('files',changed_files,'occurrences',changed_occ)
for r in log[:25]: print(r)
