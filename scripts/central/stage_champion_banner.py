# -*- coding: utf-8 -*-
"""Champion banner for a round-robin stage, from the database.

A stage whose every match is finished has a champion only when the top of its table is not tied
(owner rule: a tie on top of a deciding group needs a play-off, never a champion from the table).
The banner names the leader, links the team page and, when the team has a current coach, links the
coach. Written at the top of the competition page and the stage page with <!--STCH--> markers, so it
is idempotent and disappears again if a result is removed.

Usage: stage_champion_banner.py ROOT STAGE_ID [PAGE ...]
"""
import html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
STAGE = int(sys.argv[2])
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
AR = '٠١٢٣٤٥٦٧٨٩'
ar = lambda n: ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))
START, END = '<!--STCH-->', '<!--/STCH-->'

db = sqlite3.connect(DB); db.row_factory = sqlite3.Row

st = db.execute("""select st.id, st.name_ar, t.id tid, t.name_ar tn, r.name_ar rn, s.label sea
                   from stages st join tournaments t on t.id = st.tournament_id
                   join regions r on r.id = t.region_id join seasons s on s.id = t.season_id
                   where st.id = ?""", (STAGE,)).fetchone()
if not st:
    print('stage_champion_banner: stage %d not found' % STAGE); sys.exit(0)

rows = db.execute("select status, score_a, score_b from matches where stage_id=? and status <> 'cancelled'", (STAGE,)).fetchall()
if not rows or any(r['status'] != 'finished' or r['score_a'] is None or r['score_b'] is None for r in rows):
    left = sum(1 for r in rows if r['status'] != 'finished')
    print('stage_champion_banner: stage %d not finished (%d left) — banner held' % (STAGE, left))
    sys.exit(0)

GROUP_NAMES = []
for _a in sys.argv[3:]:
    if _a.startswith('--group-teams='):
        GROUP_NAMES = [x.strip() for x in _a.split('=', 1)[1].split(',') if x.strip()]
table = []
if GROUP_NAMES:
    # a placement stage has no groups of its own: the title group is named on the command line, and the
    # table is computed from that group's own matches only (win 2 / loss 1, the site's rule)
    qs = ','.join('?' * len(GROUP_NAMES))
    rows2 = db.execute("""select m.team_a_id ia, m.team_b_id ib, m.score_a sa, m.score_b sb
                           from matches m join teams ta on ta.id = m.team_a_id join teams tb on tb.id = m.team_b_id
                           where m.stage_id = ? and m.status = 'finished' and m.score_a is not null
                             and ta.name_ar in (%s) and tb.name_ar in (%s)""" % (qs, qs),
                       [STAGE] + GROUP_NAMES + GROUP_NAMES).fetchall()
    acc = {}
    for r in rows2:
        for tid, mine, theirs in ((r['ia'], r['sa'], r['sb']), (r['ib'], r['sb'], r['sa'])):
            a = acc.setdefault(tid, {'pts': 0, 'pf': 0, 'pa': 0, 'w': 0, 'l': 0, 'p': 0})
            a['p'] += 1; a['pf'] += mine; a['pa'] += theirs
            if mine > theirs:
                a['w'] += 1; a['pts'] += 2
            else:
                a['l'] += 1; a['pts'] += 1
    for tid, a in acc.items():
        nm = db.execute('select name_ar from teams where id=?', (tid,)).fetchone()['name_ar']
        table.append({'team_id': tid, 'name_ar': nm, 'pts': a['pts'], 'wins': a['w'], 'losses': a['l'],
                      'played': a['p'], 'diff': a['pf'] - a['pa']})
    table.sort(key=lambda x: (-x['pts'], -x['diff'], -x['wins']))
else:
    table = db.execute("""select s.pts, s.team_id, t.name_ar, s.wins, s.losses, s.played, s.diff
                          from standings s join groups g on g.id = s.group_id join teams t on t.id = s.team_id
                          where g.stage_id = ? order by s.rank""", (STAGE,)).fetchall()
if not table:
    print('stage_champion_banner: no standings for stage %d' % STAGE); sys.exit(0)
