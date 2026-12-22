# -*- coding: utf-8 -*-
"""Cover card for an opinion/analysis piece (owner 22 Dec 2026).

Renders a 1080x1350 Arabic cover with the site identity: navy header with the logo,
the headline exactly as given, an optional small sub-line under it, a score panel
(team_a SCORE - SCORE team_b), and the site footer band (logo + egybasketball.com).

Arabic is shaped by PIL's Raqm layout engine (direction='rtl', language='ar'); digits
are Latin by default (--digits en) or Arabic-Indic (--digits ar).

Usage: opinion_cover.py --title "..." [--sub "..."] --team-a NAME --score-a N
       --team-b NAME --score-b N --out FILE [--digits en|ar] [--kicker "..."]
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.environ.get('GM_ROOT', '/home/sandbox/basketball/gm')
FONTS = '/usr/share/fonts/truetype/noto/'
NAVY = (27, 42, 65)
CREAM = (255, 244, 232)
ORANGE = (232, 89, 12)
WHITE = (255, 255, 255)
GOLD = (240, 196, 92)
GREY = (110, 110, 110)
W, H = 1080, 1350


def font(size, weight='Black'):
    return ImageFont.truetype(FONTS + 'NotoKufiArabic-%s.ttf' % weight, size)


def latfont(size, weight='Bold'):
    return ImageFont.truetype(FONTS + 'NotoSans-%s.ttf' % weight, size)


LAT = set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz/\u2014-.:\u00b7')


def _segs(text):
    """Split into ('ar'|'lat'|'sp', run) so Arabic and Latin punctuation each get a font
    that has the glyph, and spaces become explicit gaps (RTL fonts trim trailing spaces)."""
    segs, cur, curtype = [], '', None
    for ch in text:
        if ch == ' ':
            if cur:
                segs.append((curtype, cur)); cur = ''
            segs.append(('sp', ' ')); curtype = None
            continue
        t = 'lat' if ch in LAT else 'ar'
        if t != curtype and cur:
            segs.append((curtype, cur)); cur = ''
        curtype = t; cur += ch
    if cur:
        segs.append((curtype, cur))
    return segs


def mixed(d, xy, text, size, fill, anchor='ma', ar_weight='Black', lat_weight='Bold'):
    """Draw a mixed Arabic/Latin-punctuation string; Arabic via Raqm RTL, Latin via NotoSans."""
    fa, fl = font(size, ar_weight), latfont(size, lat_weight)
    gap = size * 0.30
    segs = _segs(text)
    total = 0
    for typ, s_ in segs:
        if typ == 'sp':
            total += gap
        else:
            total += d.textlength(s_, font=(fl if typ == 'lat' else fa),
                                  direction=None if typ == 'lat' else 'rtl',
                                  language=None if typ == 'lat' else 'ar')
    cx, y = xy
    x = cx + total / 2 if anchor[0] == 'm' else cx
    for typ, s_ in segs:
        if typ == 'sp':
            x -= gap
            continue
        f = fl if typ == 'lat' else fa
        kw = {} if typ == 'lat' else {'direction': 'rtl', 'language': 'ar'}
        d.text((x, y), s_, font=f, fill=fill, anchor='ra', **kw)
        x -= d.textlength(s_, font=f, **kw)
    return total


AR_D = '٠١٢٣٤٥٦٧٨٩'
EN_D = '0123456789'


def ar(text, digits='en'):
    """Normalise digits: --digits en gives Latin numerals, ar gives Arabic-Indic."""
    src, dst = (AR_D, EN_D) if digits == 'en' else (EN_D, AR_D)
    return text.translate(str.maketrans(src, dst))


def wrap(d, text, f, maxw):
    """Greedy word wrap by measured width."""
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, maxw, maxh, start=64, minsize=34):
    """Largest font size whose wrapped headline fits the box."""
    size = start
    while size >= minsize:
        f = font(size, 'Black')
        lines = wrap(d, text, f, maxw)
        lh = int(size * 1.32)
        if len(lines) * lh <= maxh and max(d.textlength(l, font=f) for l in lines) <= maxw:
            return f, lines, lh
        size -= 2
    f = font(minsize, 'Black')
    return f, wrap(d, text, f, maxw), int(minsize * 1.32)


def fit_single(d, text, maxw, start=112, minsize=58):
    """Largest size that keeps the whole string on one line."""
    size = start
    while size >= minsize:
        f = font(size, 'Black')
        if d.textlength(text, font=f, direction='rtl', language='ar') <= maxw:
            return f, [text]
        size -= 2
    return None, None


def draw_header(d, img):
    d.rectangle([0, 0, W, 150], fill=NAVY)
    d.rectangle([0, 150, W, 158], fill=ORANGE)
    logo = Image.open(os.path.join(ROOT, 'img/logo-b-512.png')).convert('RGBA')
    logo.thumbnail((104, 104), Image.LANCZOS)
    img.paste(logo, (46, 23), logo)
    d.text((W - 60, 75), 'Egy Basketball', font=latfont(46, 'Bold'), fill=WHITE, anchor='rm')


def draw_footer(d, img):
    d.rectangle([0, H - 150, W, H], fill=NAVY)
    d.rectangle([0, H - 158, W, H - 150], fill=ORANGE)
    logo2 = Image.open(os.path.join(ROOT, 'img/logo-b-512.png')).convert('RGBA')
    logo2.thumbnail((84, 84), Image.LANCZOS)
    img.paste(logo2, (60, H - 117), logo2)
    d.text((W - 60, H - 75), 'egybasketball.com', font=latfont(40, 'Bold'), fill=GOLD, anchor='rm')


def draw_series(d, text, y0=None):
    if not text:
        return
    fs = 30
    wtag = int(d.textlength(text, font=font(fs, 'Bold'), direction='rtl', language='ar')) + 56
    x0 = (W - wtag) // 2
    y0 = (H - 150 - 62) if y0 is None else y0
    d.rounded_rectangle([x0, y0, x0 + wtag, y0 + 50], radius=25, fill=NAVY)
    d.text((x0 + wtag // 2, y0 + 25), text, font=font(fs, 'Bold'), fill=ORANGE,
           anchor='mm', direction='rtl', language='ar')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--layout', default='opinion', choices=('opinion', 'guest', 'closing'))
    ap.add_argument('--title', default='')
    ap.add_argument('--name', default='', help='guest layout: the person, verbatim')
    ap.add_argument('--role', default='', help='guest layout: the title/role line, verbatim')
    ap.add_argument('--sub', default='')
    ap.add_argument('--kicker', default='')
    ap.add_argument('--team-a', default='')
    ap.add_argument('--score-a', default='')
    ap.add_argument('--team-b', default='')
    ap.add_argument('--score-b', default='')
    ap.add_argument('--series', default='', help='series tag drawn above the footer, e.g. «من قلب الملعب»')
    ap.add_argument('--digits', default='en', choices=('en', 'ar'))
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    for k in ('title', 'name', 'role', 'series', 'kicker', 'sub', 'team_a', 'team_b', 'score_a', 'score_b'):
        setattr(a, k, ar(getattr(a, k), a.digits))

    img = Image.new('RGB', (W, H), CREAM)
    d = ImageDraw.Draw(img)
    draw_header(d, img)

    if a.layout == 'guest':
        f1, l1 = fit_single(d, a.name, W - 120)
        if f1 is None:
            f1, l1, lh1 = fit(d, a.name, W - 140, 430, start=112)
        else:
            lh1 = int(f1.size * 1.32)
        role_lines = wrap(d, a.role, font(40, 'Bold'), W - 120) if a.role else []
        sub_lines = wrap(d, a.sub, font(29, 'Bold'), W - 150) if a.sub else []
        total = len(l1) * lh1 + (60 if role_lines else 0) + len(role_lines) * 58 \
            + 46 + 6 + 46 + len(sub_lines) * 44
        avail_top, avail_bot = 210, H - 150 - 96
        y = avail_top + max(0, (avail_bot - avail_top - total) // 2)
        for ln in l1:
            mixed(d, (W // 2, y), ln, f1.size, NAVY)
            y += lh1
        if role_lines:
            y += 60
            for ln in role_lines:
                mixed(d, (W // 2, y), ln, 40, NAVY, ar_weight='Bold')
                y += 58
        y += 46
        d.rectangle([(W - 220) // 2, y, (W + 220) // 2, y + 6], fill=ORANGE)
        y += 46
        for ln in sub_lines:
            mixed(d, (W // 2, y), ln, 29, GREY, ar_weight='Bold')
            y += 44
        draw_series(d, a.series)
        draw_footer(d, img)

    elif a.layout == 'closing':
        logo = Image.open(os.path.join(ROOT, 'img/logo-b-512.png')).convert('RGBA')
        logo.thumbnail((330, 330), Image.LANCZOS)
        img.paste(logo, ((W - logo.width) // 2, 400), logo)
        d.text((W // 2, 800), 'Egy Basketball', font=latfont(78, 'Bold'), fill=NAVY, anchor='mm')
        d.rectangle([(W - 220) // 2, 862, (W + 220) // 2, 868], fill=ORANGE)
        d.text((W // 2, 928), 'egybasketball.com', font=latfont(46, 'Bold'), fill=ORANGE, anchor='mm')
        draw_series(d, a.series)
        draw_footer(d, img)

    else:
        y = 196
        if a.kicker:
            mixed(d, (W // 2, y), a.kicker, 30, ORANGE, ar_weight='Bold')
            y += 56
        f, lines, lh = fit(d, a.title, W - 110, 430, start=64)
        for ln in lines:
            mixed(d, (W // 2, y), ln, f.size, NAVY)
            y += lh
        y += 8
        if a.sub:
            for ln in wrap(d, a.sub, font(30, 'Bold'), W - 130):
                mixed(d, (W // 2, y), ln, 30, GREY, ar_weight='Bold')
                y += 46
        y += 14
        d.rectangle([(W - 200) // 2, y, (W + 200) // 2, y + 6], fill=ORANGE)
        y += 40
        top = max(y, 880)
        panel = [50, top, W - 50, top + 250]
        d.rounded_rectangle(panel, radius=26, fill=NAVY)
        cy = top + 118
        d.text((W - 92, cy - 46), a.team_a, font=font(38, 'Bold'), fill=WHITE,
               anchor='rm', direction='rtl', language='ar')
        d.text((W - 92, cy + 34), a.score_a, font=font(96, 'Black'), fill=GOLD, anchor='rm')
        d.text((92, cy - 46), a.team_b, font=font(38, 'Bold'), fill=WHITE,
               anchor='lm', direction='rtl', language='ar')
        d.text((92, cy + 34), a.score_b, font=font(96, 'Black'), fill=GOLD, anchor='lm')
        d.rounded_rectangle([W // 2 - 34, cy - 8, W // 2 + 34, cy + 2], radius=5, fill=WHITE)
        draw_series(d, a.series)
        draw_footer(d, img)

    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    img.save(a.out, quality=95)
    print('saved', a.out, img.size)


if __name__ == '__main__':
    main()
