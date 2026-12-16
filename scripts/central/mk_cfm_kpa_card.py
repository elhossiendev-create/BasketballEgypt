# -*- coding: utf-8 -*-
"""WBLA 13 Dec: Ferroviario Maputo 89-86 KPA — 1080x1080 card."""
from PIL import Image, ImageDraw, ImageFont

W = H = 1080
NAVY = (11, 26, 46)
PANEL = (22, 40, 66)
ORANGE = (232, 89, 12)
CREAM = (255, 244, 232)
WHITE = (255, 255, 255)
GREY = (196, 208, 224)
KM = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf'
KN = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf'
LATB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
LAT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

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


def fit_lat(t, path, size, maxw, fill, y, gap=0):
    s = size
    while d.textlength(t, font=F(path, s)) > maxw and s > 18:
        s -= 1
    return lat(t, F(path, s), y, fill, gap)


y = 34
y = ar('بطولة إفريقيا للأندية لكرة السلة سيدات', F(KM, 34), y, CREAM, 4)
y = lat('WBLA 2026  ·  Group B', F(LATB, 28), y, ORANGE, 8)
y = ar('دور المجموعات، المجموعة الثانية', F(KN, 28), y, GREY, 2)
y = ar('الأحد ١٣ ديسمبر ٢٠٢٦، صالة الأمير عبد الله الفيصل – الجزيرة، القاهرة', F(KN, 28), y, GREY, 14)

d.rectangle([60, y, W - 60, y + 5], fill=ORANGE)
y += 24
y = fit_lat('Ferroviario Maputo', LATB, 46, W - 120, WHITE, y, 2)
y = lat('89 - 86', F(LATB, 128), y, ORANGE, 0)
y = fit_lat('KPA Women´s Basketball Team', LATB, 46, W - 120, WHITE, y, 4)
y = ar('انتهت', F(KN, 28), y, GREY, 12)

# quarters
d.rectangle([60, y, W - 60, y + 5], fill=ORANGE)
y += 16
y = ar('نتايج الأرباع', F(KM, 30), y, ORANGE, 10)
colx = [300, 460, 620, 780]
fh = F(LATB, 30)
for x, q in zip(colx, ('Q1', 'Q2', 'Q3', 'Q4')):
    w = d.textlength(q, font=fh)
    d.text((x - w / 2, y), q, font=fh, fill=GREY)
y += 40
rows = [('Ferroviario', (17, 22, 24, 26)), ('KPA', (20, 28, 24, 14))]
fl = F(LAT, 28)
fn = F(LATB, 34)
for name, qs in rows:
    w = d.textlength(name, font=fl)
    d.text((160 - w / 2, y + 2), name, font=fl, fill=WHITE)
    for x, v in zip(colx, qs):
        t = str(v)
        w = d.textlength(t, font=fn)
        d.text((x - w / 2, y), t, font=fn, fill=CREAM)
    y += 44

y += 6
y = ar('فيروفياريو قلبوا تأخرهم في الربع الأخير وفازوا بالماتش', F(KN, 28), y, GREY, 12)

# top scorers
d.rectangle([60, y, W - 60, y + 5], fill=ORANGE)
y += 14
y = ar('أعلى مسجلتين', F(KM, 30), y, ORANGE, 8)
y = fit_lat('Chelsea Lynn Mitchell 33  (KPA)', LATB, 30, W - 120, CREAM, y, 4)
y = fit_lat('Italee Lucas 22  (Ferroviario Maputo)', LATB, 30, W - 120, CREAM, y, 4)

# footer
d.rectangle([0, H - 108, W, H], fill=PANEL)
t = 'المصدر هو بوكس سكور الاتحاد الدولي لكرة السلة'
fs = F(KN, 26)
w = d.textlength(t, font=fs, direction='rtl', language='ar')
d.text(((W - w) / 2, H - 92), t, font=fs, fill=GREY, direction='rtl', language='ar')
site = 'egybasketball.com'
fq = ImageFont.truetype(LATB, 34)
w = d.textlength(site, font=fq)
d.text(((W - w) / 2, H - 50), site, font=fq, fill=ORANGE)

out = '/tmp/gm/media/women/wbla-cfm-kpa-2026-12-13.png'
img.save(out)
og = img.resize((1200, 1200), Image.LANCZOS)
og.crop((0, 0, 1200, 630)).save('/tmp/gm/media/women/og-wbla-cfm-kpa-2026-12-13.jpg', quality=90)
print('saved', out, 'bottom', y)
