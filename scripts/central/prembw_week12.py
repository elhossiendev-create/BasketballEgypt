# -*- coding: utf-8 -*-
"""Premier B women 2026/27 — week 12 (return leg): results section + the official EBF standings.

Source: the four posters the owner sent on 21 Dec 2026 (two standings after week 12, two fixture
sheets). Home side = the team printed in blue. The fixture sheets carry no date, time or hall, so
the results table says so instead of inventing one.

The standings table is the federation's printed table (rank order as printed, including its own
tie ordering), because our own match list is still missing weeks 1-7 and 9. The two are never
mixed: the results table is ours, the standings table is the poster's, with a note saying so.

Usage: prembw_week12.py [ROOT]
"""
import html, re, sqlite3, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm')
db = sqlite3.connect('file:/tmp/central/multi_v3.db?mode=ro', uri=True)
db.row_factory = sqlite3.Row
E = html.escape

EN = {17: 'Misr Petroleum', 316: 'Wadi Degla', 13: 'El Qahera', 55: 'El Ghaba', 323: 'El Qanah',
      42: 'El Tram', 318: 'Ashab El Giad', 207: '6th of October', 327: 'Smouha Youth Center',
      8: 'El Tayaran', 331: 'Sheikh Zayed', 188: 'El Obour', 226: 'El Rowad', 19: 'El Maadi',
      249: 'Remo', 324: 'Raya'}

# poster standings, printed order: (rank, team, played, wins, losses, pf, pa, diff, pts)
POSTER = {
    221: [(1, 'وادي دجلة', 12, 12, 0, 772, 436, 336, 24), (2, '6 أكتوبر', 12, 10, 2, 772, 570, 202, 22),
          (3, 'مصر للبترول', 12, 7, 5, 701, 573, 128, 19), (4, 'الغابة', 12, 5, 7, 552, 604, -52, 17),
          # 22 Dec postponed: Ashab El Giad 58-38 El Qahera -> +1 game each, Giad +2 pts, Qahera +1 pt
          (5, 'أصحاب الجياد', 12, 7, 5, 622, 614, 8, 19), (6, 'الترام', 12, 5, 7, 489, 526, -37, 17),
          (7, 'القاهرة', 12, 2, 10, 387, 573, -186, 14), (8, 'القناة', 12, 0, 12, 433, 832, -399, 12)],
    222: [(1, 'راية', 12, 10, 2, 645, 498, 147, 22), (2, 'المعادي', 12, 8, 4, 517, 437, 80, 20),
          (3, 'العبور', 12, 9, 3, 534, 488, 46, 20), (4, 'ريمو', 12, 8, 4, 649, 516, 133, 20),
          (5, 'م.ش سموحة', 12, 6, 6, 554, 551, 3, 18), (6, 'الطيران', 12, 5, 7, 578, 658, -80, 17),
          (7, 'الرواد', 12, 1, 11, 510, 626, -116, 13), (8, 'الشيخ زايد', 12, 1, 11, 484, 697, -213, 13)],
}
EN_POSTER = {'وادي دجلة': 'Wadi Degla', '6 أكتوبر': '6th of October', 'مصر للبترول': 'Misr Petroleum',
             'الغابة': 'El Ghaba', 'أصحاب الجياد': 'Ashab El Giad', 'الترام': 'El Tram',
             'القاهرة': 'El Qahera', 'القناة': 'El Qanah', 'راية': 'Raya', 'المعادي': 'El Maadi',
             'العبور': 'El Obour', 'ريمو': 'Remo', 'م.ش سموحة': 'Smouha Youth Center',
             'الطيران': 'El Tayaran', 'الرواد': 'El Rowad', 'الشيخ زايد': 'Sheikh Zayed'}
SRC = ('بوستر EBF — جدول ترتيب بعد الأسبوع 12 (إياب) — الممتاز ب سيدات 2026/2027 — وصل من المستخدم 21 ديسمبر 2026 '
       '+ نتائج المؤجلات المعلنة 22 ديسمبر (أصحاب الجياد 58-38 القاهرة، راية 48-39 ريمو)')

rows = db.execute('''SELECT m.*, a.name_ar an, b.name_ar bn FROM matches m
                     JOIN teams a ON a.id=m.team_a_id JOIN teams b ON b.id=m.team_b_id
                     WHERE m.tournament_id=52 AND m.stage_id=122 AND m.round_no=12
                     ORDER BY m.group_id, m.id''').fetchall()
assert len(rows) == 8, len(rows)

