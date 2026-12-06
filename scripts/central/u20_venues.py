# -*- coding: utf-8 -*-
"""one-off: set venues of the 4 Cairo U20 boys matches of 29/11/2026 per the Cairo zone graphic, in AR+EN html (hand-built Cairo pages). usage: u20_venues.py ROOT [--dry]"""
import re,glob,sys
ROOT=sys.argv[1].rstrip('/'); DRY='--dry' in sys.argv
M=[ # (A ar,B ar,A en,B en,time,old ar,old en,new ar,new en,new href)
 ('الجزيرة','مصر للتامين','Gezira Club','Misr Lel Tameen','06:00','مصر للتامين','Misr Lel Tameen','الجزيرة','Gezira Club','t-gezira-club.html'),
 ('طلائع الجيش','المصرية للاتصالات','Talaea El Gaish','Telecom Egypt','06:00','المصرية للاتصالات','Telecom Egypt','الشبان المسيحية','YMCA','t-ymca.html'),
 ('الاهلي','الزهور','Al Ahly','Zohour','07:30','مصر للتامين','Misr Lel Tameen','الجزيرة','Gezira Club','t-gezira-club.html'),
 ('الشمس','بتروجيت','El Shams','Petrojet','07:30','المصرية للاتصالات','Telecom Egypt','الشبان المسيحية','YMCA','t-ymca.html')]
DATE=re.compile(r'(?:السبت|الأحد|الاثنين|الإثنين|الثلاثاء|الأربعاء|الخميس|الجمعة|Sat|Sun|Mon|Tue|Wed|Thu|Fri) (\d\d/\d\d)')
def txt(r): return re.sub(r'\|+','|',re.sub(r'\s+',' ',re.sub(r'<[^>]+>','|',r))).strip()
tot=0
for f in sorted(glob.glob(ROOT+'/p/*.html')+glob.glob(ROOT+'/en/p/*.html')):
    s=open(f,encoding='utf-8').read(); out=[];last=0;n=0
    for m in re.finditer(r'<tr[^>]*>(?:(?!</tr>).)*</tr>',s,re.S):
        r=m[0]; t=txt(r)
        if 'لم تُلعب بعد' not in t and 'Not played yet' not in t and 'Venue' not in t and 'الملعب' not in t and '|06:00' not in t and '|07:30' not in t and '06:00' not in t and '07:30' not in t: continue
        di=DATE.search(t); 
        if di: d=di[1]
        else:
            ds=DATE.findall(txt(s[:m.start()])); d=ds[-1] if ds else None
        if d!='29/11': continue
        for aa,ba,ae,be,tm,oa,oe,na,ne,nh in M:
            for A,B,old,new,L in ((aa,ba,oa,na,'ar'),(ae,be,oe,ne,'en')):
                has=lambda X:re.search(r'(?<![^|\s>])%s(?![^|\s<])'%re.escape(X),t)
                card=('×' not in t) and ('الملعب: %s'%old in t or 'Venue: %s'%old in t or 'Venue: 📍 %s'%old in t)
                if ((has(A) and has(B)) or (card and (has(A) or has(B)) and re.search(r'^[^|]*\|(الأحد|Sun)',t.strip('| ')) is not None)) and tm in t:
                    new_r=r
                    if L=='ar':
                        new_r=re.sub(r'(<td[^>]*>)%s(</td>)'%re.escape(old),r'\g<1>%s\g<2>'%new,new_r,count=1)
                        new_r=re.sub(r'(الملعب: )%s( - <a href=")[^"]*(")'%re.escape(old),r'\g<1>%s\g<2>%s\g<3>'%(new,nh),new_r,count=1)
                        new_r=re.sub(r'(الملعب: )%s(?! -)'%re.escape(old),r'\g<1>%s'%new,new_r,count=1)
                    else:
                        new_r=re.sub(r'(<td[^>]*>)%s(</td>)'%re.escape(old),r'\g<1>%s\g<2>'%new,new_r,count=1)
                        new_r=re.sub(r'(Venue: (?:📍 )?)%s'%re.escape(old),r'\g<1>%s'%new,new_r,count=1)
                    if new_r!=r: out.append((m.start(),m.end(),new_r)); n+=1; break
    if out and not DRY:
        for a,b,x in reversed(out): s=s[:a]+x+s[b:]
        open(f,'w',encoding='utf-8').write(s)
    if out: print(f.replace(ROOT,''),n); tot+=n
print('total',tot)
