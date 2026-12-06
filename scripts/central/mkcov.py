# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
ORANGE=(232,89,12); NAVY=(27,42,65); CREAM=(255,244,232); WHITE=(255,255,255)
BA='/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
RA='/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'
BL='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
def FA(sz): return ImageFont.truetype(BA,sz)
def FR(sz): return ImageFont.truetype(RA,sz)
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
d.text((540,115),'كرة السلة في مصر',font=FR(30),fill=(255,227,209),anchor='mm',**RTL)
d.rectangle([0,1010,1080,1080],fill=NAVY)
d.text((540,1045),'egybasketball.com',font=FL(34),fill=ORANGE,anchor='mm')
d.text((540,240),'تأجيل جميع مباريات',font=FA(66),fill=NAVY,anchor='mm',**RTL)
d.text((540,325),'منطقة القاهرة اليوم',font=FA(66),fill=NAVY,anchor='mm',**RTL)
d.text((540,405),'نظرًا لسوء الأحوال الجوية',font=FR(40),fill=ORANGE,anchor='mm',**RTL)
# stat boxes
for cx0,num,lab in ((300,'16','مباراة تأجلت'),(780,'4','مباريات تقام بالصالة المغطاة')):
    d.rounded_rectangle([cx0-230,470,cx0+230,760],radius=24,fill=WHITE,outline=(242,217,191),width=3)
    d.text((cx0,575),num,font=FL(110),fill=ORANGE,anchor='mm')
    lines=lab.split(' ') if ' ' in lab else [lab]
    if len(lines)>2:
        d.text((cx0,685),' '.join(lines[:2]),font=FA(30),fill=NAVY,anchor='mm',**RTL)
        d.text((cx0,725),' '.join(lines[2:]),font=FA(30),fill=NAVY,anchor='mm',**RTL)
    else:
        d.text((cx0,700),lab,font=FA(32),fill=NAVY,anchor='mm',**RTL)
d.text((540,860),'باستثناء مباريات الصالة المغطاة باستاد القاهرة',font=FR(32),fill=NAVY,anchor='mm',**RTL)
# date line: Arabic + digit run
d.text((640,930),'الأربعاء',font=FA(36),fill=ORANGE,anchor='rm',**RTL)
d.text((612,930),'2',font=FL(36),fill=ORANGE,anchor='rm')
d.text((590,930),'ديسمبر',font=FA(36),fill=ORANGE,anchor='rm',**RTL)
d.text((470,930),'2026',font=FL(36),fill=ORANGE,anchor='rm')
im.save('/tmp/gm/img/news-cairo-postponed-2026-12-02.png'); print('saved')
