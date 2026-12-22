# -*- coding: utf-8 -*-
"""Public pages for the Gezira U14 girls roster (Cairo region 2026/27), published WITH names.

Owner consent (22 Dec 2026, his words relayed by Main): «اه طبعا اساميهم تظهر».
Recorded in player_name_consent so minor_names_guard.py stops treating these 14 names as private.

Writes:
  * p/t-tm-00006.html — a stats block under the Cairo U14 girls section, names linked to each page
  * p/player-gezira-u14g-<jersey>.html — one page per player: name, team, shirt, season stats

Usage: gezira_u14g_public.py [ROOT] [--apply]
"""
import html, io, os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TEAM_ID, TOURNAMENT_ID = 6, 3
TEAM_PAGE = 'p/t-tm-00006.html'
SECTION = 'منطقة القاهرة ناشئات تحت 14 سنة'
START, END = '<!--u14g-stats-->', '<!--/u14g-stats-->'
CONSENT_EVIDENCE = 'موافقة المستخدم الصريحة 22 ديسمبر 2026: «اه طبعا اساميهم تظهر» (عن طريق Main)'
E = html.escape

args = [a for a in sys.argv[1:] if not a.startswith('--')]
ROOT = args[0].rstrip('/') if args and args[0].startswith('/') else '/tmp/gm'
APPLY = '--apply' in sys.argv


def slug(jraw):
    return 'player-gezira-u14g-%s.html' % (jraw or '0').replace('/', '-')


def pct(m, a):
    return '%.1f' % (100.0 * m / a) if a else '0.0'


def rows():
    c = sqlite3.connect(DB)
    return c.execute("""select r.jersey_raw, p.id, p.full_name_ar, s.gp, s.minutes,
                               s.fgm, s.fga, s.p3m, s.p3a, s.ftm, s.fta, s.orb, s.drb, s.trb,
                               s.ast, s.tov, s.st, s.blk, s.pf, s.pts, s.ef
                        from rosters r join players p on p.id=r.player_id
                        join player_season_stats s on s.player_id=r.player_id
                             and s.team_id=r.team_id and s.tournament_id=r.tournament_id
                        where r.team_id=? and r.tournament_id=?
                        order by coalesce(r.jersey_number,999), r.id""", (TEAM_ID, TOURNAMENT_ID)).fetchall()


HEAD = ['رقم', 'اللاعبة', 'لعب', 'دقائق', 'تصويب', '%', 'ثلاثيات', '%', 'حرة', '%',
        'هجومي', 'دفاعي', 'إجمالي', 'أسيست', 'فقدان', 'سرقات', 'صد', 'أخطاء', 'نقاط', 'Eff']


def cells(r, link=False):
    (jraw, pid, name, gp, mins, fgm, fga, p3m, p3a, ftm, fta, orb, drb, trb,
     ast, tov, st, blk, pf, pts, ef) = r
    no = jraw if jraw is not None else ''
    who = ('<a href="%s">%s</a>' % (slug(jraw), E(name))) if link else E(name)
    return [no, who, gp, mins or '', '%d/%d' % (fgm, fga), pct(fgm, fga), '%d/%d' % (p3m, p3a), pct(p3m, p3a),
            '%d/%d' % (ftm, fta), pct(ftm, fta), orb, drb, trb, ast, tov, st, blk, pf, pts, ef]


def table(rs, link=True):
    th = ''.join('<th>%s</th>' % E(h) for h in HEAD)
    body = ''.join('<tr>' + ''.join('<td>%s</td>' % (v if isinstance(v, str) and v.startswith('<a ') else E(str(v)))
                                    for v in cells(r, link)) + '</tr>' for r in rs)
    return ('<div style="overflow-x:auto"><table class="stt" style="width:100%;border-collapse:collapse;font-size:13px">'
            '<thead><tr>' + th + '</tr></thead><tbody>' + body + '</tbody></table></div>')


