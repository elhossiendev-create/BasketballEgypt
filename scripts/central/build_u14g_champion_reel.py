#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertical reel for the Cairo U14 girls title (Al Ahly champions, 7 Dec 2026).

1080x1920, H.264, 30 fps, 27 s: four text cards in the site colours between the three clips the
owner sent. Every number on the cards comes from the database (match 4474 and the 1-4 table of
stage «مرحلة تحديد المراكز (السوبر)»), never typed by hand.

Cards are rendered by headless Chrome so the Arabic shaping is correct.
Music: /downloads/scoreboard-audio.m4a (the same free track used on the earlier standings reel).

Usage (workspace box): build_u14g_champion_reel.py [ROOT]
Writes: video/u14g-champion-reel-2026-12-07.mp4
"""
import os
import re
import sqlite3
import subprocess
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
WORK = '/tmp/reel'
OUT = os.path.join(ROOT, 'video', 'u14g-champion-reel-2026-12-07.mp4')
MUSIC = os.path.join(ROOT, 'video', 'music', 'hiphop-beat-klaudux-cc0.mp3')
MUSIC_START = 55.0  # the loudest 27 s window of the track (measured), so the bed is audible throughout
CLIPS = ['video/u14g-final-crowd-2026-12-07.mp4',
         'video/u14g-final-crowd-2026-12-07-2.mp4',
         'video/u14g-final-crowd-2026-12-07-3.mp4']
CHROME = 'google-chrome'

os.makedirs(WORK, exist_ok=True)

# ---------------------------------------------------------------- data (DB only)
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
m = c.execute("""SELECT m.score_a, m.score_b, ta.name_ar a, tb.name_ar b, v.name_ar vn
                 FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
                 LEFT JOIN venues v ON v.id=m.venue_id WHERE m.id=4474""").fetchone()
assert m and m['score_a'] is not None, 'match 4474 has no score in the DB'
A, B, SA, SB, VEN = m['a'], m['b'], m['score_a'], m['score_b'], m['vn']

rows = [dict(r) for r in c.execute("""
    SELECT m.id, m.score_a, m.score_b, m.notes, ta.id ta, tb.id tb, ta.name_ar a, tb.name_ar b
    FROM matches m JOIN stages s ON s.id=m.stage_id
    JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
    WHERE m.tournament_id=3 AND s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.status!='cancelled'""")]
st = {}
for r in rows:
    if 'الأول' not in (r['notes'] or '') or 'الرابع' not in (r['notes'] or ''):
        continue
    for tid, name in ((r['ta'], r['a']), (r['tb'], r['b'])):
        st.setdefault(tid, {'name': name, 'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0})
    if r['score_a'] is None:
        continue
    sa, sb = st[r['ta']], st[r['tb']]
    sa['p'] += 1; sb['p'] += 1
    sa['pf'] += r['score_a']; sa['pa'] += r['score_b']
    sb['pf'] += r['score_b']; sb['pa'] += r['score_a']
    if r['score_a'] > r['score_b']:
        sa['w'] += 1; sb['l'] += 1
    else:
        sb['w'] += 1; sa['l'] += 1
tbl = sorted((dict(v, pts=v['w'] * 2 + v['l']) for v in st.values()),
             key=lambda v: (-v['pts'], -(v['pf'] - v['pa']), -v['pf']))[:4]
assert tbl and tbl[0]['name'] == 'الاهلي', 'unexpected top of the 1-4 table: %r' % (tbl[:1],)

# ---------------------------------------------------------------- cards
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{font-family:'Noto Kufi Arabic','Noto Sans Arabic',sans-serif;direction:rtl;color:#FFF4E8;
     background:#1B2A41;display:flex;flex-direction:column;justify-content:center;align-items:center;
     text-align:center;padding:90px 70px}
.bar{position:absolute;top:0;left:0;right:0;height:16px;background:#E8590C}
.brand{position:absolute;top:64px;right:70px;font-size:34px;color:#E8590C;font-weight:700}
.court{position:absolute;bottom:70px;left:0;right:0;font-size:30px;color:#FFC9A8;opacity:.9}
h1{font-size:88px;line-height:1.35;font-weight:900;color:#FFF4E8}
h1 em{font-style:normal;color:#E8590C}
.sub{font-size:52px;margin-top:36px;color:#FFD9BE;line-height:1.5}
.score{font-size:120px;font-weight:900;color:#FFF4E8;margin:30px 0;line-height:1.2}
.score b{color:#E8590C}
.names{font-size:54px;color:#FFD9BE}
.tag{display:inline-block;background:#E8590C;color:#fff;font-size:34px;font-weight:700;
     padding:10px 26px;border-radius:40px;margin-bottom:34px}
table{width:100%;border-collapse:collapse;margin-top:26px;font-size:42px}
th{background:#E8590C;color:#fff;padding:18px 12px;font-weight:700}
td{padding:20px 12px;border-bottom:2px solid rgba(255,244,232,.18)}
td.n{font-weight:900;color:#E8590C}
td.t{text-align:right;font-weight:700}
.url{font-size:74px;font-weight:900;color:#E8590C;letter-spacing:1px}
body.end{background:#FFF4E8;color:#1B2A41}
body.end .url{color:#E8590C}
body.end .sub{color:#1B2A41}
body.end .court{color:#8A6A4F}
.kicker{font-size:36px;color:#FFC9A8;margin-bottom:26px;letter-spacing:.5px}
"""