# store the printed table once (idempotent)
w = sqlite3.connect('/tmp/central/multi_v3.db')
w.execute("delete from imported_standings where tournament_id=52 and source like 'بوستر EBF — جدول ترتيب بعد الأسبوع 12%'")
for gid, tbl in POSTER.items():
    label = 'المجموعة الأولى' if gid == 221 else 'المجموعة الثانية'
    for rank, team, p, wn, l, pf, pa, diff, pts in tbl:
        w.execute("""insert into imported_standings(tournament_id,group_label,rank,team_name,played,wins,
                     losses,pf,pa,diff,pts,source,note) values(52,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (label, rank, team, p, wn, l, pf, pa, diff, pts, SRC,
                   'جدول الاتحاد الرسمي المطبوع؛ نتايج الأسابيع 1-7 و9 لسه بتتجمع في قاعدة بياناتنا'))
w.commit(); w.close()

M12, E12 = '<!--PBW12-->', '<!--/PBW12-->'
MT, ET = '<!--PBW12T-->', '<!--/PBW12T-->'


def results_block(gid, en):
    rr = [r for r in rows if not gid or r['group_id'] == gid]
    if not rr:
        return ''
    title = 'Week 12 results (return leg) — Premier B women' if en else 'نتائج الأسبوع ١٢ (إياب): الممتاز (ب) سيدات'
    notice = ('Home side first, as printed on the EBF sheet (the blue team is the host). '
              'The sheet lists no date, time or hall.') if en else \
             ('صاحب الملعب في العمود الأول زي ما هو مطبوع في بوستر الاتحاد (الفريق الأزرق صاحب الملعب). '
              'التاريخ والساعة واسم الصالة مش مذكورين في البوستر.')
    hdr = ('Home', 'Away', 'Score') if en else ('صاحب الملعب', 'الضيف', 'النتيجة')
    out = ['<section dir="%s" style="padding:12px 0"><h2>%s</h2><p>%s</p>' % ('ltr' if en else 'rtl', title, notice)]
    for g in (221, 222):
        sub = [r for r in rr if r['group_id'] == g]
        if not sub:
            continue
        out.append('<h3>%s</h3>' % (('Group A' if g == 221 else 'Group B') if en else
                                    ('المجموعة الأولى' if g == 221 else 'المجموعة الثانية')))
        out.append('<div style="overflow:auto"><table style="width:100%;border-collapse:collapse;text-align:start">'
                   '<thead><tr>' + ''.join('<th scope="col" style="background:#fff2e5;padding:7px;text-align:start">%s</th>' % x
                                           for x in hdr) + '</tr></thead><tbody>')
        for r in sub:
            a = EN.get(r['team_a_id'], r['an']) if en else r['an']
            b = EN.get(r['team_b_id'], r['bn']) if en else r['bn']
            out.append('<tr data-match-id="%d"><td style="padding:7px;border-bottom:1px solid #ddd">%s</td>'
                       '<td style="padding:7px;border-bottom:1px solid #ddd">%s</td>'
                       '<td style="padding:7px;border-bottom:1px solid #ddd"><b>%d–%d</b></td></tr>'
                       % (r['id'], E(a), E(b), r['score_a'], r['score_b']))
        out.append('</tbody></table></div>')
    out.append('</section>')
    return M12 + ''.join(out) + E12


def standings_block(gid, en):
    title = 'Premier B women standings after week 12 (official)' if en else 'ترتيب الممتاز (ب) سيدات بعد الأسبوع ١٢ (الرسمي)'
    notice = ('Printed table of the Egyptian Basketball Federation after week 12 (return leg). '
              'Our own match list still misses weeks 1-7 and 9, so this table is the poster\u2019s, not a recomputation.') if en else \
             ('جدول الاتحاد المصري لكرة السلة المطبوع بعد الأسبوع ١٢ (إياب). نتايج الأسابيع ١–٧ و٩ لسه بتتجمع عندنا، '
              'فالجدول ده هو جدول البوستر الرسمي مش محسوب من نتايجنا.')
    hdr = ('#', 'Team', 'P', 'W', 'L', 'PF', 'PA', 'Diff', 'Pts') if en else \
          ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط')
    out = ['<section dir="%s" style="padding:12px 0"><h2>%s</h2><p>%s</p>' % ('ltr' if en else 'rtl', title, notice)]
    for g in (221, 222):
        if gid and g != gid:
            continue
        out.append('<h3>%s</h3>' % (('Group A' if g == 221 else 'Group B') if en else
                                    ('المجموعة الأولى' if g == 221 else 'المجموعة الثانية')))
        out.append('<div style="overflow:auto"><table style="width:100%;border-collapse:collapse;text-align:start">'
                   '<thead><tr>' + ''.join('<th scope="col" style="background:#fff2e5;padding:7px;text-align:start">%s</th>' % x
                                           for x in hdr) + '</tr></thead><tbody>')
        for rank, team, p, wn, l, pf, pa, diff, pts in POSTER[g]:
            name = EN_POSTER.get(team, team) if en else team
            d = ('+%d' % diff) if diff > 0 else str(diff)
            cells = [rank, E(name), p, wn, l, pf, pa, d, '<b>%d</b>' % pts]
            out.append('<tr>' + ''.join('<td style="padding:7px;border-bottom:1px solid #ddd">%s</td>' % c for c in cells) + '</tr>')
        out.append('</tbody></table></div>')
    out.append('</section>')
    return MT + ''.join(out) + ET


def update(path, gid, en):
    p = root / path
    if not p.is_file():
        print('missing page:', path); return
    h = p.read_text(encoding='utf-8')
    h = re.sub(re.escape(M12) + r'.*?' + re.escape(E12), '', h, flags=re.S)
    h = re.sub(re.escape(MT) + r'.*?' + re.escape(ET), '', h, flags=re.S)
    # the old computed standings block (4-5 matches per team) is superseded by the printed table
    h = re.sub(r'<h2[^>]*>\s*ترتيب الممتاز \(ب\) سيدات\s*</h2>\s*<!--PBW-STANDINGS-->.*?<!--/PBW-STANDINGS-->',
               '', h, flags=re.S)
    h = re.sub(r'<h2[^>]*>\s*Premier B women standings\s*</h2>\s*<!--PBW-STANDINGS-->.*?<!--/PBW-STANDINGS-->',
               '', h, flags=re.S)
    block = results_block(gid, en) + standings_block(gid, en)
    m = re.search(r'</h1\s*>', h, re.I)
    assert m, path
    h = h[:m.end()] + block + h[m.end():]
    p.write_text(h, encoding='utf-8')
    print('updated', path)


for path, gid, en in [('p/c-premier-b-women.html', None, False),
                      ('en/p/c-premier-b-women.html', None, True),
                      ('p/st-122.html', None, False),
                      ('p/g-221.html', 221, False),
                      ('p/g-222.html', 222, False)]:
    update(path, gid, en)
