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
W,H=1200,630
im=Image.new('RGB',(W,H),CREAM); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,84],fill=NAVY)
cx,cy,r=1130,42,28
d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=ORANGE)
d.arc([cx-r,cy-r,cx+r,cy+r],60,300,fill=NAVY,width=3)
d.arc([cx-r-20,cy-r,cx+r+20,cy+r],120,240,fill=NAVY,width=3)
d.line([cx-r,cy,cx+r,cy],fill=NAVY,width=3)
d.line([cx,cy-r,cx,cy+r],fill=NAVY,width=3)
d.text((580,32),'Egy Basketball',font=FL(34),fill=WHITE,anchor='mm')
d.text((580,64),'كرة السلة في مصر',font=FR(20),fill=(255,227,209),anchor='mm',**RTL)
d.rectangle([0,584,W,630],fill=NAVY)
d.text((600,607),'egybasketball.com',font=FL(26),fill=ORANGE,anchor='mm')
d.text((600,150),'نتائج الدور قبل النهائي',font=FA(58),fill=NAVY,anchor='mm',**RTL)
d.text((600,215),'ناشئين وناشئات تحت 18 سنة — منطقة القاهرة',font=FA(34),fill=ORANGE,anchor='mm',**RTL)
for cx0,num,lab in ((330,'9','نتائج ناشئات تحت 18'),(870,'7','نتائج ناشئين تحت 18')):
    d.rounded_rectangle([cx0-250,270,cx0+250,480],radius=22,fill=WHITE,outline=(242,217,191),width=3)
    d.text((cx0,345),num,font=FL(86),fill=ORANGE,anchor='mm')
    d.text((cx0,435),lab,font=FA(30),fill=NAVY,anchor='mm',**RTL)
# date line: Arabic + digit runs
d.text((760,535),'من',font=FA(32),fill=NAVY,anchor='rm',**RTL)
d.text((725,535),'23',font=FL(32),fill=NAVY,anchor='rm')
d.text((688,535),'نوفمبر',font=FA(32),fill=NAVY,anchor='rm',**RTL)
d.text((618,535),'إلى',font=FA(32),fill=NAVY,anchor='rm',**RTL)
d.text((583,535),'1',font=FL(32),fill=NAVY,anchor='rm')
d.text((556,535),'ديسمبر',font=FA(32),fill=NAVY,anchor='rm',**RTL)
d.text((462,535),'2026',font=FL(32),fill=NAVY,anchor='rm')
im.save('/tmp/gm/img/news-cairo-u18-results-2026-12-02-og.png'); print('saved')
