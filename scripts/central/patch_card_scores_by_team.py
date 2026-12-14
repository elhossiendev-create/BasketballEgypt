# -*- coding: utf-8 -*-
"""Fix score + winner marks inside already-written match cards, using the team page link to
identify which side each score belongs to (so a flipped result is corrected, not just re-typed).

Usage: patch_card_scores_by_team.py ROOT m-id[,m-id...] FILE [FILE...]
"""
import re, sqlite3, sys
ROOT = sys.argv[1]
ids = [int(x) for x in sys.argv[2].split(',') if x.strip().isdigit()]
files = sys.argv[3:]
c = sqlite3.connect('/tmp/central/multi_v3.db')
slug2team = {r[0]: r[1] for r in c.execute('select slug,id from teams')}
mrows = {}
for mid in ids:
    r = c.execute("select team_a_id,score_a,team_b_id,score_b,status from matches where id=?", (mid,)).fetchone()
    if r:
        mrows[mid] = {r[0]: r[1], r[2]: r[3]}
TB = re.compile(r'<span class="tb( win)?"><a class="tl" href="(t-[^"]+)\.html">(.*?)</a><b class="sv">(\d+)</b>(<i class="wchk">✓</i>)?</span>', re.S)
tot = 0
for f in files:
    try:
        s = open(f, encoding='utf8').read()
    except FileNotFoundError:
        print('missing', f); continue
    out = s; changed = 0
    for mid, sc in mrows.items():
        for mu in re.finditer(r'data-mu="m-%d\.html"' % mid, out):
            seg_end = out.find('<small><span class="fin"', mu.end())
            if seg_end < 0:
                seg_end = out.find('</div>', mu.end())
            block = out[mu.end():seg_end]
            sides = list(TB.finditer(block))
            if len(sides) != 2:
                continue
            teams = [slug2team.get(m.group(2)[2:]) for m in sides]
            if any(t not in sc for t in teams):
                continue
            win = max(sc.values())
            new_block = block
            for m in reversed(sides):
                tid = slug2team.get(m.group(2)[2:])
                is_win = sc[tid] == win and sc[tid] != min(sc.values())
                attrs = ' win' if is_win else ''
                chk = '<i class="wchk">✓</i>' if is_win else ''
                new_block = new_block[:m.start()] + '<span class="tb%s"><a class="tl" href="%s.html">%s</a><b class="sv">%d</b>%s</span>' % (
                    attrs, m.group(2), m.group(3), sc[tid], chk) + new_block[m.end():]
            if new_block != block:
                out = out[:mu.end()] + new_block + out[seg_end:]
                changed += 1
    if changed:
        open(f, 'w', encoding='utf8').write(out)
        tot += changed
        print('patched', changed, f)
print('cards patched', tot)
