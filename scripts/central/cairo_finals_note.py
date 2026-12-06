# -*- coding: utf-8 -*-
"""Add a visible note linking the Cairo zone 2026-2027 finals regulations news item
on every Cairo finals match page (p/m-<id>.html) and competition page (p/c-*.html)
that contains a finals match. Finals stage = name has نهائي or السوبر or تحديد المراكز,
in a Cairo-region tournament. Idempotent via <!--finals-note--> marker.
Usage: cairo_finals_note.py ROOT
"""
import sys, os, re, glob, sqlite3
R = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
c = sqlite3.connect('/tmp/central/multi_v3.db')
ids = [str(r[0]) for r in c.execute("""
select m.id from matches m
join stages st on st.id=m.stage_id
join tournaments t on t.id=m.tournament_id
join regions rg on rg.id=t.region_id
where rg.name_ar='القاهرة' and m.status<>'cancelled'
and (st.name_ar like '%نهائي%' or st.name_ar like '%السوبر%' or st.name_ar like '%تحديد المراكز%' or st.stage_type='knockout')""")]
NOTE = ('<div class="tn" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
        'padding:10px 14px;margin:12px 0"><!--finals-note--><b>التعليمات التنظيمية لنهائيات منطقة القاهرة 2026-2027:</b> '
        '<a href="news-cairo-zone-finals-regulations-2026-2027.html">اقرأ نص التعليمات كما أعلنها مجلس إدارة منطقة القاهرة</a>.</div>')
MARK = '<!--finals-note-->'
nm = nc = 0
for mid in ids:
    f = os.path.join(R, 'p', 'm-%s.html' % mid)
    if not os.path.exists(f):
        continue
    s = open(f, encoding='utf8').read()
    if MARK in s:
        continue
    anchor = '<p><a href="matches.html">كل المباريات</a></p>'
    if anchor in s:
        s = s.replace(anchor, NOTE + anchor, 1)
        open(f, 'w', encoding='utf8').write(s)
        nm += 1
for f in glob.glob(os.path.join(R, 'p', 'c-*.html')):
    s = open(f, encoding='utf8').read()
    if MARK in s:
        continue
    hit = None
    for m_ in re.finditer(r'<div class="mc[^"]*" data-mu="m-(\d+)\.html">', s):
        if m_.group(1) in ids and (hit is None or m_.start() < hit):
            hit = m_.start()
    if hit is None:
        continue
    s = s[:hit] + NOTE + s[hit:]
    open(f, 'w', encoding='utf8').write(s)
    nc += 1
print('finals-note match pages', nm, 'comp pages', nc)
