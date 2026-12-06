# -*- coding: utf-8 -*-
"""Standings tables for the Cairo U14 boys 'مرحلة تحديد المراكز (السوبر)' stage,
generated from the DB at build time. Idempotent (marker block).
Usage: stage_standings.py ROOT [tournament_id]
"""
import sqlite3, sys, re, html, os

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
TID = int(sys.argv[2]) if len(sys.argv) > 2 else 1
DB = '/tmp/central/multi_v3.db'
E = html.escape
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

EN = {}
for r in c.execute('''SELECT t.id, t.name_ar, COALESCE(NULLIF(t.name_en,''), ne.name_en) en
    FROM teams t LEFT JOIN clubs cl ON cl.id=t.club_id
    LEFT JOIN names_en ne ON ne.kind='club' AND ne.name_ar=cl.name_ar'''):
    if r['en']:
        EN[r['id']] = r['en']
EN_AR = {r['name_ar']: r['en'] for r in c.execute('''SELECT t.name_ar, COALESCE(NULLIF(t.name_en,''), ne.name_en) en
    FROM teams t LEFT JOIN clubs cl ON cl.id=t.club_id
    LEFT JOIN names_en ne ON ne.kind='club' AND ne.name_ar=cl.name_ar''') if r['en']}

rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
WIN, LOSS = rule['win_pts'], rule['loss_pts']

rows = c.execute("""SELECT m.id,m.match_date,m.notes,m.score_a,m.score_b,m.status,m.is_walkover,
       m.team_a_id,m.team_b_id,ta.name_ar a,tb.name_ar b
       FROM matches m JOIN stages s ON s.id=m.stage_id
       JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
       WHERE s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.tournament_id=?
         AND m.status!='cancelled' ORDER BY m.match_date,m.id""", (TID,)).fetchall()


def bracket(n):
    n = n or ''
    if 'الأول' in n and 'الرابع' in n:
        return '1-4'
    if 'الخامس' in n:
        return '5-8'
    return None


def pending(bp):
    out = []
    for r in rows:
        if bracket(r['notes']) != bp:
            continue
        if r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None:
            continue
        out.append((r['a'], r['b'], r['match_date']))
    return out


