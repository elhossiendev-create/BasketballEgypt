# -*- coding: utf-8 -*-
"""WBLA 2026 semi-final social cards (1080x1350, Arabic) + a combined card.
Facts come from the FIBA games page read on 19 Dec 2026 and the site's own banner
(Al Ahly Hall, Gezira, Cairo). No invented details.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
NAVY = (27, 42, 65)
NAVY2 = (22, 35, 58)
ORANGE = (232, 89, 12)
CREAM = (255, 244, 232)
AR = '/usr/share/fonts/truetype/noto/NotoSansArabic-{}.ttf'
LAT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def ar(size, bold=True):
    return ImageFont.truetype(AR.format('Bold' if bold else 'Regular'), size, layout_engine=ImageFont.Layout.RAQM)


def lat(size):
    return ImageFont.truetype(LAT, size)


def bg():
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(NAVY[0] * (1 - t) + NAVY2[0] * t),
                                        int(NAVY[1] * (1 - t) + NAVY2[1] * t),
                                        int(NAVY[2] * (1 - t) + NAVY2[2] * t)))
    d.rectangle([0, 0, W, 14], fill=ORANGE)
    d.rectangle([0, H - 90, W, H], fill=ORANGE)
    return im, d


def center(d, y, text, font, fill=CREAM):
    # anchor='mm' centres on the glyph box, so Arabic and Latin lines never collide
    d.text((W / 2, y), text, font=font, fill=fill, anchor='mm')


def card(path, stage, a_ar, a_en, b_ar, b_en, time_ar, time_en, note_ar=None):
    im, d = bg()
    center(d, 70, 'بطولة إفريقيا للأندية سيدات', ar(40))
    center(d, 125, 'WBLA 2026  |  CAIRO', lat(34), ORANGE)
    center(d, 215, stage, ar(64), CREAM)
    d.rectangle([90, 300, W - 90, 306], fill=ORANGE)
    center(d, 350, a_ar, ar(76))
    center(d, 440, a_en, lat(34), (200, 210, 225))
    center(d, 530, '×', lat(64), ORANGE)
    center(d, 620, b_ar, ar(76))
    center(d, 710, b_en, lat(34), (200, 210, 225))
    d.rectangle([90, 800, W - 90, 806], fill=ORANGE)
    center(d, 890, time_ar, ar(84), CREAM)
    center(d, 960, time_en, lat(34), (200, 210, 225))
    center(d, 1030, 'صالة الأهلي بالجزيرة - القاهرة', ar(38))
    center(d, 1080, 'Al Ahly Hall, Gezira - Cairo', lat(28), (200, 210, 225))
    center(d, 1145, 'السبت ١٩ ديسمبر ٢٠٢٦', ar(36), CREAM)
    if note_ar:
        center(d, 1175, note_ar, ar(32), ORANGE)
    center(d, H - 62, 'egybasketball.com', lat(32), NAVY)
    im.save(path, quality=92)
    print('wrote', path)


card('/downloads/wbla-sf-reg-cfm-ar.jpg', 'نصف النهائي',
     'ريج رواندا', 'REG Women BBC', 'فيروفياريو مابوتو', 'Ferroviário Maputo',
     '٥:٣٠ مساءً', '17:30 Cairo')

card('/downloads/wbla-sf-ahly-fap-ar.jpg', 'نصف النهائي',
     'الأهلي', 'Al Ahly Sporting Club', 'القوات المسلحة والشرطة', 'F.A.P Women (CMR)',
     '٨:٠٠ مساءً', '20:00 Cairo')

# combined card
im, d = bg()
center(d, 70, 'بطولة إفريقيا للأندية سيدات', ar(40))
center(d, 125, 'WBLA 2026  |  CAIRO', lat(34), ORANGE)
center(d, 215, 'نصف النهائي - اليوم', ar(64))
d.rectangle([90, 300, W - 90, 306], fill=ORANGE)
center(d, 350, 'ريج رواندا  ضد  فيروفياريو مابوتو', ar(52))
center(d, 440, 'REG Women BBC  ×  Ferroviário Maputo', lat(28), (200, 210, 225))
center(d, 520, '٥:٣٠ مساءً', ar(72), ORANGE)
d.rectangle([90, 620, W - 90, 626], fill=(60, 80, 110))
center(d, 670, 'الأهلي  ضد  القوات المسلحة والشرطة', ar(52))
center(d, 760, 'Al Ahly Sporting Club  ×  F.A.P Women (CMR)', lat(28), (200, 210, 225))
center(d, 840, '٨:٠٠ مساءً', ar(72), ORANGE)
d.rectangle([90, 940, W - 90, 946], fill=ORANGE)
center(d, 980, 'صالة الأهلي بالجزيرة - القاهرة', ar(40))
center(d, 1035, 'Al Ahly Hall, Gezira - Cairo', lat(28), (200, 210, 225))
center(d, 1095, 'السبت ١٩ ديسمبر ٢٠٢٦', ar(36))
center(d, H - 62, 'egybasketball.com', lat(32), NAVY)
im.save('/downloads/wbla-sf-both-ar.jpg', quality=92)
print('wrote /downloads/wbla-sf-both-ar.jpg')
