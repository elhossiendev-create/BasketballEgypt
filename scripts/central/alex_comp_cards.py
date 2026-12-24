# -*- coding: utf-8 -*-
"""Make sure every match of an Alexandria age-group competition page (p/c-alex-*.html) has its card.

Those pages were written by hand once: new matches never appeared on them, so a recorded result
could sit in the database and on the match page while the competition page still ended at the old
list. This walks the database and appends the missing cards, rendered by the site's own
match_card.card(), inside the stage's own <details class="pv-stg"> block — same markup as the cards
already there, nothing else on the page is touched. Idempotent.
Usage: alex_comp_cards.py ROOT [PAGE ...]
"""
import html, os, re, sqlite3, sys, importlib.util

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
ONLY = [a for a in sys.argv[2:] if not a.startswith('--')]
PAGES = {2: 'c-alex-u14-boys.html', 4: 'c-alex-u14-girls.html', 6: 'c-alex-u16-boys.html',
         8: 'c-alex-u16-girls.html', 10: 'c-alex-u18-boys.html', 12: 'c-alex-u18-girls.html',
         14: 'c-alex-u20-boys.html', 16: 'c-alex-u20-girls.html'}
def ld(n):
    sp = importlib.util.spec_from_file_location(n, '/tmp/central/%s.py' % n)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
MC = ld('match_card'); MC.load_coaches(); MC.load_stages(); MC.load_venue_maps(); TL = ld('team_link')
c = sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory = sqlite3.Row
def longdate(ds): return MC.longdate(ds) if ds else ''
def block_span(s, sid):
    m = re.search(r'<details class="pv-stg"[^>]*id="st%d"[^>]*>' % sid, s)
    if not m:
        return None
    i = m.start()
    j = s.find('</details>', i)
    return (i, j + len('</details>'))
total = 0
for tid, fn in PAGES.items():
    if ONLY and fn not in ONLY:
        continue
    path = ROOT + '/p/' + fn
    if not os.path.exists(path):
        continue
    s = open(path, encoding='utf8').read()
    stages = {r['name_ar']: r['id'] for r in c.execute('select id,name_ar from stages where tournament_id=?', (tid,))}
    TNAME = c.execute('select name_ar from tournaments where id=?', (tid,)).fetchone()[0]
    added = 0
    for m in c.execute("""select m.id,m.match_date,m.match_time,m.status,m.score_a,m.score_b,
        ta.name_ar a,ta.id aid,tb.name_ar b,tb.id bid,m.venue_id,v.name_ar vname,m.is_walkover
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        left join venues v on v.id=m.venue_id
        where m.tournament_id=? order by m.match_date,m.id""", (tid,)):
        marker = 'data-mu="m-%d.html"' % m['id']
        sid = c.execute('select stage_id from matches where id=?', (m['id'],)).fetchone()[0]
        # a card is only "already there" when it sits inside its own stage's block: the same match
        # must never be appended to another stage's block (that is how a page ends up with two cards
        # for one match, one of them under the wrong stage).
        _sp = block_span(s, sid)
        had = marker in (s[_sp[0]:_sp[1]] if _sp else s)
        sname = c.execute('select name_ar from stages where id=?', (sid,)).fetchone()[0]
        # render the card the same way the page's own cards are rendered
        try:
            pa = TL.get(ROOT, tid, m['aid']) or ''
            pb = TL.get(ROOT, tid, m['bid']) or ''
            cd = MC.card(TNAME, m['match_date'] or '', m['match_time'] or '',
                         m['a'], pa, m['b'], pb, venue=(m['vname'] or None), pref='',
                         score=((m['score_a'], m['score_b'], bool(m['is_walkover'])) if m['score_a'] is not None else None),
                         mid=m['id'], tids=(m['aid'], m['bid']))
        except Exception as e:
            print('  card error', m['id'], e); continue
        if not cd:
            continue
        if had:
            # replace the existing card element with the fresh one (time/score may have changed)
            i0 = s.find(marker)
            i0 = s.rfind('<div class="mc', 0, i0)
            depth = 0; i = i0; end = None
            while i < len(s):
                if s.startswith('<div', i): depth += 1; i += 4; continue
                if s.startswith('</div>', i):
                    depth -= 1; i += 6
                    if depth == 0: end = i; break
                    continue
                i += 1
            if end:
                s = s[:i0] + cd + s[end:]
                added += 1
            continue
        # insert into the first stage block whose summary names this stage
        blocks = [mm for mm in re.finditer(r'<details class="pv-stg"[^>]*id="st%d"[^>]*>.*?</details>' % sid, s, re.S)]
        if not blocks:
            # the stage has no block on this page yet: open one, in the page's own markup, right after the last stage block
            last = list(re.finditer(r'</details>', s))
            if not last:
                continue
            n_m = c.execute('select count(*) from matches where stage_id=?', (sid,)).fetchone()[0]
            blk_html = ('<details class="pv-stg" id="st%d"><summary><span>%s</span><small style="color:#2e7d32">%d مباراة</small></summary>'
                        '<div class="pv-ms">%s</div></details>') % (sid, sname, n_m, cd)
            pos = last[-1].end()
            s = s[:pos] + blk_html + s[pos:]
            added += 1
            continue
        blk = blocks[0]
        body = blk.group(0)
        j = body.rfind('</div></details>')
        if j < 0:
            continue
        new = body[:j] + cd + body[j:]
        s = s[:blk.start()] + new + s[blk.end():]
        added += 1
    if added:
        open(path, 'w', encoding='utf8').write(s)
    print('%s: cards added %d' % (fn, added))
    total += added
print('total cards added:', total)