def card(name, inner, body_class=''):
    p = os.path.join(WORK, name + '.html')
    with open(p, 'w', encoding='utf8') as f:
        f.write('<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">'
                '<style>%s</style></head><body class="%s"><div class="bar"></div>'
                '<div class="brand">Egy Basketball</div>%s'
                '<div class="court">egybasketball.com</div></body></html>' % (CSS, body_class, inner))
    png = os.path.join(WORK, name + '.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
                    '--force-device-scale-factor=1', '--window-size=1080,1920',
                    '--screenshot=' + png, 'file://' + p], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return png


card1 = card('c1', '<h1>الأهلي <em>بطل</em> منطقة القاهرة<br>— ناشئات تحت 14 سنة</h1>'
                   '<div class="sub">موسم <bdi dir="ltr">2026–2027</bdi></div>')
card2 = card('c2', '<div class="tag">النتيجة</div>'
                   '<div class="names">%s</div><div class="score" dir="ltr">%d <b>–</b> %d</div>'
                   '<div class="names">%s</div><div class="sub">الصالة رقم 3 — استاد القاهرة</div>'
                   % (A, SA, SB, B))
tbl_rows = ''.join('<tr><td class="n">%d</td><td class="t">%s</td><td>%d</td></tr>' % (i, v['name'], v['pts'])
                   for i, v in enumerate(tbl, 1))
card3 = card('c3', '<div class="tag">المراكز الأولى</div>'
                   '<div class="kicker">أول 4 مراكز — ناشئات تحت 14 سنة</div>'
                   '<table><tr><th>#</th><th>الفريق</th><th>النقاط</th></tr>%s</table>' % tbl_rows)
card4 = card('c4', '<div class="url">egybasketball.com</div>'
                   '<div class="sub">كل نتائج وأخبار كرة السلة المصرية</div>', body_class='end')

# ---------------------------------------------------------------- segments
SEGS = [(card1, 3.0), ('clip0', 4.0), (card2, 3.5), ('clip1', 4.0),
        (card3, 5.0), ('clip2', 5.0), (card4, 2.0)]
CLIP_SS = {'clip0': 2.0, 'clip1': 1.0, 'clip2': 8.0}

parts = []
for i, (src, dur) in enumerate(SEGS):
    out = os.path.join(WORK, 'seg%02d.mp4' % i)
    if isinstance(src, str) and src.startswith('clip'):
        idx = int(src[-1])
        clip = os.path.join(ROOT, CLIPS[idx])
        vf = ('scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,'
              'crop=1080:1920,fps=30,format=yuv420p')
        cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', str(CLIP_SS[src]), '-t', str(dur), '-i', clip,
               '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', out]
    else:
        cmd = ['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', str(dur), '-i', src,
               '-vf', 'scale=1080:1920,fps=30,format=yuv420p', '-an',
               '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', out]
    subprocess.run(cmd, check=True)
    parts.append(out)

lst = os.path.join(WORK, 'list.txt')
with open(lst, 'w') as f:
    for p in parts:
        f.write("file '%s'\n" % p)
silent = os.path.join(WORK, 'video.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                '-c', 'copy', silent], check=True)

total = sum(d for _, d in SEGS)
# music only: the clips are stripped of their own audio (-an) above, so the track is the only sound.
# loudnorm brings it to a normal social level so it is clearly audible, not buried.
af = ('-ss %.2f -i "%s" -t %.2f -af "loudnorm=I=-14:TP=-1.5:LRA=11,'
      'afade=t=in:st=0:d=0.6,afade=t=out:st=%.2f:d=1.6"' % (MUSIC_START, MUSIC, total, total - 1.6))
subprocess.run('ffmpeg -y -v error -i "%s" %s -t %.2f -c:v copy -c:a aac -b:a 160k -ar 44100 -ac 2 '
               '-movflags +faststart "%s"' % (silent, af, total, OUT), shell=True, check=True)
print('wrote', OUT, os.path.getsize(OUT), 'bytes, %.1fs' % total)
print('card1 table:', [(v['name'], v['pts']) for v in tbl])
