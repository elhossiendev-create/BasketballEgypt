#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the box-score pages (p/box-<match_id>.html) from the database.

Source of truth: the box_scores / box_team_stats / box_match_meta tables, filled by
box_score_import.py from the official FIBA box score sheets. Every number on the page comes
from those rows; nothing is computed except the column sums used for the self-check that the
player rows add up to the sheet's totals row (printed, and shown on the page as a short line).

Rules honoured here:
  * Arabic RTL page, site colours #E8590C / #1B2A41 / #FFF4E8
  * no technical spec lines in the visible text
  * ages are not known for these players (U20), so the pages stay out of the index (noindex,follow)
  * missing cells print as a dash, never as a guess

Usage: box_score_pages.py [ROOT]
"""
import html
import json
import os
import sqlite3
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
_LINKS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'box-scores', 'links.json')
BOX_LINKS = json.load(open(_LINKS_PATH, encoding='utf-8')) if os.path.exists(_LINKS_PATH) else {}
E = html.escape

MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو',
      8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
LRM = '\u200e'


def fmt_date(d):
    import datetime
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)


def fmt_time(t):
    if not t:
        return ''
    h, m = t.split(':')[:2]
    h = int(h)
    suffix = 'م' if h >= 12 else 'ص'
    h12 = h - 12 if h > 12 else (12 if h == 0 else h)
    return '%d:%s %s' % (h12, m, suffix)


def pct(v):
    return '—' if v is None else ('%.1f' % v)


def shot(made, att, p):
    if made is None and att is None:
        return '—'
    return '%s/%s' % (made if made is not None else 0, att if att is not None else 0)


def num(v, dash=True):
    if v is None:
        return '—' if dash else ''
    return str(v)


def pm(v):
    if v is None:
        return '—'
    return LRM + ('%+d' % v) + LRM


CSS = '''
:root{--or:#E8590C;--nv:#1B2A41;--cr:#FFF4E8}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#FAF6F1;color:#1B2A41;line-height:1.85;direction:rtl}
.topbar{background:var(--nv);padding:10px 18px;display:flex;justify-content:space-between;align-items:center}
.topbar a{color:#fff;text-decoration:none;font-weight:700}
.topbar .brand{color:var(--or);font-size:20px}
.hero{background:linear-gradient(135deg,var(--or) 0%,#C2410C 45%,var(--nv) 100%);color:#fff;padding:30px 18px 32px;text-align:center}
.hero .ribbon{display:inline-block;background:rgba(255,255,255,.16);border:1.5px solid rgba(255,255,255,.55);border-radius:999px;padding:4px 18px;font-size:14px;margin-bottom:12px}
.hero h1{font-size:25px;line-height:1.5;max-width:860px;margin:0 auto 10px}
.hero .sc{font-size:34px;font-weight:800;letter-spacing:1px;margin:6px 0 8px}
.hero p{max-width:760px;margin:0 auto;font-size:15px;color:#FFE8D6}
.wrap{max-width:1000px;margin:0 auto;padding:22px 14px 56px}
h2{font-size:20px;margin:26px 0 8px;color:var(--nv);border-right:5px solid var(--or);padding-right:10px}
h3{font-size:16px;margin:16px 0 6px;color:var(--or)}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:6px 0 12px}
table.bx{width:100%;border-collapse:collapse;font-size:13.5px;direction:rtl;white-space:nowrap}
table.bx th{background:var(--nv);color:#fff;padding:7px 5px;text-align:center;font-size:12.5px;font-weight:700}
table.bx th.g{background:#2c4260}
table.bx td{padding:6px 5px;border-top:1px solid #f2d9bf;text-align:center;background:#fff}
table.bx tr:nth-child(even) td{background:var(--cr)}
table.bx td.n{text-align:right;font-weight:700;min-width:150px}
table.bx tr.tot td{background:#FFE6D2;font-weight:800;border-top:2px solid var(--or)}
table.bx tr.team td{background:#F4EFE8;color:#7a5b43;font-size:12.5px;font-weight:700}
table.bx tr.dnp td{color:#9a8b7d}
table.bx td.pts{font-weight:800;color:var(--or)}
table.q{width:100%;max-width:520px;border-collapse:collapse;margin:6px auto 14px;font-size:14px}
table.q th{background:var(--nv);color:#fff;padding:7px 6px}
table.q td{padding:7px 6px;border-top:1px solid #f2d9bf;text-align:center;background:#fff}
table.q td.t{text-align:right;font-weight:700}
table.q tr:nth-child(even) td{background:var(--cr)}
table.cmp{width:100%;border-collapse:collapse;font-size:14px;margin:6px 0 12px}
table.cmp th{background:var(--nv);color:#fff;padding:7px 6px;font-size:13px}
table.cmp td{padding:7px 6px;border-top:1px solid #f2d9bf;text-align:center;background:#fff}
table.cmp td.l{text-align:right;font-weight:700}
table.cmp tr:nth-child(even) td{background:var(--cr)}
.meta{background:var(--cr);border:2px solid var(--or);border-radius:14px;padding:12px 16px;margin:18px 0;font-size:14.5px}
.meta b{color:#8a3410}
.fx{list-style:none;padding:0;margin:6px 0 12px}
.fx li{background:#fff;border:1px solid #f2d9bf;border-radius:12px;padding:8px 12px;margin:0 0 8px;font-size:15px}
.fx a{color:var(--nv);text-decoration:none;font-weight:700}
.fx .sc{margin-inline-start:8px;color:var(--or);font-weight:800}
.note{font-size:13.5px;color:#6b5744;margin:10px 0 0}
.chk{font-size:13.5px;color:#1f6b3a;margin:6px 0 0}
.foot{background:var(--nv);color:#FFE8D6;text-align:center;padding:18px;font-size:14px}
.foot a{color:var(--or);font-weight:700}
.crumbs{font-size:14px;color:#8A6A4F;margin-bottom:8px}
.crumbs a{color:var(--or);text-decoration:none}
.nav{background:#1B2A41;padding:8px 10px;text-align:center;font-size:14px;font-weight:700;line-height:2}
.nav a{color:#fff;text-decoration:none;margin:0 8px;display:inline-block;padding:2px 4px}
@media(max-width:640px){
 .hero h1{font-size:19px}
 .hero .sc{font-size:26px}
 table.bx{font-size:12px}
 table.bx th,table.bx td{padding:5px 3px}
}
'''

NAV = ('<nav class="nav" dir="rtl"><div>'
       + ''.join('<a href="/%s">%s</a>' % (h, t) for h, t in
                 [('', 'الرئيسية'), ('p/news.html', 'الأخبار'), ('p/matches.html', 'المباريات'),
                  ('p/results.html', 'النتائج'), ('p/standings.html', 'الترتيب'),
                  ('p/teams.html', 'الفرق'), ('p/clubs.html', 'الأندية'), ('p/tournaments.html', 'البطولات')])
       + '</div></nav>')


def load():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    c = con.cursor()
    _only = [int(x) for x in sys.argv[2:] if x.isdigit()]
    mids = [r['match_id'] for r in c.execute('SELECT DISTINCT match_id FROM box_scores ORDER BY match_id')]
    if _only:
        mids = [m for m in mids if m in _only]
    out = []
    for mid in mids:
        m = dict(c.execute('SELECT m.*, ta.name_ar a, tb.name_ar b, s.name_ar st, t.name_ar tn '
                           'FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id '
                           'JOIN stages s ON s.id=m.stage_id JOIN tournaments t ON t.id=m.tournament_id '
                           'WHERE m.id=?', (mid,)).fetchone())
        meta = c.execute('SELECT * FROM box_match_meta WHERE match_id=?', (mid,)).fetchone()
        teams = []
        for side, tid, name, score in (('a', m['team_a_id'], m['a'], m['score_a']),
                                       ('b', m['team_b_id'], m['b'], m['score_b'])):
            rows = [dict(r) for r in c.execute(
                'SELECT * FROM box_scores WHERE match_id=? AND team_id=? ORDER BY sort_order', (mid, tid))]
            _row = c.execute('SELECT * FROM box_team_stats WHERE match_id=? AND team_id=?', (mid, tid)).fetchone()
            st = dict(_row) if _row else {}   # a sheet may carry no team-stats block for one side
            for _k in ('q1','q2','q3','q4','pot','pitp_pts','pitp_m','pitp_a','pitp_pct','scp','fbp','fbpt',
                       'bench','biggest_lead','biggest_lead_score','biggest_run','biggest_run_score','ppp','time_with_lead'):
                st.setdefault(_k, None)
            teams.append({'side': side, 'team_id': tid, 'name': name, 'score': score, 'rows': rows, 'st': st})
        out.append({'m': m, 'meta': dict(meta) if meta else {}, 'teams': teams})
    return out


def render_team(g, t):
    players = [r for r in t['rows'] if r['row_type'] == 'player']
    team_row = next((r for r in t['rows'] if r['row_type'] == 'team'), None)
    tot = next((r for r in t['rows'] if r['row_type'] == 'totals'), None)
    h = ['<h2>%s — إحصائيات اللاعبين</h2>' % E(t['name'])]
    # table 1: scoring
    h.append('<h3>التسجيل والدقائق</h3><div class="scroll"><table class="bx"><thead><tr>'
             '<th>اللاعب</th><th>الرقم</th><th>دقائق</th>'
             '<th class="g" colspan="3">رميات الميدان</th>'
             '<th class="g" colspan="3">رميتان</th>'
             '<th class="g" colspan="3">ثلاثيات</th>'
             '<th class="g" colspan="3">رميات حرة</th><th>نقاط</th></tr>'
             '<tr><th></th><th></th><th></th>'
             '<th>ت/م</th><th>%</th><th></th><th>ت/م</th><th>%</th><th></th>'
             '<th>ت/م</th><th>%</th><th></th><th>ت/م</th><th>%</th><th></th><th></th></tr></thead><tbody>')
    def jn(v):
        # the sheet marks starters with '*' and the captain with 'C' next to the number;
        # the page shows those with the ★ and (ك) markers, so the number column keeps digits only
        return E((v or '').replace('*', '').replace('C', '').strip())
    for p in players:
        nm = E(p['name_ar']) + (' (ك)' if p['is_captain'] else '')
        star = '★ ' if p['is_starter'] else ''
        if p['is_dnp']:
            h.append('<tr class="dnp"><td class="n">%s%s</td><td>%s</td><td colspan="14">لم يشارك</td></tr>'
                     % (star, nm, jn(p['jersey'])))
            continue
        h.append('<tr><td class="n">%s%s</td><td>%s</td><td>%s</td>'
                 '<td>%s</td><td>%s</td><td></td>'
                 '<td>%s</td><td>%s</td><td></td>'
                 '<td>%s</td><td>%s</td><td></td>'
                 '<td>%s</td><td>%s</td><td></td>'
                 '<td class="pts">%s</td></tr>'
                 % (star, nm, jn(p['jersey']), E(p['minutes'] or '—'),
                    shot(p['fgm'], p['fga'], p['fg_pct']), pct(p['fg_pct']),
                    shot(p['p2m'], p['p2a'], p['p2_pct']), pct(p['p2_pct']),
                    shot(p['p3m'], p['p3a'], p['p3_pct']), pct(p['p3_pct']),
                    shot(p['ftm'], p['fta'], p['ft_pct']), pct(p['ft_pct']),
                    num(p['pts'])))
    if team_row:
        h.append('<tr class="team"><td class="n">الجهاز الفني</td><td></td><td></td>'
                 '<td colspan="13">أخطاء الجهاز: %s · ريباوند: %s</td></tr>'
                 % (num(team_row['pf']), num(team_row['trb'])))
    if tot:
        h.append('<tr class="tot"><td class="n">المجموع</td><td></td><td>%s</td>'
                 '<td>%s</td><td>%s</td><td></td><td>%s</td><td>%s</td><td></td>'
                 '<td>%s</td><td>%s</td><td></td><td>%s</td><td>%s</td><td></td>'
                 '<td class="pts">%s</td></tr>'
                 % (E(tot['minutes'] or ''), shot(tot['fgm'], tot['fga'], tot['fg_pct']), pct(tot['fg_pct']),
                    shot(tot['p2m'], tot['p2a'], tot['p2_pct']), pct(tot['p2_pct']),
                    shot(tot['p3m'], tot['p3a'], tot['p3_pct']), pct(tot['p3_pct']),
                    shot(tot['ftm'], tot['fta'], tot['ft_pct']), pct(tot['ft_pct']), num(tot['pts'])))
    h.append('</tbody></table></div>')

    # table 2: the rest
    h.append('<h3>الريباوند والتمريرات والأخطاء</h3><div class="scroll"><table class="bx"><thead><tr>'
             '<th>اللاعب</th><th class="g" colspan="3">ريباوند</th>'
             '<th class="g" colspan="4">تمريرات وسرقات</th>'
             '<th class="g" colspan="2">أخطاء</th><th>+/-</th><th>EF</th><th>الترتيب</th></tr>'
             '<tr><th></th><th>هجوم</th><th>دفاع</th><th>مجموع</th>'
             '<th>تمريرات</th><th>مفقودة</th><th>سرقات</th><th>صد</th>'
             '<th>له</th><th>عليه</th><th></th><th></th><th></th></tr></thead><tbody>')
    # rank by efficiency inside this team's table (1 = highest EF), ties share the place
    effs = sorted({p['eff'] for p in players if not p['is_dnp'] and p['eff'] is not None}, reverse=True)
    place = {v: i + 1 for i, v in enumerate(effs)}
    for p in players:
        if p['is_dnp']:
            h.append('<tr class="dnp"><td class="n">%s%s</td><td colspan="12">لم يشارك</td></tr>'
                     % ('★ ' if p['is_starter'] else '', E(p['name_ar']) + (' (ك)' if p['is_captain'] else '')))
            continue
        h.append('<tr><td class="n">%s%s</td>'
                 '<td>%s</td><td>%s</td><td>%s</td>'
                 '<td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class="rk">%s</td></tr>'
                 % ('★ ' if p['is_starter'] else '',
                    E(p['name_ar']) + (' (ك)' if p['is_captain'] else ''),
                    num(p['orb']), num(p['drb']), num(p['trb']),
                    num(p['ast']), num(p['tov']), num(p['st']), num(p['blk']),
                    num(p['pf']), num(p['fd']), pm(p['plus_minus']), num(p['eff']),
                    place.get(p['eff'], '-')))
    if tot:
        h.append('<tr class="tot"><td class="n">المجموع</td>'
                 '<td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td>%s</td><td>%s</td><td>%s</td><td>%s</td><td></td></tr>'
                 % (num(tot['orb']), num(tot['drb']), num(tot['trb']), num(tot['ast']), num(tot['tov']),
                    num(tot['st']), num(tot['blk']), num(tot['pf']), num(tot['fd']),
                    pm(tot['plus_minus']), num(tot['eff'])))
    h.append('</tbody></table></div>')
    return ''.join(h)



def _minsec(v):
    """'27:36' -> 1656 ثانية (لكسر التعادل بدقايق اللعب)."""
    if not v:
        return 0
    parts = str(v).split(':')
    try:
        return int(parts[0]) * 60 + (int(parts[1]) if len(parts) > 1 else 0)
    except ValueError:
        return 0


def _jersey(v):
    try:
        return int(str(v or '0').replace('*', '').replace('C', '').strip() or 0)
    except ValueError:
        return 999


def rank_key(r):
    """قاعدة كسر التعادل المعتمدة (المالك عبر Main، ٢٦ ديسمبر ٢٠٢٦):
    الكفاءة (EF) ← النقاط ← الريباوند ← دقايق اللعب ← رقم القميص (الأصغر أولاً)."""
    return (-(r['eff'] if r['eff'] is not None else -999),
            -(r['pts'] or 0),
            -(r['trb'] or 0),
            -_minsec(r['minutes']),
            _jersey(r['jersey']))


def honours(g):
    """أفضل لاعب في المباراة — تقييم الموقع (كفاءة EF) + أفضل ٥ لاعبات لكل فريق — الترتيب بعمود الكفاءة (EF) زي الكشف الرسمي،
    وبكسر التعادل الموثّق في rank_key."""
    teams = g['teams']

    def ranked(t):
        pl = [r for r in t['rows'] if r['row_type'] == 'player' and not r['is_dnp']]
        pl.sort(key=rank_key)
        return pl

    pool = [(t, r) for t in teams for r in ranked(t)]
    if not pool:
        return []
    pool.sort(key=lambda tr: rank_key(tr[1]))
    mt, mv = pool[0]
    out = ['<h2>أفضل لاعبة في المباراة — تقييم الموقع (كفاءة EF)</h2>',
           '<div class="mvp" style="border:1px solid #E8590C;border-radius:10px;padding:10px 14px;'
           'background:#FFF4E8;margin:6px 0 14px">',
           '<div style="font-size:19px;font-weight:700">%s</div>' % E(mv['name_ar']),
           '<div style="font-weight:400;font-size:14px;margin:2px 0 4px"><span>رقم</span> %s · %s</div>'
           % (E((mv['jersey'] or '').replace('*', '').replace('C', '').strip()), E(mt['name'])),
           '<div style="margin-top:4px"><span>نقاط</span> %s · <span>ريباوند</span> %s · <span>أسيست</span> %s'
           ' · <span>سرقات</span> %s · <span>كفاءة</span> <b>%s</b></div>'
           % (num(mv['pts']), num(mv['trb']), num(mv['ast']), num(mv['st']), num(mv['eff'])),
           '</div>',
           '<h2>أفضل ٥ لاعبات في كل فريق</h2>',
           '<p class="tb-note" style="color:#666;font-size:13px;margin:0 0 8px">الترتيب بالكفاءة، وعند التعادل: النقاط، '
           'ثم الريباوند، ثم دقايق اللعب، ثم رقم القميص.</p>']
    for t in teams:
        out.append('<h3>%s</h3>' % E(t['name']))
        out.append('<div class="scroll"><table class="bx"><thead><tr><th>الرقم</th><th>اللاعبة</th>'
                   '<th>نقاط</th><th>ريباوند</th><th>أسيست</th><th>كفاءة</th></tr></thead><tbody>')
        for r in ranked(t)[:5]:
            out.append('<tr><td>%s</td><td class="n">%s</td><td>%s</td><td>%s</td><td>%s</td><td><b>%s</b></td></tr>'
                       % (E((r['jersey'] or '').replace('*', '').replace('C', '').strip()),
                          E(r['name_ar']) + (' (ك)' if r['is_captain'] else ''),
                          num(r['pts']), num(r['trb']), num(r['ast']), num(r['eff'])))
        out.append('</tbody></table></div>')
    return out


def render(g, siblings=None):
    m, meta, teams = g['m'], g['meta'], g['teams']
    A, B = teams[0], teams[1]
    mid = m['id']
    slug = 'box-%d' % mid
    url = SITE + '/p/' + slug + '.html'
    game_no = meta.get('game_no')
    ribbon = '%s · %s · مباراة %s' % (m['st'], m['tn'], game_no) if game_no else '%s · %s' % (m['st'], m['tn'])

    TITLE = '%s × %s: إحصائيات المباراة كاملة' % (A['name'], B['name'])
    DESC = ('إحصائيات لاعبي %s و%s كاملة في %s: النقاط والرميات والريباوند والتمريرات والأخطاء والتقييم، '
            'منقولة من ورقة الإحصاء الرسمية للاتحاد.' % (A['name'], B['name'], m['st']))
    if len(DESC) > 158:
        DESC = DESC[:155].rsplit(' ', 1)[0] + '...'

    when = fmt_date(m['match_date'])
    if m['match_time']:
        when += ' · ' + fmt_time(m['match_time'])
    sub = when + (' · ' + E(meta['venue_note']) if meta.get('venue_note') else '')

    # quarters
    q = ['<table class="q"><thead><tr><th>الفريق</th><th>الربع 1</th><th>الربع 2</th><th>الربع 3</th>'
         '<th>الربع 4</th><th>المجموع</th></tr></thead><tbody>']
    for t in teams:
        st = t['st']
        q.append('<tr><td class="t">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td><b>%s</b></td></tr>'
                 % (E(t['name']), num(st['q1']), num(st['q2']), num(st['q3']), num(st['q4']), t['score']))
    q.append('</tbody></table>')

    # team comparison
    sa, sb = A['st'], B['st']
    cmp_rows = [
        ('نقاط من مفقودة الخصم', num(sa['pot']), num(sb['pot'])),
        ('نقاط من داخل المنطقة', '%s (%s/%s · %s%%)' % (num(sa['pitp_pts']), num(sa['pitp_m']), num(sa['pitp_a']), pct(sa['pitp_pct'])),
         '%s (%s/%s · %s%%)' % (num(sb['pitp_pts']), num(sb['pitp_m']), num(sb['pitp_a']), pct(sb['pitp_pct']))),
        ('نقاط الفرصة الثانية', num(sa['scp']), num(sb['scp'])),
        ('نقاط الهجمة السريعة', num(sa['fbp']), num(sb['fbp'])),
        ('نقاط الهجمة السريعة من مفقودة', num(sa['fbpt']), num(sb['fbpt'])),
        ('نقاط البدلاء', num(sa['bench']), num(sb['bench'])),
        ('أكبر تقدم', '%s (%s)' % (num(sa['biggest_lead']), E(sa['biggest_lead_score'] or '—')),
         '%s (%s)' % (num(sb['biggest_lead']), E(sb['biggest_lead_score'] or '—'))),
        ('أكبر سلسلة نقاط', '%s (%s)' % (num(sa['biggest_run']), E(sa['biggest_run_score'] or '—')),
         '%s (%s)' % (num(sb['biggest_run']), E(sb['biggest_run_score'] or '—'))),
        ('نقاط لكل استحواذ', ('%.2f' % sa['ppp']) if sa['ppp'] is not None else '—',
         ('%.2f' % sb['ppp']) if sb['ppp'] is not None else '—'),
        ('مدة التقدم', E(sa['time_with_lead'] or '—'), E(sb['time_with_lead'] or '—')),
        ('تغييرات التقدم', num(meta.get('lead_changes')), ''),
        ('مرات التعادل', num(meta.get('times_tied')), ''),
    ]
    cmpH = ['<table class="cmp"><thead><tr><th>البند</th><th>%s</th><th>%s</th></tr></thead><tbody>'
            % (E(A['name']), E(B['name']))]
    for label, va, vb in cmp_rows:
        cmpH.append('<tr><td class="l">%s</td><td>%s</td><td>%s</td></tr>' % (label, va, vb))
    cmpH.append('</tbody></table>')

    # self-check: player points must add up to the sheet total
    chk = []
    for t in teams:
        ssum = sum((r['pts'] or 0) for r in t['rows'] if r['row_type'] == 'player')
        tot = next((r['pts'] for r in t['rows'] if r['row_type'] == 'totals'), None)
        ok = (ssum == tot)
        chk.append((t['name'], ssum, tot, ok))
    # the self-check only means something when the sheet carries player rows: a sheet that publishes
    # team totals alone (no player breakdown) would otherwise print a false warning on a public page
    if any(t['rows'] and any(r['row_type'] == 'player' for r in t['rows']) for t in teams):
        chk_line = ('<p class="chk">✔ مجموع نقاط اللاعبين مطابق لسطر المجموع في الورقة: %s.</p>'
                    % ' · '.join('%s %d' % (E(n), s) for n, s, t_, ok in chk)) if all(x[3] for x in chk) else \
                   ('<p class="note">تنبيه: مجموع نقاط اللاعبين لا يطابق سطر المجموع في الورقة (%s).</p>'
                    % ' · '.join('%s: لاعبون %s / مجموع %s' % (E(n), s, t_) for n, s, t_, ok in chk if not ok))
    else:
        chk_line = ''

    meta_lines = []
    if meta.get('crew_chief'):
        meta_lines.append('<b>رئيس الطاقم:</b> %s' % E(meta['crew_chief']))
    if meta.get('umpires'):
        meta_lines.append('<b>الحكام:</b> %s' % E(meta['umpires'].replace(' | ', ' · ')))
    if meta.get('attendance'):
        meta_lines.append('<b>الحضور:</b> %s' % E(str(meta['attendance'])))
    if meta.get('duration'):
        meta_lines.append('<b>مدة المباراة:</b> %s' % E(meta['duration']))
    if meta.get('report_generated'):
        meta_lines.append('<b>وقت التقرير:</b> %s' % E(meta['report_generated']))
    if meta.get('source_note'):
        meta_lines.append('<b>ملاحظة المصدر:</b> %s' % E(meta['source_note']))

    body = ['<div class="wrap">',
            '<div class="crumbs"><a href="/">الرئيسية</a> › <a href="/p/matches.html">المباريات</a> › '
            '<a href="/p/results.html">النتائج</a> › %s</div>' % E('%s × %s' % (A['name'], B['name'])),
            '<h2 style="margin-top:6px">نتيجة الأرباع</h2>', ''.join(q)]
    body += honours(g)
    body += [render_team(g, A), render_team(g, B),
            '<h2>إحصائيات الفريقين</h2>', ''.join(cmpH), chk_line]
    if siblings and len(siblings) > 1:
        body.append('<h2>مباريات %s</h2><ul class="fx">' % E(m['st']))
        for sid, sa_, sb_, ssa, ssb in siblings:
            body.append('<li><a href="box-%d.html">%s × %s</a><span class="sc">%s – %s</span></li>'
                        % (sid, E(sa_), E(sb_), LRM + str(ssa) + LRM, LRM + str(ssb) + LRM))
        body.append('</ul>')
    if meta_lines:
        body.append('<div class="meta">%s</div>' % '<br>'.join(meta_lines))
    body.append('<p class="note">الأرقام منقولة كما وردت في ورقة الإحصاء الرسمية للاتحاد المصري لكرة السلة، '
                'بما فيها سطر المجموع. الأسماء المنقولة بالحروف اللاتينية مكتوبة زي ما هي في الورقة. '
                '★ أساسي · (ك) كابتن.</p>')
    rel = BOX_LINKS.get(str(mid)) or []
    if rel:
        body.append('<p class="note"><b>صفحات مرتبطة:</b> ' +
                    ' · '.join('<a href="%s">%s</a>' % (h, E(t)) for h, t in rel) + '</p>')
    body.append('<p class="note"><a href="/p/matches.html">كل المباريات</a> · '
                '<a href="/p/results.html">النتائج</a> · <a href="/p/tournaments.html">البطولات</a></p>')
    body.append('</div>')

    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": TITLE, "description": DESC,
          "url": url, "inLanguage": "ar",
          "isPartOf": {"@type": "WebSite", "name": "Egy Basketball", "url": SITE}}

    page = ['<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            '<title>%s</title>' % E(TITLE),
            '<meta name="description" content="%s">' % E(DESC),
            '<link rel="canonical" href="%s">' % url,
            '<meta name="robots" content="noindex,follow">',
            '<meta property="og:title" content="%s">' % E(TITLE),
            '<meta property="og:description" content="%s">' % E(DESC),
            '<meta property="og:type" content="article">',
            '<meta property="og:url" content="%s">' % url,
            '<meta property="og:locale" content="ar_EG">',
            '<meta property="og:image" content="%s/img/og-default-ar.jpg">' % SITE,
            '<meta name="twitter:card" content="summary_large_image">',
            '<style>%s</style>' % CSS,
            '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False),
            '</head>\n<body>',
            '<div class="topbar"><a class="brand" href="/">Egy Basketball</a>'
            '<a href="/p/matches.html">المباريات</a></div>',
            NAV,
            '<header class="hero"><div class="ribbon">%s</div>' % E(ribbon),
            '<h1>%s × %s</h1>' % (E(A['name']), E(B['name'])),
            '<div class="sc">%s %s &ndash; %s %s</div>' % (E(A['name']), LRM + str(A['score']) + LRM,
                                                          LRM + str(B['score']) + LRM, E(B['name'])),
            '<p>%s</p>' % sub,
            '</header>',
            ''.join(body),
            '<footer class="foot">الأرقام من ورقة الإحصاء الرسمية · <a href="/">egybasketball.com</a></footer>',
            '</body></html>']
    # boys' sheets get masculine wording (the block was first written for the women's boxes)
    page_s = '\n'.join(page)
    _gc = sqlite3.connect(DB)
    _g = _gc.execute('SELECT a.gender FROM matches m JOIN tournaments t ON t.id=m.tournament_id '
                     'JOIN age_groups a ON a.id=t.age_group_id WHERE m.id=?', (mid,)).fetchone()
    _gc.close()
    if _g and (_g[0] or '').upper() == 'M':
        page_s = page_s.replace('لاعبات', 'لاعبين').replace('اللاعبة', 'اللاعب').replace('لاعبة', 'لاعب')
    path = os.path.join(ROOT, 'p', slug + '.html')
    with open(path, 'w', encoding='utf8') as f:
        f.write(page_s)
    print('wrote %s (%d bytes) title=%d desc=%d' % (path, os.path.getsize(path), len(TITLE), len(DESC)))
    return {'match_id': mid, 'slug': slug, 'url': url, 'title': TITLE, 'desc': DESC,
            'teams': [A['name'], B['name']], 'score': [A['score'], B['score']],
            'check': [{'team': n, 'players': s, 'totals': t_, 'ok': ok} for n, s, t_, ok in chk]}


def main():
    games = load()
    out = []
    for g in games:
        m = g['m']
        sib = []
        for h in games:
            if h['m']['tournament_id'] == m['tournament_id'] and h['m']['stage_id'] == m['stage_id']:
                t = h['teams']
                sib.append((h['m']['id'], t[0]['name'], t[1]['name'], t[0]['score'], t[1]['score']))
        out.append(render(g, sib))
    with open('/tmp/box_pages.json', 'w', encoding='utf8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for o in out:
        print(o['url'], o['score'], o['check'])


if __name__ == '__main__':
    main()
