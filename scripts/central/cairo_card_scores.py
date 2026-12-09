# -*- coding: utf-8 -*-
"""Put finished results into match cards on Cairo competition pages.

For every card (<div class="mc" data-mu="m-N.html">) whose match is finished in the DB but whose
card shows no score, add the score, the "done" class and the "انتهت" marker, keeping the card's
own team links and layout. Idempotent.

Usage: cairo_card_scores.py [ROOT] [--dry]
"""
import sys, os, re, glob, sqlite3, html

ROOT = '/tmp/gm'
args = [a for a in sys.argv[1:] if not a.startswith('--')]
if args:
    ROOT = args[0]
DRY = '--dry' in sys.argv
E = html.escape
c = sqlite3.connect('/tmp/central/multi_v3.db')


def card_end(s, start):
    i, depth = start, 0
    while True:
        o = s.find('<div', i)
        cl = s.find('</div>', i)
        if cl < 0:
            return -1
        if 0 <= o < cl:
            depth += 1
            i = o + 4
        else:
            depth -= 1
            i = cl + 6
            if depth == 0:
                return i


changed_total = 0
for p in sorted(glob.glob(os.path.join(ROOT, 'p', 'c-*.html'))):
    s = open(p, encoding='utf8').read()
    out, n = s, 0
    pos = 0
    while True:
        m = re.search(r'<div class="mc( done)?" data-mu="m-(\d+)\.html">', out[pos:])
        if not m:
            break
        start = pos + m.start()
        end = card_end(out, start)
        card = out[start:end]
        mid = int(m.group(2))
        pos = end
        row = c.execute('select score_a,score_b,status from matches where id=?', (mid,)).fetchone()
        if not row or row[2] != 'finished' or row[0] is None or row[1] is None:
            continue
        if 'class="sc"' in card or '>%d - %d<' % (row[0], row[1]) in card:
            continue
        new = card
        if 'mc done' not in new[:40]:
            new = new.replace('<div class="mc" data-mu=', '<div class="mc done" data-mu=', 1)
        score = '<span class="sc" dir="ltr">%d - %d</span>' % (row[0], row[1])
        # separator between the two team blocks: "×" (with or without spaces)
        if re.search(r'\s*×\s*', new):
            new = re.sub(r'\s*×\s*', ' ' + score + ' ', new, count=1)
        else:
            new = new.replace('</div><small>', '</div><small>', 1)
            new = new.replace('</span></span>', '</span></span>' + score, 1) if score not in new else new
        if 'class="fin"' not in new:
            new = re.sub(r'(</div>\s*<small>)', r'\1<span class="fin">انتهت</span> | ', new, count=1)
        if new != card:
            out = out[:start] + new + out[end:]
            n += 1
    if n:
        changed_total += n
        print('%-30s cards updated %d' % (os.path.basename(p), n))
        if not DRY:
            open(p, 'w', encoding='utf8').write(out)
print('total cards updated %d%s' % (changed_total, ' (dry)' if DRY else ''))
