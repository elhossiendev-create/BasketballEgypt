#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standings video (1080x1920, silent) generated from the DB, same look as the Cairo U14 boys
standings video: navy court background, orange accents, rounded row cards with an orange rank
badge, one scene per placement bracket plus a fixtures scene.

Reads `matches` for one tournament + the «مرحلة تحديد المراكز (السوبر)» stage, scores with the
site's scoring_rules, orders by points, then points difference, then points for. Every number in
the video comes from the database; nothing is typed by hand.

Usage: standings_video.py [ROOT] [--slug SLUG] [--tournament TID] [--date YYYY-MM-DD]
Defaults: ROOT=/tmp/gm SLUG=cairo-u14g TID=3 (Cairo U14 girls)
"""
import os, sys, sqlite3, subprocess, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
argv = sys.argv[2:]
def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default

SLUG = opt('--slug', 'cairo-u14g')
TID = int(opt('--tournament', '3'))
DB = '/tmp/central/multi_v3.db'

W, H, FPS = 1080, 1920, 30
NAVY = (27, 42, 65)
NAVY2 = (34, 50, 78)
CARD = (37, 54, 84)
ORANGE = (232, 89, 12)
CREAM = (255, 244, 232)
WHITE = (255, 255, 255)
GREY = (168, 178, 194)
RTL = {'direction': 'rtl'}

# DejaVu Sans Bold is the only bold family here that carries Arabic letters AND the punctuation
# the data needs: parentheses, «x», «+». The Noto Arabic faces render those as boxes.
BA = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
BR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BL = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

from PIL import Image, ImageDraw, ImageFont

def FA(z):
    return ImageFont.truetype(BA, z)

def FR(z):
    return ImageFont.truetype(BR, z)

def FL(z):
    return ImageFont.truetype(BL, z)

# ---------------------------------------------------------------- data
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
WIN, LOSS = rule['win_pts'], rule['loss_pts']

rows = [dict(r) for r in c.execute("""
    SELECT m.id, m.match_date, m.match_time, m.notes, m.score_a, m.score_b, m.status,
           m.team_a_id ta, m.team_b_id tb, ta.name_ar a, tb.name_ar b
    FROM matches m JOIN stages s ON s.id = m.stage_id
    JOIN teams ta ON ta.id = m.team_a_id JOIN teams tb ON tb.id = m.team_b_id
    WHERE s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.tournament_id = ? AND m.status != 'cancelled'
    ORDER BY m.match_date, m.match_time, m.id""", (TID,))]

def bracket(n):
    n = n or ''
    if 'الأول' in n and 'الرابع' in n:
        return '1-4'
    if 'الخامس' in n:
        return '5-8'
    return None

def played(r):
    return r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None

def table(bp):
    st = {}
    for r in rows:
        if bracket(r['notes']) != bp:
            continue
        for tid, name in ((r['ta'], r['a']), (r['tb'], r['b'])):
            st.setdefault(tid, {'name': name, 'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0})
        if played(r):
            A, B = r['score_a'], r['score_b']
            for tid, mine, other in ((r['ta'], A, B), (r['tb'], B, A)):
                s = st[tid]
                s['p'] += 1; s['pf'] += mine; s['pa'] += other
                if mine > other:
                    s['w'] += 1
                else:
                    s['l'] += 1
    out = []
    for v in st.values():
        v['pts'] = v['w'] * WIN + v['l'] * LOSS
        v['diff'] = v['pf'] - v['pa']
        out.append(v)
    out.sort(key=lambda v: (-v['pts'], -v['diff'], -v['pf'], v['name']))
    return out

done = [r for r in rows if played(r)]
LAST = max((r['match_date'] for r in done), default=None)
NEXT = [r for r in rows if not played(r) and (LAST is None or r['match_date'] > LAST)]
NEXT_DATE = NEXT[0]['match_date'] if NEXT else None
NEXT = [r for r in NEXT if r['match_date'] == NEXT_DATE][:4]

AR_MONTHS = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو',
             8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_DAYS = {0: 'الاثنين', 1: 'الثلاثاء', 2: 'الأربعاء', 3: 'الخميس', 4: 'الجمعة', 5: 'السبت', 6: 'الأحد'}

def ar_date(d):
    y, m, dd = (int(x) for x in d.split('-'))
    wd = datetime.date(y, m, dd).weekday()
    return '%s %d %s %d' % (AR_DAYS[wd], dd, AR_MONTHS[m], y)

def ar_time(t):
    if not t:
        return ''
    hh, mm = (int(x) for x in t.split(':')[:2])
    suf = 'ص' if hh < 12 else 'م'
    h12 = hh % 12 or 12
    return '%d:%02d %s' % (h12, mm, suf)

G1, G2 = table('1-4'), table('5-8')
if not G1 and not G2:
    raise SystemExit('no standings rows for tournament %d' % TID)

# ---------------------------------------------------------------- canvas
def background():
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    line = NAVY2
    d.rectangle([0, 0, W, 14], fill=ORANGE)
    d.rectangle([0, H - 14, W, H], fill=ORANGE)
    # faint court markings
    d.ellipse([540 - 430, 960 - 430, 540 + 430, 960 + 430], outline=line, width=4)
    d.ellipse([540 - 150, 960 - 150, 540 + 150, 960 + 150], outline=line, width=4)
    d.line([0, 960, W, 960], fill=line, width=4)
    d.arc([540 - 300, -260, 540 + 300, 340], 0, 180, fill=line, width=4)
    d.arc([540 - 300, H - 340, 540 + 300, H + 260], 180, 360, fill=line, width=4)
    d.rectangle([-10, 300, 250, H - 300], outline=line, width=4)
    d.rectangle([W - 250, 300, W + 10, H - 300], outline=line, width=4)
    return im

BG = background()

def new_scene():
    im = BG.copy()
    return im, ImageDraw.Draw(im)

def badge(d, cx, cy, n, r=34):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ORANGE)
    d.text((cx, cy), str(n), font=FL(40), fill=WHITE, anchor='mm')

# ---------------------------------------------------------------- scenes
def scene_title():
    im, d = new_scene()
    d.text((W // 2, 300), 'إيجي باسكتبول', font=FA(40), fill=ORANGE, anchor='mm', **RTL)
    d.text((W // 2, 560), 'منطقة القاهرة', font=FA(52), fill=ORANGE, anchor='mm', **RTL)
    d.text((W // 2, 700), 'ناشئات تحت 14 سنة', font=FA(96), fill=WHITE, anchor='mm', **RTL)
    d.text((W // 2, 850), 'نهائيات دوري السوبر', font=FA(66), fill=ORANGE, anchor='mm', **RTL)
    d.rectangle([W // 2 - 130, 950, W // 2 + 130, 960], fill=ORANGE)
    sub = ('ترتيب ونتائج %s' % ar_date(LAST)) if LAST else 'الترتيب'
    d.text((W // 2, 1050), sub, font=FR(42), fill=GREY, anchor='mm', **RTL)
    d.text((W // 2, 1680), 'egybasketball.com', font=FL(34), fill=ORANGE, anchor='mm')
    return im

def scene_group(g, title):
    im, d = new_scene()
    d.text((W // 2, 330), title, font=FA(74), fill=WHITE, anchor='mm', **RTL)
    d.rectangle([W // 2 - 110, 400, W // 2 + 110, 409], fill=ORANGE)
    y = 500
    for i, v in enumerate(g, 1):
        top, h = y, 168
        d.rounded_rectangle([70, top, W - 70, top + h], radius=26, fill=CARD)
        badge(d, W - 70 - 62, top + h // 2, i)
        d.text((W - 70 - 130, top + 52), v['name'], font=FA(50), fill=WHITE, anchor='rm', **RTL)
        d.text((W - 70 - 130, top + 118), 'لعب %d فاز %d خسر %d له %d عليه %d الفارق %s' % (
            v['p'], v['w'], v['l'], v['pf'], v['pa'], ('+' if v['diff'] > 0 else '') + str(v['diff'])),
            font=FR(28), fill=GREY, anchor='rm', **RTL)
        d.text((150, top + 50), str(v['pts']), font=FL(52), fill=ORANGE, anchor='lm')
        d.text((150, top + 116), 'نقطة', font=FR(28), fill=GREY, anchor='lm', **RTL)
        y += h + 22
    d.text((W // 2, 1680), 'egybasketball.com', font=FL(34), fill=ORANGE, anchor='mm')
    return im

def scene_fixtures():
    im, d = new_scene()
    head = ('ماتشات %s' % ar_date(NEXT_DATE)) if NEXT_DATE else 'الماتشات الجاية'
    d.text((W // 2, 330), head, font=FA(66), fill=WHITE, anchor='mm', **RTL)
    d.rectangle([W // 2 - 110, 396, W // 2 + 110, 405], fill=ORANGE)
    y = 500
    for r in NEXT:
        top, h = y, 168
        d.rounded_rectangle([70, top, W - 70, top + h], radius=26, fill=CARD)
        d.text((W - 130, top + 52), '%s × %s' % (r['a'], r['b']), font=FA(44), fill=WHITE, anchor='rm', **RTL)
        d.text((W - 130, top + 120), bracket(r['notes']) or '', font=FR(28), fill=GREY, anchor='rm', **RTL)
        d.text((150, top + h // 2), ar_time(r['match_time']), font=FA(46), fill=ORANGE, anchor='lm', **RTL)
        y += h + 22
    d.text((W // 2, 1560), 'الترتيب قبل ماتشات النهاردة', font=FR(36), fill=GREY, anchor='mm', **RTL)
    d.text((W // 2, 1680), 'egybasketball.com', font=FL(34), fill=ORANGE, anchor='mm')
    return im

scenes = [(scene_title(), 5.5)]
if G1:
    scenes.append((scene_group(G1, 'تحديد المراكز 1-4'), 6.5))
if G2:
    scenes.append((scene_group(G2, 'تحديد المراكز 5-8'), 6.5))
if NEXT:
    scenes.append((scene_fixtures(), 5.5))

# ---------------------------------------------------------------- encode
FADE = 12
os.makedirs(os.path.join(ROOT, 'video'), exist_ok=True)
os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
datestr = LAST or datetime.date.today().isoformat()
out = os.path.join(ROOT, 'video', 'cairo-u14g-standings-%s.mp4' % datestr)
poster = os.path.join(ROOT, 'img', 'cairo-u14g-standings-%s-poster.jpg' % datestr)

scenes[0][0].resize((540, 960)).save(poster, quality=88)

cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
       '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
       '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
total = 0
for idx, (im, secs) in enumerate(scenes):
    n = int(round(secs * FPS))
    for _ in range(n):
        p.stdin.write(im.tobytes())
        total += 1
    if idx < len(scenes) - 1:
        nxt = scenes[idx + 1][0]
        for k in range(FADE):
            p.stdin.write(Image.blend(im, nxt, (k + 1) / (FADE + 1.0)).tobytes())
            total += 1
p.stdin.close()
rc = p.wait()
if rc:
    raise SystemExit('ffmpeg failed rc=%d' % rc)
print('wrote', out, os.path.getsize(out), 'bytes', total, 'frames', '%.1fs' % (total / FPS))
print('wrote', poster, os.path.getsize(poster), 'bytes')