def table(bp):
    st = {}
    for r in rows:
        if bracket(r['notes']) != bp:
            continue
        for tid, name in ((r['team_a_id'], r['a']), (r['team_b_id'], r['b'])):
            st.setdefault(tid, {'id': tid, 'name': name, 'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0})
        if r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None:
            a, b = r['score_a'], r['score_b']
            sa, sb = st[r['team_a_id']], st[r['team_b_id']]
            sa['p'] += 1; sb['p'] += 1
            sa['pf'] += a; sa['pa'] += b; sb['pf'] += b; sb['pa'] += a
            if a > b:
                sa['w'] += 1; sb['l'] += 1
            else:
                sb['w'] += 1; sa['l'] += 1
    lst = []
    for v in st.values():
        pts = v['w'] * WIN + v['l'] * LOSS
        lst.append((pts, v['pf'] - v['pa'], v['pf'], v))
    lst.sort(key=lambda x: (-x[0], -x[1], -x[2]))
    return lst


def render_ar(bp, title):
    lst = table(bp)
    if not lst:
        return ''
    h = ['<h3 style="margin:14px 0 6px;color:#E8590C">%s</h3>' % E(title),
         '<div style="overflow-x:auto"><table class="stt"><thead><tr>'
         '<th>#</th><th>الفريق</th><th>لعب</th><th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفرق</th><th>النقاط</th>'
         '</tr></thead><tbody>']
    for i, (pts, diff, pf, v) in enumerate(lst, 1):
        h.append('<tr><td>%d</td><td class="t">%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td>'
                 '<td>\u200e%+d\u200e</td><td class="pt">%d</td></tr>' % (i, E(v['name']), v['p'], v['w'], v['l'], v['pf'], v['pa'], diff, pts))
    h.append('</tbody></table></div>')
    pend = pending(bp)
    if pend:
        names = '، '.join('%s × %s %s' % (a, b, d) for a, b, d in pend)
        h.append('<p class="stt-note"><b>مؤقت — ناقص ماتش %s</b><br><span>الترتيب نهائي بعد اكتمال الماتش.</span></p>' % E(names))
    return ''.join(h)


def render_en(bp, title):
    lst = table(bp)
    if not lst:
        return ''
    h = ['<h3 style="margin:14px 0 6px;color:#E8590C">%s</h3>' % E(title),
         '<div style="overflow-x:auto"><table class="stt"><thead><tr>'
         '<th>#</th><th>Team</th><th>P</th><th>W</th><th>L</th><th>PF</th><th>PA</th><th>Diff</th><th>Pts</th>'
         '</tr></thead><tbody>']
    for i, (pts, diff, pf, v) in enumerate(lst, 1):
        h.append('<tr><td>%d</td><td class="t">%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td>'
                 '<td>%+d</td><td class="pt">%d</td></tr>' % (i, E(EN.get(v['id'], v['name'])), v['p'], v['w'], v['l'], v['pf'], v['pa'], diff, pts))
    h.append('</tbody></table></div>')
    pend = pending(bp)
    if pend:
        names = ', '.join('%s v %s %s' % (EN_AR.get(a, a), EN_AR.get(b, b), d) for a, b, d in pend)
        h.append('<p class="stt-note"><b>Provisional - missing match: %s</b><br><span>Final standings once the match is played.</span></p>' % E(names))
    return ''.join(h)


CSS = ('<style data-stt="1">.stt{width:100%;max-width:640px;border-collapse:collapse;margin:8px 0 14px;font-size:15px;direction:rtl}'
       '.stt th{background:#1B2A41;color:#fff;padding:8px 6px;text-align:center}'
       '.stt td{padding:7px 6px;border-top:1px solid #f2d9bf;text-align:center;background:#fff}'
       '.stt tr:nth-child(even) td{background:#FFF4E8}.stt td.t{text-align:right;font-weight:700;color:#1B2A41}'
       '.stt td.pt{font-weight:800;color:#E8590C}'
       '.stt-note{margin:-6px 0 16px;padding:8px 12px;background:#fff6ec;border:1px solid #E8590C;border-radius:8px;'
       'color:#8a3410;font-size:14px;line-height:1.7}.stt-note span{color:#666;font-size:13px}@media (max-width:600px){.stt th:nth-child(6),.stt td:nth-child(6),.stt th:nth-child(7),.stt td:nth-child(7){display:none}.stt{font-size:12px;max-width:100%}.stt th,.stt td{padding:6px 3px;font-size:12px}.stt td.t{width:44%;font-size:12.5px;white-space:normal}.stt td.pt{font-weight:900;font-size:13.5px}.stw table{min-width:0}.stw{overflow-x:visible}}</style>')

NAV_AR = ('<div class="jumpnav" dir="rtl"><a href="#standings">الترتيب</a><a href="#results">الماتشات</a></div>'
          '<style data-jn="1">.jumpnav{display:flex;gap:8px;margin:12px 0 10px;position:sticky;top:0;z-index:9;background:#fff;padding:6px 0}'
          '.jumpnav a{flex:1;text-align:center;padding:10px 12px;border-radius:12px;border:2px solid #1B2A41;background:#1B2A41;'
          'color:#fff!important;font-weight:800;font-size:15px;text-decoration:none}.jumpnav a:first-child{background:#E8590C;border-color:#E8590C}'
          '.stw{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%;margin:8px 0 14px}.stw table{min-width:560px}</style>')
NAV_EN = NAV_AR.replace('dir="rtl"','dir="ltr"').replace('الترتيب','Standings').replace('الماتشات','Matches')

AR_BLOCK = (NAV_AR + '<span id="standings"></span><!--STAGESTANDINGS-->' + CSS +
            '<div class="stwrap" id="super-standings"><h2 style="margin:6px 0 2px;color:#1B2A41">جدول ترتيب مرحلة تحديد المراكز (السوبر)</h2>'
            '<p style="font-size:14px;color:#666;margin:0 0 8px">محسوب من نتائج المرحلة المسجلة في قاعدة بيانات الموقع: فوز 2 نقطة، خسارة 1، '
            'والترتيب بالنقاط ثم الفارق ثم النقاط المسجلة. الفريق اللي لسه ما لعبش بيظهر بـ0. لو المجموعة ناقصة ماتش، الجدول بيتعلّم «مؤقت».</p>'
            + render_ar('1-4', 'تحديد المراكز من 1 إلى 4') +
            render_ar('5-8', 'تحديد المراكز من 5 إلى 8') +
            '</div><!--/STAGESTANDINGS-->')

EN_BLOCK = (NAV_EN + '<span id="standings"></span><!--STAGESTANDINGS-->' + CSS.replace('direction:rtl', 'direction:ltr') +
            '<div class="stwrap" id="super-standings"><h2 style="margin:6px 0 2px;color:#1B2A41">Placement stage (Super) standings</h2>'
            '<p style="font-size:14px;color:#666;margin:0 0 8px">Computed from the stage results recorded in the site database: '
            'win 2 points, loss 1, ranked by points, then difference, then points scored. Teams that have not played yet show 0. A group with a missing match is marked provisional.</p>'
            + render_en('1-4', 'Places 1 to 4') +
            render_en('5-8', 'Places 5 to 8') +
            '</div><!--/STAGESTANDINGS-->')

targets = [(ROOT + '/p/c-u14-boys.html', AR_BLOCK, None),
           (ROOT + '/p/s-cairo-u14.html', AR_BLOCK, None),
           (ROOT + '/en/p/en-c-u14-boys.html', EN_BLOCK, None)]

for path, block, anchor in targets:
    if not os.path.exists(path):
        print('missing', path)
        continue
    s = open(path, encoding='utf8').read()
    s = re.sub(r'(<div class="jumpnav".*?</style>)?<span id="standings"></span>?<!--STAGESTANDINGS-->.*?<!--/STAGESTANDINGS-->(<span id="results"></span>)?', '', s, flags=re.S)
    if anchor and anchor in s:
        s = s.replace(anchor, block + anchor, 1)
    else:
        m = re.search(r"<div class='post-body[^>]*>", s) or re.search(r'<div class="nw">', s)
        if not m:
            print('no anchor in', path)
            continue
        s = s[:m.end()] + block + s[m.end():]
    open(path, 'w', encoding='utf8').write(s)
    print('standings injected:', path)