top = table[0]
if len(table) > 1 and table[1]['pts'] == top['pts']:
    print('stage_champion_banner: tie on top of stage %d (%s / %s) — play-off needed, banner held'
          % (STAGE, top['name_ar'], table[1]['name_ar']))
    sys.exit(0)

sys.path.insert(0, '/tmp/central')
import team_link as TL
tlink = TL.get(ROOT, st['tid'], top['team_id']) or TL.get(ROOT, None, top['team_id'])
name = E(top['name_ar'])
if tlink:
    name = '<a href="%s" style="color:#fff;text-decoration:underline">%s</a>' % (E(tlink), name)

coach = db.execute("""select c.name, c.honorific, c.profile_slug from coach_assignments a
                      join coaches c on c.id = a.coach_id
                      where a.team_id = ? and a.is_current = 1 and (a.role like 'مدرب%' or a.role = 'المدير الفني')
                        and c.profile_slug is not null order by a.id limit 1""", (top['team_id'],)).fetchone()
coach_line = ''
if coach:
    hon = coach['honorific'] or 'كابتن'
    nm = coach['name'] if str(coach['name']).startswith(hon) else '%s %s' % (hon, coach['name'])
    coach_line = ('<br><span style="font-weight:600;font-size:14px">المدير الفني: '
                  '<a href="%s" style="color:#fff;text-decoration:underline">%s</a></span>'
                  % (E(coach['profile_slug']), E(nm)))

wl_top = top
banner = (START + '<p style="background:#E8590C;color:#fff;border-radius:10px;padding:10px 14px;'
          'font-weight:800;font-size:17px;text-align:center;margin:0 0 10px">🏆 البطل — %s: '
          '%s، %s %s · %s مباريات، %s نقاط%s</p>'
          % (name, E(st['tn']), E(st['rn']), E(st['sea']), ar(wl_top['played'] if wl_top else 0),
             ar(top['pts']), coach_line) + END)

pages = [a for a in sys.argv[3:] if not a.startswith('--')] or ['p/c-u14-girls.html', 'p/st-274.html']
for rel in pages:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('%s: missing' % rel); continue
    s = io.open(p, encoding='utf8').read()
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', s, flags=re.S)
    # insert just inside the post body: take the opening tag's first '>' after its start, so a
    # class attribute containing quotes can never split the tag
    at = s.find("<div class='post-body")
    if at < 0:
        at = s.find('<div class="post-body')
    j = s.find('>', at) if at >= 0 else -1
    if at < 0 or j < 0:
        print('%s: no body anchor' % rel); continue
    s = s[:j + 1] + banner + s[j + 1:]
    # a page that carries the older summary card keeps it in step: the champion it names and the
    # date it calls «آخر تحديث» must match the table, not an earlier build
    rec = '%s (%d–%d)' % (top['name_ar'], top['wins'], top['losses'])
    s = re.sub(r'(<span>البطل</span><b>)[^<]*(</b>)', lambda m: m.group(1) + E(rec) + m.group(2), s, count=1)
    last = db.execute("select max(match_date) from matches where stage_id=? and status='finished'", (STAGE,)).fetchone()[0]
    if last:
        y, mo, d = [int(x) for x in last.split('-')]
        days = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
        import datetime
        wd = days[datetime.date(y, mo, d).weekday()]
        months = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
        # the stage block's own «البطل» line names the champion instead of standing empty
    s = re.sub(r'(<p class="pv-rule">)البطل(</p>)',
               lambda m: m.group(1) + 'البطل: ' + E(top['name_ar']) + ' (' + E(rec.split('(')[1].rstrip(')')) + ')' + m.group(2),
               s, count=1)
    s = re.sub(r'(<span>آخر تحديث</span><b>)[^<]*(</b>)',
                   lambda m: m.group(1) + '%s %d %s %d' % (wd, d, months[mo - 1], y) + m.group(2), s, count=1)
    io.open(p, 'w', encoding='utf8').write(s)
    print('%s: champion banner = %s' % (rel, top['name_ar']))
