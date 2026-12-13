# -*- coding: utf-8 -*-
"""Cairo U14 elite finals summary card (Arabic, one PNG)."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1620
NAVY = (11, 26, 46)
PANEL = (22, 40, 66)
ORANGE = (232, 89, 12)
CREAM = (255, 244, 232)
WHITE = (255, 255, 255)
GREY = (196, 208, 224)
KM = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf'
KN = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf'
LATB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

img = Image.new('RGB', (W, H), NAVY)
d = ImageDraw.Draw(img)
d.rectangle([0, 0, 16, H], fill=ORANGE)
F = lambda p, s: ImageFont.truetype(p, s)


def ar(t, f, y, fill, gap=0):
    w = d.textlength(t, font=f, direction='rtl', language='ar')
    d.text(((W - w) / 2, y), t, font=f, fill=fill, direction='rtl', language='ar')
    return y + f.getbbox(t, direction='rtl', language='ar')[3] + gap


def lat(t, f, y, fill, gap=0):
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, y), t, font=f, fill=fill)
    return y + f.getbbox(t)[3] + gap


def arx(t, f, x, y, fill):
    w = d.textlength(t, font=f, direction='rtl', language='ar')
    d.text((x - w, y), t, font=f, fill=fill, direction='rtl', language='ar')


def latx(t, f, x, y, fill):
    d.text((x, y), t, font=f, fill=fill)


y = 36
y = ar('دوري النخبة ١٤ سنة', F(KM, 44), y, CREAM, 4)
y = ar('نهائيات منطقة القاهرة', F(KN, 30), y, GREY, 4)
y = lat('2026 / 2027', F(LATB, 28), y, GREY, 10)

# girls
d.rectangle([60, y, W - 60, y + 5], fill=ORANGE)
y += 18
y = ar('ناشئات ١٤، الأحد ١٣ ديسمبر', F(KM, 34), y, ORANGE, 10)
for a, b, sa, sb in (('الغابة', 'بتروجيت', 52, 45), ('بلاتينيوم', 'ريباوند', 54, 59)):
    y = ar('%s مقابل %s' % (a, b), F(KM, 32), y, WHITE, 2)
    y = lat('%d – %d' % (sa, sb), F(LATB, 52), y, CREAM, 12)
y = ar('ترتيب المجموعة', F(KM, 30), y, ORANGE, 8)
cols = [(900, 'الفريق'), (430, 'فاز'), (330, 'خسر'), (230, 'له'), (130, 'عليه')]
fh = F(KM, 28)
for x, t in cols:
    arx(t, fh, x, y, GREY)
y += 44
rows = [('الغابة', '1', '0', '52', '45'), ('ريباوند', '1', '0', '59', '54'),
        ('بتروجيت', '0', '1', '45', '52'), ('بلاتينيوم', '0', '1', '54', '59')]
fv = F(LATB, 30)
fa = F(KN, 28)
for nm, w_, l_, f_, a_ in rows:
    arx(nm, fa, 900, y, CREAM)
    for x, v in ((430, w_), (330, l_), (230, f_), (130, a_)):
        latx(v, fv, x, y, CREAM)
    y += 42

# boys
y += 10
d.rectangle([60, y, W - 60, y + 5], fill=ORANGE)
y += 18
y = ar('ناشئين ١٤، النتايج اللي عندنا', F(KM, 34), y, ORANGE, 10)
for lbl, a, b, sa, sb in (('السبت ١٢ ديسمبر', 'الطيران', 'ريباوند', 17, 50),
                          ('السبت ١٢ ديسمبر', 'مدينة نصر', 'وادي دجلة شيراتون', 33, 30),
                          ('الأحد ١٣ ديسمبر', 'الجزيرة', 'هليوبوليس', 64, 50)):
    y = ar(lbl, F(KN, 26), y, GREY, 2)
    y = ar('%s مقابل %s' % (a, b), F(KM, 32), y, WHITE, 2)
    y = lat('%d – %d' % (sa, sb), F(LATB, 52), y, CREAM, 12)
y = ar('ترتيب الناشئين لسه مش محسوب عندنا، النتايج بس', F(KN, 28), y, GREY, 6)

# footer
d.rectangle([0, H - 120, W, H], fill=PANEL)
t = 'المصدر هو البوسترات الرسمية لمنطقة القاهرة وبث البطولة'
fs = F(KN, 26)
w = d.textlength(t, font=fs, direction='rtl', language='ar')
d.text(((W - w) / 2, H - 104), t, font=fs, fill=GREY, direction='rtl', language='ar')
site = 'egybasketball.com'
fq = ImageFont.truetype(LATB, 34)
w = d.textlength(site, font=fq)
d.text(((W - w) / 2, H - 58), site, font=fq, fill=ORANGE)

out = '/tmp/gm/media/cairo-u14-elite-summary-2026-12-13.png'
img.save(out)
print('saved', out, 'bottom', y)
