# -*- coding: utf-8 -*-
"""Make the match cards on team pages agree with the database.

Team pages (p/t-tm-*.html) are rendered once, so a later correction to a match's time or hall
(the region posters moved a hall, a result was recorded) leaves the card showing the old line.
This rewrites the card's tail «انتهت | الوقت | 📍 الملعب» from the DB, keeping any map link the
card already had. A card that already agrees is untouched, and a card with no time and no hall is
never touched. Idempotent.

Usage: team_card_time_sync.py ROOT [--apply]
"""
import glob, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
db = {r['id']: r for r in c.execute("""select m.id, m.match_time, m.status, m.is_walkover, m.score_a, m.score_b,
        v.name_ar vn from matches m left join venues v on v.id=m.venue_id""")}

def ar(t):
    h, m = [int(x) for x in t.split(':')]
    return '%d:%02d %s' % (h % 12 or 12, m, 'ص' if h < 12 else 'م')

TIME = re.compile(r'\d{1,2}:\d{2} [صم]')
CARD = re.compile(r'data-mu="m-(\d+)\.html"')
files = cards = 0
for p in sorted(glob.glob(os.path.join(ROOT, 'p', 't-tm-*.html'))):
    s = io.open(p, encoding='utf8').read(); orig = s
    hits = list(CARD.finditer(s))
    if not hits:
        continue
    out = []; last = 0
    for i, h in enumerate(hits):
        seg_end = hits[i + 1].start() if i + 1 < len(hits) else len(s)
        out.append(s[last:h.start()])
        seg = s[h.start():seg_end]
        last = seg_end
        r = db.get(int(h.group(1)))
        if r is None:
            out.append(seg); continue
        want = []
        if r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None:
            want.append('<span class="fin">انتهت%s</span>' % (' (انسحاب)' if r['is_walkover'] else ''))
        if r['match_time']:
            want.append(ar(r['match_time']))
        if r['vn']:
            want.append('📍 %s' % r['vn'])
        sml = [m for m in re.finditer(r'<small>(.*?)</small>', seg, re.S)
               if '📍' in m.group(1) or TIME.search(m.group(1)) or 'class="fin"' in m.group(1)]
        if not want or not sml:
            out.append(seg); continue
        m = sml[-1]
        cur = m.group(1)
        flat = re.sub(r'\s+', ' ', cur).strip()
        mp = re.search(r'<a class="mp".*?</a>', cur, re.S)
        exp = ' | '.join(want)
        if 'انسحاب' in flat and 'class="fin"' in exp:
            exp = exp.replace('انتهت</span>', 'انتهت (انسحاب)</span>', 1)
        if mp:
            exp = exp + ' ' + mp.group(0)
        if flat == re.sub(r'\s+', ' ', exp).strip():
            out.append(seg); continue
        seg = seg[:m.start(1)] + exp + seg[m.end(1):]
        cards += 1
        out.append(seg)
    out.append(s[last:])
    s = ''.join(out)
    if s != orig:
        files += 1
        if APPLY:
            io.open(p, 'w', encoding='utf8').write(s)
print('team card sync: %d file(s), %d card(s) rewritten | %s' % (files, cards, 'applied' if APPLY else 'dry run'))