def consent(db):
    db.execute("""CREATE TABLE IF NOT EXISTS player_name_consent(
        player_id INTEGER NOT NULL, tournament_id INTEGER NOT NULL, granted_on TEXT, evidence TEXT,
        PRIMARY KEY(player_id, tournament_id))""")
    for r in rows():
        db.execute("INSERT OR REPLACE INTO player_name_consent (player_id, tournament_id, granted_on, evidence) VALUES (?,?,?,?)",
                   (r[1], TOURNAMENT_ID, '2026-12-22', CONSENT_EVIDENCE))
    db.commit()


def main():
    db = sqlite3.connect(DB)
    rs = rows()
    if not rs:
        print('no rows')
        return
    if APPLY:
        consent(db)
    # 1) team-page block
    tp = os.path.join(ROOT, TEAM_PAGE)
    s = io.open(tp, encoding='utf8').read()
    block = (START +
             '<h3 style="margin:18px 0 8px;font-size:17px">لاعبات وإحصائيات الموسم 2026/2027 — نهائيات منطقة القاهرة</h3>'
             + table(rs) +
             '<p style="font-size:12px;color:#6b7280;margin:6px 0 0">المصدر: كشف لجنة الإحصاء الرسمي '
             '(GEZIRA U14 Girls 26/27 Final Stats). اضغط على اسم اللاعبة لصفحتها وإحصائياتها.</p>' + END)
    s2 = re.sub(re.escape(START) + '.*?' + re.escape(END), '', s, flags=re.S)
    m = re.search(r'<h2[^>]*>[^<]*' + re.escape(SECTION), s2)
    if not m:
        print('section not found in', TEAM_PAGE)
        return
    h2end = s2.find('</h2>', m.start())
    new = s2[:h2end + 5] + block + s2[h2end + 5:]
    if APPLY and new != s:
        io.open(tp, 'w', encoding='utf8').write(new)
    print(TEAM_PAGE, 'block', 'written' if APPLY else 'ready')

    # 2) one page per player
    made = 0
    for r in rs:
        (jraw, pid, name, gp, mins, fgm, fga, p3m, p3a, ftm, fta, orb, drb, trb,
         ast, tov, st, blk, pf, pts, ef) = r
        fn = os.path.join(ROOT, 'p', slug(jraw))
        url = 'https://egybasketball.com/p/' + slug(jraw)
        page = ('<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1">'
                '<title>%s — الجزيرة ناشئات تحت 14 سنة 2026/2027 | Egy Basketball</title>'
                '<meta name="description" content="%s: لاعبة الجزيرة ناشئات تحت 14 سنة، إحصائيات الموسم 2026/2027 في نهائيات منطقة القاهرة.">'
                '<link rel="canonical" href="%s">'
                '<style>body{font-family:system-ui,Tahoma,sans-serif;background:#FFF7EC;color:#1B2A41;margin:0;padding:18px}'
                'main{max-width:900px;margin:auto}h1{font-size:24px;margin:6px 0}h2{font-size:17px;margin:18px 0 8px}'
                'table.stt th,table.stt td{border:1px solid #e5d5c2;padding:5px 6px;text-align:center}'
                'table.stt th{background:#16233a;color:#FFF4E8}'
                'a{color:#B23A2E}.meta{color:#6b7280;font-size:13px}</style></head><body><main>'
                '<p class="meta"><a href="t-tm-00006.html">الجزيرة</a> › <a href="c-u14-girls.html">ناشئات تحت 14 سنة</a></p>'
                '<h1>%s</h1>'
                '<p class="meta">الجزيرة — ناشئات تحت 14 سنة · موسم 2026/2027 · رقم القميص %s · نهائيات منطقة القاهرة</p>'
                '<h2>إحصائيات الموسم</h2>%s'
                '<p class="meta">المصدر: كشف لجنة الإحصاء الرسمي (GEZIRA U14 Girls 26/27 Final Stats).</p>'
                '</main></body></html>') % (E(name), E(name), url, E(name), E(str(jraw or '')), table([r], link=False))
        if APPLY:
            io.open(fn, 'w', encoding='utf8').write(page)
        made += 1
    print('player pages', made, 'written' if APPLY else 'ready')


if __name__ == '__main__':
    main()
