# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
ORANGE=(232,89,12); NAVY=(27,42,65); CREAM=(255,244,232); WHITE=(255,255,255)
BA='/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
RA='/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf'
BL='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
def FA(sz,bold=True): return ImageFont.truetype(BA if bold else RA, sz)
def FL(sz): return ImageFont.truetype(BL, sz)
RTL={'direction':'rtl'}
def base():
    im=Image.new('RGB',(1080,1080),CREAM); d=ImageDraw.Draw(im)
    d.rectangle([0,0,1080,150],fill=NAVY)
    cx,cy,r=950,75,46
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=ORANGE)
    d.arc([cx-r,cy-r,cx+r,cy+r],60,300,fill=NAVY,width=4)
    d.arc([cx-r-30,cy-r,cx+r+30,cy+r],120,240,fill=NAVY,width=4)
    d.line([cx-r,cy,cx+r,cy],fill=NAVY,width=4)
    d.line([cx,cy-r,cx,cy+r],fill=NAVY,width=4)
    d.text((540,55),'Egy Basketball',font=FL(52),fill=WHITE,anchor='mm')
    d.text((540,115),'كرة السلة في مصر',font=FA(30,False),fill=(255,227,209),anchor='mm',**RTL)
    d.rectangle([0,1010,1080,1080],fill=NAVY)
    d.text((540,1045),'egybasketball.com',font=FL(34),fill=ORANGE,anchor='mm')
    return im,d
def shrink(d,txt,mx):
    f=38
    while f>24 and d.textlength(txt,font=FA(f),**RTL)>mx: f-=1
    return f
def result_card(fn,title,subtitle,rows):
    im,d=base()
    d.text((540,225),title,font=FA(46),fill=NAVY,anchor='mm',**RTL)
    if subtitle:
        d.text((540,285),subtitle,font=FA(32,False),fill=ORANGE,anchor='mm',**RTL)
    n=len(rows); top=340; ch=min(150,(920-top)//n)
    for i,(a,sa,sb,b) in enumerate(rows):
        y0=top+i*ch; y1=y0+ch-18; ym=(y0+y1)//2
        d.rounded_rectangle([70,y0,1010,y1],radius=18,fill=WHITE,outline=(242,217,191),width=3)
        d.text((990,ym),a,font=FA(shrink(d,a,255)),fill=NAVY,anchor='rm',**RTL)
        d.text((90,ym),b,font=FA(shrink(d,b,255)),fill=NAVY,anchor='lm',**RTL)
        for cx,sc in ((650,sa),(430,sb)):
            d.rounded_rectangle([cx-55,ym-34,cx+55,ym+34],radius=14,fill=NAVY)
            d.text((cx,ym),sc,font=FL(38),fill=ORANGE,anchor='mm')
        d.text((540,ym),'-',font=FL(44),fill=NAVY,anchor='mm')
    im.save(fn); print(fn)
result_card('/downloads/fb-2-v2.png',
 'بطولة الإسكندرية ناشئات تحت 16 سنة','نتائج الجولة',
 [('الأوليمبي أ','45','26','سبورتنج ب'),
  ('سبورتنج أ','36','19','الجيش أ'),
  ('الاتحاد أ','34','17','النوبي العام'),
  ('سموحة أ','50','21','الاتحاد ب'),
  ('سموحة ج','30','27','م.ش. الحرمين')])
