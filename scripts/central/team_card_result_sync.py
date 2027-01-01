# -*- coding: utf-8 -*-
"""Turn a fixture-form card on a team page into a result card once the match has a score.

Team pages (p/t-tm-*.html, p/t-team-*.html) are rendered once, so a match played after the page
was written keeps the «A × B» fixture form and the result never shows. This rewrites those cards
from the database in the same markup the team pages already use for finished matches:

  <div class="mc done" data-mu="m-N.html"><small><a href="m-N.html">DATE</a></small>
  <div class="vs"><a class="tl" href="club-cA.html">A</a> <span class="sc">SA - SB</span>
  <a class="tl" href="club-cB.html">B</a></div>
  <small><span class="fin">انتهت</span> | TIME | 📍 VENUE</small></div>

Cards that already carry a score, and matches without a result, are left untouched. Idempotent.
Usage: team_card_result_sync.py ROOT [--apply]
"""
import glob, html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
E = lambda s: html.escape(str(s), quote=True)

c = sqlite3.connect('/tmp/central/multi_v3.db')
teams = {r[0]: (r[1], r[2]) for r in c.execute('select id, name_ar, club_id from teams')}
done = {r[0]: (r[1], r[2], r[3]) for r in c.execute(
    "select id, score_a, score_b, is_walkover from matches where status='finished' and score_a is not null and score_b is not null")}
side = {}
for mid in done:
    r = c.execute('select team_a_id, team_b_id from matches where id=?', (mid,)).fetchone()
    side[mid] = r

DIV = re.compile(r'<div\b[^>]*>|</div>', re.I)
FIX = re.compile(r'<div class="mc" data-mu="m-(\d+)\.html">', re.I)
VS = re.compile(r'<div class="vs">(.*?)</div>', re.S)


def span(s, st):
    d = 0
    for m in DIV.finditer(s, st):
        d += 1 if m.group(0).lower().startswith('<div') else -1
        if d == 0:
            return m.end()
    return None


def team_html(tid):
    name, club = teams.get(tid, (None, None))
    if not name:
        return None
    m = re.match(r'^(.*?)\s*\(([^)]+)\)\s*$', name)
    inner = ('<span class="tnl" dir="ltr">%s</span><span class="tna" dir="rtl">(%s)</span>' % (E(m.group(1)), E(m.group(2)))
             if m else E(name))
    return '<a class="tl" href="club-c%s.html">%s</a>' % (club, inner) if club else '<span class="tb">%s</span>' % inner


total = 0
files = 0
for path in glob.glob(os.path.join(ROOT, 'p', 't-tm-*.html')) + glob.glob(os.path.join(ROOT, 'p', 't-team-*.html')):
    s = io.open(path, encoding='utf8').read()
    out = s
    n = 0
    pos = 0
    while True:
        m = FIX.search(out, pos)
        if not m:
            break
        end = span(out, m.start())
        if end is None:
            pos = m.end()
            continue
        mid = int(m.group(1))
        block = out[m.start():end]
        vm = VS.search(block)
        if mid in done and vm and '×' in vm.group(1):
            a, b = side[mid]
            ha, hb = team_html(a), team_html(b)
            if ha and hb:
                sa, sb, walk = done[mid]
                fin = 'انتهت (انسحاب)' if walk else 'انتهت'
                new_vs = '<div class="vs">%s <span class="sc">%d - %d</span> %s</div>' % (ha, sa, sb, hb)
                nb = block.replace(vm.group(0), new_vs, 1)
                nb = re.sub(r'^<div class="mc"', '<div class="mc done"', nb, count=1)
                tails = list(re.finditer(r'<small>(?!<a)(.*?)</small>', nb, re.S))
                if tails:
                    t = tails[-1]
                    body = t.group(1).strip()
                    nb = nb[:t.start()] + '<small><span class="fin">%s</span>%s</small>' % (
                        fin, (' | ' + body) if body else '') + nb[t.end():]
                out = out[:m.start()] + nb + out[end:]
                n += 1
                pos = m.start() + len(nb)
                continue
        pos = end
    if n:
        total += n
        files += 1
        if APPLY:
            io.open(path, 'w', encoding='utf8').write(out)
print('team_card_result_sync: %d card(s) in %d file(s)%s' % (total, files, '' if APPLY else ' [dry-run]'))
