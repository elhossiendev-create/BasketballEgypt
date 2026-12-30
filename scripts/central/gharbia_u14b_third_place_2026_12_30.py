# -*- coding: utf-8 -*-
"""Owner's result via Main (30 Dec 2026): Gharbia U14 boys, third-place play-off, second leg —
غزل المحلة 40 – 27 ماتريكس, Tuesday 29 Dec 2026, at ملعب غزل المحلة. Ghazl took third place and the
bronze medal on the two legs (first leg 41–39 on 22 Dec, already recorded as m-5322).

Match 5323 exists as the scheduled second leg with the wrong orientation (Matrix as the home side),
so it is set to the home side the poster names, with the score, and the bronze line is written on
the play-off stage page as a marked block. Idempotent.
Usage: gharbia_u14b_third_place_2026_12_30.py [ROOT]
"""
import io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
MATCH, STAGE = 5323, 285
GHAZL, MATRIX, VENUE = 308, 337, 173          # ملعب غزل المحلة
START, END = '<!--third-badge-start-->', '<!--third-badge-end-->'
BADGE = (START +
         '<div class="champ" style="background:#F2F5FF;border:1px solid #1B2A41;border-radius:12px;'
         'padding:12px 16px;margin:12px 0;font-weight:800;color:#1B2A41">'
         '🥉 المركز الثالث والميدالية البرونزية: غزل المحلة'
         '<div style="font-weight:600;margin-top:6px">الذهاب ٢٢ ديسمبر: غزل المحلة ٤١ – ٣٩ ماتريكس · '
         'الإياب ٢٩ ديسمبر: غزل المحلة ٤٠ – ٢٧ ماتريكس</div>'
         '</div>' + END)

c = sqlite3.connect(DB)
c.execute('update matches set team_a_id=?, team_b_id=?, score_a=?, score_b=?, venue_id=?, status=? where id=?',
          (GHAZL, MATRIX, 40, 27, VENUE, 'finished', MATCH))
c.commit()
print('m-%d set: غزل المحلة 40 – 27 ماتريكس' % MATCH)

p = os.path.join(ROOT, 'p/st-%d.html' % STAGE)
s = io.open(p, encoding='utf8').read()
s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
m = re.search(r'<h2 class="pt"[^>]*>.*?</h2>', s, re.S)
if m:
    s = s[:m.end()] + BADGE + s[m.end():]
    io.open(p, 'w', encoding='utf8').write(s)
    print('bronze block written on p/st-%d.html' % STAGE)
else:
    print('no anchor in st-%d' % STAGE)
