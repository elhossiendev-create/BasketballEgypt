# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
ORANGE=(232,89,12); NAVY=(27,42,65); CREAM=(255,244,232); WHITE=(255,255,255)
BA='/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
BL='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
def FA(s): return ImageFont.truetype(BA,s)
def FL(s): return ImageFont.truetype(BL,s)

def card(path, ar=True):
    im=Image.new('RGB',(1200,630),NAVY); d=ImageDraw.Draw(im)
    d.rectangle([0,0,1200,10],fill=ORANGE)
    # cream card
    d.rounded_rectangle([55,125,1145,505],radius=34,fill=CREAM)
    if ar:
        d.text((600,68),'كأس أفريقيا 3x3 2026  |  نهائي الرجال',font=FA(38),fill=ORANGE,anchor='mm',direction='rtl')
        d.text((880,218),'مدغشقر',font=FA(46),fill=NAVY,anchor='mm',direction='rtl')
        d.text((320,218),'مصر',font=FA(46),fill=NAVY,anchor='mm',direction='rtl')
        d.text((880,352),'21',font=FL(150),fill=ORANGE,anchor='mm')
        d.text((320,352),'17',font=FL(150),fill=NAVY,anchor='mm')
        d.rectangle([578,338,622,366],fill=NAVY)
        d.text((600,452),'مدغشقر بطلة ومصر وصيفة',font=FA(34),fill=NAVY,anchor='mm',direction='rtl')
    else:
        d.text((600,68),'FIBA 3x3 Africa Cup 2026  |  Men\u2019s Final',font=FL(38),fill=ORANGE,anchor='mm')
        d.text((320,218),'Madagascar',font=FL(44),fill=NAVY,anchor='mm')
        d.text((880,218),'Egypt',font=FL(44),fill=NAVY,anchor='mm')
        d.text((320,352),'21',font=FL(150),fill=ORANGE,anchor='mm')
        d.text((880,352),'17',font=FL(150),fill=NAVY,anchor='mm')
        d.rectangle([578,338,622,366],fill=NAVY)
        d.text((600,452),'Madagascar champions, Egypt runners-up',font=FL(32),fill=NAVY,anchor='mm')
    d.rectangle([0,560,1200,630],fill=ORANGE)
    d.text((600,595),'Egy Basketball  |  egybasketball.com',font=FL(32),fill=WHITE,anchor='mm')
    im.save(path,quality=92)
    print('wrote',path)

card('/tmp/gm/img/3x3-africa-cup-2026-men-final-result-2026-12-06.jpg',True)
card('/tmp/gm/img/3x3-africa-cup-2026-men-final-result-2026-12-06-en.jpg',False)
