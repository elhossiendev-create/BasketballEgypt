# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
ORANGE=(232,89,12); NAVY=(27,42,65); CREAM=(255,244,232); WHITE=(255,255,255)
BA='/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
BL='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
def FA(sz): return ImageFont.truetype(BA,sz)
def FL(sz): return ImageFont.truetype(BL,sz)
RTL={'direction':'rtl'}
im=Image.new('RGB',(1080,1080),CREAM); d=ImageDraw.Draw(im)
d.rectangle([0,0,1080,150],fill=NAVY)
cx,cy,r=950,75,46
d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=ORANGE)
d.arc([cx-r,cy-r,cx+r,cy+r],60,300,fill=NAVY,width=4)
d.arc([cx-r-30,cy-r,cx+r+30,cy+r],120,240,fill=NAVY,width=4)
d.line([cx-r,cy,cx+r,cy],fill=NAVY,width=4)
d.line([cx,cy-r,cx,cy+r],fill=NAVY,width=4)
d.text((540,55),'Egy Basketball',font=FL(52),fill=WHITE,anchor='mm')
d.text((540,115),'كرة السلة في مصر',font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf',30),fill=(255,227,209),anchor='mm',**RTL)
d.rectangle([0,1010,1080,1080],fill=NAVY)
d.text((540,1045),'egybasketball.com',font=FL(34),fill=ORANGE,anchor='mm')
d.text((540,235),'إعلان هام',font=FA(72),fill=ORANGE,anchor='mm',**RTL)
# lines: list of runs (text, 'A'|'L'); drawn right-to-left in given order
LINES=[
 [('نظرًا لسوء الأحوال الجوية، قرر مجلس إدارة','A')],
 [('منطقة القاهرة تأجيل جميع المباريات','A')],
 [('المقررة اليوم الأربعاء ','A'),('2/12/2026','L'),('،','A')],
 [('باستثناء المباريات المقامة باستاد القاهرة','A')],
 [(')','L'),('نهائيات ','A'),('14','L'),(' سنة ناشئين','A'),('(','L')],
]
def w_run(t,kind,sz):
    f=FA(sz) if kind=='A' else FL(sz)
    return d.textlength(t,font=f,**RTL) if kind=='A' else d.textlength(t,font=f)
sz=42
while sz>26 and sum(w_run(t,k,sz) for line in LINES for t,k in line) and max(sum(w_run(t,k,sz) for t,k in line) for line in LINES)>880: sz-=1
d.rounded_rectangle([80,320,1000,830],radius=24,fill=WHITE,outline=(242,217,191),width=3)
ys=[400,485,570,655,740]
for line,y in zip(LINES,ys):
    tw=sum(w_run(t,k,sz) for t,k in line)
    x=540+tw/2
    for t,k in line:
        f=FA(sz) if k=='A' else FL(sz)
        if k=='A': d.text((x,y),t,font=f,fill=NAVY,anchor='rm',**RTL)
        else: d.text((x,y),t,font=f,fill=NAVY,anchor='rm')
        x-=w_run(t,k,sz)
d.text((540,890),'منطقة القاهرة لكرة السلة',font=FA(36),fill=NAVY,anchor='mm',**RTL)
d.text((540,945),'الأربعاء 2 ديسمبر 2026',font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf',30),fill=ORANGE,anchor='mm',**RTL)
im.save('/downloads/cairo-postponement-2026-12-02.png'); print('saved, font size',sz)
