# -*- coding: utf-8 -*-
"""Premier B women 2026/27 — week 13 (return leg): the 8 results + the official EBF standings after it.

Source: the four posters the owner sent on 27 Dec 2026 (two standings after week 13, two results sheets).
Home side = the team printed in blue (the poster's right-hand name); the sheet carries no date, time or
hall, so nothing is invented for those fields.

Writes, idempotently:
  * the 8 round-13 fixtures in the DB (all played, scores from the poster)
  * the two group tables in the DB from the printed standings, and locks those groups so the nightly
    recompute (fix_group_standings.py) never rebuilds them from our still-partial match list
  * imported_standings (tournament 52) = the week-13 printed table, single source
  * the week-13 results + standings blocks on the AR and EN competition pages (markers PBW13 / PBW13T,
    replacing the older week 10/11/12 blocks that showed played matches as fixtures)

Usage: prembw_week13_2026_12_27.py [ROOT]
"""
import datetime as dt
import html
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm')
DB = '/tmp/central/multi_v3.db'
TOUR, STAGE = 52, 122
G1, G2 = 221, 222
STAMP = '27 Dec 2026'
E = html.escape

# (group, home, away, home_score, away_score) — home = the blue team on the poster
MATCHES = [
    (G1, 'وادي دجلة', 'الترام السكندري', 57, 35),
    (G1, 'الغابة', '6 أكتوبر', 57, 74),
    (G1, 'مصر للبترول', 'أصحاب الجياد', 71, 67),
    (G1, 'القاهرة', 'القناة', 65, 30),
    (G2, 'الطيران', 'المعادي', 52, 42),
    (G2, 'العبور', 'راية', 38, 65),
    (G2, 'مركز شباب سموحة', 'ريمو', 47, 60),
    (G2, 'الرواد', 'الشيخ زايد', 51, 30),
]

# printed order kept exactly (rank, name, played, wins, losses, pf, pa, pts)
STANDINGS = {
    G1: [(1, 'وادي دجلة', 13, 13, 0, 829, 471, 26), (2, '6 أكتوبر', 13, 11, 2, 846, 627, 24),
         (3, 'مصر للبترول', 13, 8, 5, 772, 640, 21), (4, 'أصحاب الجياد', 13, 7, 6, 689, 685, 20),
         (5, 'الغابة', 13, 5, 8, 609, 678, 18), (6, 'الترام السكندري', 13, 5, 8, 524, 583, 18),
         (7, 'القاهرة', 13, 3, 10, 452, 603, 16), (8, 'القناة', 13, 0, 13, 463, 897, 13)],
    G2: [(1, 'راية', 13, 11, 2, 710, 536, 24), (2, 'ريمو', 13, 9, 4, 709, 563, 22),
         (3, 'المعادي', 13, 8, 5, 559, 489, 21), (4, 'العبور', 13, 9, 4, 572, 553, 21),
         (5, 'مركز شباب سموحة', 13, 6, 7, 601, 611, 19), (6, 'الطيران', 13, 6, 7, 630, 700, 19),
         (7, 'الرواد', 13, 2, 11, 561, 656, 15), (8, 'الشيخ زايد', 13, 1, 12, 514, 748, 14)],
}

# English names exactly as the site already spells them (teams.name_en), so the English block and
# the English standings pages never name the same club two ways.
EN = {'وادي دجلة': 'Wadi Degla', '6 أكتوبر': '6th of October', 'مصر للبترول': 'Misr Lel Betrol',
      'أصحاب الجياد': 'Ashab El Giyad', 'الغابة': 'El Ghaba', 'الترام السكندري': 'El Tram',
      'القاهرة': 'Cairo', 'القناة': 'El Qanat', 'راية': 'Raya', 'ريمو': 'Remo',
      'المعادي': 'El Maadi', 'العبور': 'El Obour', 'مركز شباب سموحة': 'M.Sh Smouha',
      'الطيران': 'El Tayaran', 'الرواد': 'El Rowad', 'الشيخ زايد': 'Sheikh Zayed'}

SRC = ('بوستر EBF — جدول ترتيب بعد الأسبوع 13 (إياب) — الممتاز ب سيدات 2026/2027 — '
       'وصل من المستخدم 27 ديسمبر 2026')
NOTE = 'جدول الاتحاد الرسمي المطبوع؛ نتايج الأسابيع 1-7 وجزء من الأسبوع 9 لسه بتتجمع في قاعدة بياناتنا'

M13, E13 = '<!--PBW13-->', '<!--/PBW13-->'
M13T, E13T = '<!--PBW13T-->', '<!--/PBW13T-->'
OLD = [('<!--PBW10-->', '<!--/PBW10-->'), ('<!--PBW11-->', '<!--/PBW11-->'),
       ('<!--PBW12-->', '<!--/PBW12-->'), ('<!--PBW12T-->', '<!--/PBW12T-->')]

AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر',
             'نوفمبر', 'ديسمبر']
AR_DAYS = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
EN_DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
             'October', 'November', 'December']


def team_ids(c):
    ids = {}
    for gid in (G1, G2):
        for tid, name in c.execute('select gt.team_id, t.name_ar from group_teams gt '
                                   'join teams t on t.id=gt.team_id where gt.group_id=?', (gid,)):
            ids[name] = tid
    return ids


def upsert_matches(c, ids):
    added = updated = 0
    for gid, home, away, sa, sb in MATCHES:
        a, b = ids[home], ids[away]
        row = c.execute('select id from matches where tournament_id=? and round_no=13 and '
                        '((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))',
                        (TOUR, a, b, b, a)).fetchone()
        if row:
            c.execute('update matches set score_a=?, score_b=?, status=?, group_id=?, stage_id=? where id=?',
                      (sa, sb, 'finished', gid, STAGE, row[0]))
            updated += 1
        else:
            c.execute('insert into matches(tournament_id, stage_id, group_id, team_a_id, team_b_id, '
                      'score_a, score_b, status, round_no) values(?,?,?,?,?,?,?,?,13)',
                      (TOUR, STAGE, gid, a, b, sa, sb, 'finished'))
            added += 1
    return added, updated


def write_standings(c, ids):
    c.execute('create table if not exists official_standings_groups(group_id integer primary key, '
              'source text, updated_at text)')
    for gid, rows in STANDINGS.items():
        c.execute('delete from standings where group_id=?', (gid,))
        for rank, name, p, w, l, pf, pa, pts in rows:
            c.execute('insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) '
                      'values(?,?,?,?,?,?,?,?,?,?,?)',
                      (gid, ids[name], p, w, l, pf, pa, pf - pa, pts, rank, 'official-poster ' + STAMP))
        c.execute('insert or replace into official_standings_groups(group_id,source,updated_at) '
                  'values(?,?,datetime(\'now\'))', (gid, 'EBF poster week 13 ' + STAMP))


def write_imported(c):
    c.execute('delete from imported_standings where tournament_id=?', (TOUR,))
    for gid, rows in STANDINGS.items():
        label = 'المجموعة الأولى' if gid == G1 else 'المجموعة الثانية'
        for rank, name, p, w, l, pf, pa, pts in rows:
            c.execute('insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,'
                      'losses,pf,pa,diff,pts,source,note) values(?,?,?,?,?,?,?,?,?,?,?,?,?)',
                      (TOUR, label, rank, name, p, w, l, pf, pa, pf - pa, pts, SRC, NOTE))


def results_block(en):
    title = 'Week 13 results (return leg) — Premier B women' if en else \
            'نتائج الأسبوع ١٣ (إياب): الممتاز (ب) سيدات'
    notice = ('Home side first, as printed on the EBF sheet (the blue team is the host). '
              'The sheet lists no date, time or hall.') if en else \
             ('صاحب الملعب في العمود الأول زي ما هو مطبوع في بوستر الاتحاد (الفريق الأزرق صاحب الملعب). '
              'التاريخ والساعة واسم الصالة مش مذكورين في البوستر.')
    hdr = ('Home', 'Away', 'Score') if en else ('صاحب الملعب', 'الضيف', 'النتيجة')
    out = ['<section dir="%s" style="padding:12px 0"><h2>%s</h2><p>%s</p>'
           % ('ltr' if en else 'rtl', title, notice)]
    for g in (G1, G2):
        out.append('<h3>%s</h3>' % (('Group A' if g == G1 else 'Group B') if en else
                                    ('المجموعة الأولى' if g == G1 else 'المجموعة الثانية')))
        out.append('<div style="overflow:auto"><table style="width:100%;border-collapse:collapse;text-align:start">'
                   '<thead><tr>' + ''.join('<th scope="col" style="background:#fff2e5;padding:7px;text-align:start">%s</th>' % x
                                           for x in hdr) + '</tr></thead><tbody>')
        for gid, home, away, sa, sb in MATCHES:
            if gid != g:
                continue
            a = EN.get(home, home) if en else home
            b = EN.get(away, away) if en else away
            out.append('<tr><td style="padding:7px;border-bottom:1px solid #ddd">%s</td>'
                       '<td style="padding:7px;border-bottom:1px solid #ddd">%s</td>'
                       '<td style="padding:7px;border-bottom:1px solid #ddd"><b>%d–%d</b></td></tr>'
                       % (E(a), E(b), sa, sb))
        out.append('</tbody></table></div>')
    out.append('</section>')
    return M13 + ''.join(out) + E13


def standings_block(en):
    title = 'Premier B women standings after week 13 (official)' if en else \
            'ترتيب الممتاز (ب) سيدات بعد الأسبوع ١٣ (الرسمي)'
    notice = ('Printed table of the Egyptian Basketball Federation after week 13 (return leg). '
              'Weeks 1-7 and part of week 9 are still being collected on our side, so this table is the '
              'federation\u2019s, not a recomputation.') if en else \
             ('جدول الاتحاد المصري لكرة السلة المطبوع بعد الأسبوع ١٣ (إياب). نتايج الأسابيع ١–٧ وجزء من الأسبوع ٩ '
              'لسه بتتجمع عندنا، فالجدول ده هو جدول الاتحاد الرسمي مش محسوب من نتايجنا.')
    hdr = ('#', 'Team', 'P', 'W', 'L', 'PF', 'PA', 'Diff', 'Pts') if en else \
          ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط')
    out = ['<section dir="%s" style="padding:12px 0"><h2>%s</h2><p>%s</p>'
           % ('ltr' if en else 'rtl', title, notice)]
    for g in (G1, G2):
        out.append('<h3>%s</h3>' % (('Group A' if g == G1 else 'Group B') if en else
                                    ('المجموعة الأولى' if g == G1 else 'المجموعة الثانية')))
        out.append('<div style="overflow:auto"><table style="width:100%;border-collapse:collapse;text-align:start">'
                   '<thead><tr>' + ''.join('<th scope="col" style="background:#fff2e5;padding:7px;text-align:start">%s</th>' % x
                                           for x in hdr) + '</tr></thead><tbody>')
        for rank, name, p, w, l, pf, pa, pts in STANDINGS[g]:
            nm = EN.get(name, name) if en else name
            diff = pf - pa
            d = ('+%d' % diff) if diff > 0 else str(diff)
            cells = [rank, E(nm), p, w, l, pf, pa, d, '<b>%d</b>' % pts]
            out.append('<tr>' + ''.join('<td style="padding:7px;border-bottom:1px solid #ddd">%s</td>' % c for c in cells) + '</tr>')
        out.append('</tbody></table></div>')
    out.append('</section>')
    return M13T + ''.join(out) + E13T


def freshness(c, en):
    row = c.execute("select max(match_date), count(*) from matches where tournament_id=? and "
                    "status='finished' and score_a is not null", (TOUR,)).fetchone()
    last, n = row
    if not last:
        return ''
    d = dt.date.fromisoformat(last)
    if en:
        return ('%s %d %s %d (week 13 results from the EBF poster) \u2014 last match date on record: '
                '%s %d %s %d, %d recorded results.' % (EN_DAYS[dt.date(2026, 12, 27).weekday()], 27,
                                                       EN_MONTHS[11], 2026, d.strftime('%A'), d.day,
                                                       EN_MONTHS[d.month - 1], d.year, n))
    return ('%s ٢٧ %s ٢٠٢٦ (نتائج الأسبوع ١٣ من بوستر الاتحاد) — آخر تاريخ مباراة مسجل: %s %d %s %d، '
            'وعدد النتايج المسجلة %d.' % (AR_DAYS[dt.date(2026, 12, 27).weekday()], AR_MONTHS[11],
                                          AR_DAYS[d.weekday()], d.day, AR_MONTHS[d.month - 1], d.year, n))


def update(c, path, en):
    p = ROOT / path
    if not p.is_file():
        print('missing page:', path)
        return
    h = p.read_text(encoding='utf-8')
    for a, b in OLD + [(M13, E13), (M13T, E13T)]:
        h = re.sub(re.escape(a) + r'.*?' + re.escape(b), '', h, flags=re.S)
    block = results_block(en) + standings_block(en)
    m = re.search(r'</h1\s*>', h, re.I)
    if not m:
        print('no h1:', path)
        return
    h = h[:m.end()] + block + h[m.end():]
    fr = freshness(c, en)
    if fr:
        pat = r'آخر تحديث للبيانات:[^<]*' if not en else r'Data last updated:[^<]*'
        repl = ('آخر تحديث للبيانات: ' + fr) if not en else ('Data last updated: ' + fr)
        h, k = re.subn(pat, repl, h, count=1)
    p.write_text(h, encoding='utf-8')
    print('updated', path)


def main():
    c = sqlite3.connect(DB)
    ids = team_ids(c)
    missing = [n for _, rows in STANDINGS.items() for (_, n, *_r) in rows if n not in ids]
    if missing:
        print('missing team rows:', missing)
        return 1
    added, updated = upsert_matches(c, ids)
    write_standings(c, ids)
    write_imported(c)
    c.commit()
    for path, en in [('p/c-premier-b-women.html', False), ('en/p/c-premier-b-women.html', True)]:
        update(c, path, en)
    print('prembw week 13: matches added %d, updated %d; official tables locked; blocks written'
          % (added, updated))
    return 0


if __name__ == '__main__':
    sys.exit(main())
