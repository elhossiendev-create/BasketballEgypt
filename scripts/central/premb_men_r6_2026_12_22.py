# -*- coding: utf-8 -*-
"""Premier B men 2026/2027, round 6 (Tuesday 22/12/2026), from the four official EBF sheets the owner
sent (two results tables + the two group standings). The sheet wins over anything already on the page.

Writes, idempotently:
  * the 8 round-6 fixtures in the DB (7 played + the postponed الترام × العبور, never with a score)
  * the two group tables in the DB from the official standings, and locks those groups so the nightly
    recompute (fix_group_standings.py) never rebuilds them from our partial match list
  * both standings tables on p/c-premier-b-men.html, rebuilt from the DB rows
  * a round-6 block of result cards on the same page (marker <!-- premb-r6 -->, replaced on re-run)

Usage: premb_men_r6_2026_12_22.py [ROOT]
"""
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
PAGE = os.path.join(ROOT, 'p', 'c-premier-b-men.html')
DATE = '2026-12-22'
DATE_AR = 'الثلاثاء 22 ديسمبر 2026'
TOUR = 121
G1, G2 = 304, 305

SLUG = {
    'الشمس': 't-sr-premier-b-el-shams.html',
    'الترسانة': 't-sr-premier-b-el-tersana.html',
    '6 أكتوبر': 't-sr-premier-b-6th-of-october.html',
    'طنطا': 't-sr-premier-b-tanta.html',
    'الترام': 't-sr-premier-b-el-tram.html',
    'العبور': 't-sr-premier-b-el-obour.html',
    'مدينة نصر': 't-sr-premier-b-nasr-city.html',
    'سان مارك': 't-sr-premier-b-san-marc.html',
    'الطيران': 't-sr-premier-b-el-tayaran.html',
    'جزيرة الورد': 't-sr-premier-b-gezirat-el-ward.html',
    'راية': 't-sr-premier-b-raya.html',
    'الداخلية': 't-sr-premier-b-el-dakhleya.html',
    'مصر للبترول': 't-sr-premier-b-misr-lel-betrol.html',
    'السكة الحديد': 't-sr-premier-b-el-sekka-el-hadid-el-sekka-el-hadid.html',
    'مصر للتأمين': 't-sr-premier-b-misr-lel-tameen.html',
    'بنها': 't-sr-premier-b-banha.html',
    'الكهرباء': 't-sr-premier-b-el-kahraba.html',
}

# (group, home, away, home_score, away_score) - None, None = postponed, no score recorded
MATCHES = [
    (G1, 'الشمس', 'الترسانة', 86, 64),
    (G1, '6 أكتوبر', 'طنطا', 65, 58),
    (G1, 'الترام', 'العبور', None, None),
    (G1, 'مدينة نصر', 'سان مارك', 84, 91),
    (G2, 'الطيران', 'جزيرة الورد', 75, 69),
    (G2, 'راية', 'الداخلية', 59, 53),
    (G2, 'مصر للبترول', 'السكة الحديد', 77, 64),
    (G2, 'مصر للتأمين', 'بنها', 79, 44),
]

# official standings as printed on the EBF sheets (rank order kept exactly)
STANDINGS = {
    G1: [  # name, played, wins, losses, pf, pa, pts
        ('العبور', 13, 9, 4, 927, 795, 22),
        ('مدينة نصر', 13, 8, 5, 912, 855, 21),
        ('الشمس', 11, 9, 2, 826, 653, 20),
        ('اتحاد الشرطة', 12, 8, 4, 809, 727, 20),
        ('سان مارك', 12, 8, 4, 811, 781, 20),
        ('الترسانة', 14, 6, 8, 874, 942, 20),
        ('6 أكتوبر', 13, 5, 8, 783, 831, 18),
        ('الترام', 12, 2, 10, 688, 836, 14),
        ('طنطا', 12, 1, 11, 629, 839, 13),
    ],
    G2: [
        ('مصر للتأمين', 13, 13, 0, 935, 683, 26),
        ('السكة الحديد', 14, 10, 4, 902, 832, 24),
        ('راية', 13, 10, 3, 778, 687, 23),
        ('مصر للبترول', 14, 9, 5, 888, 838, 23),
        ('جزيرة الورد', 14, 5, 9, 866, 889, 19),
        ('الداخلية', 13, 6, 7, 778, 820, 19),
        ('الطيران', 13, 5, 8, 774, 796, 18),
        ('بنها', 13, 2, 11, 828, 968, 15),
        ('الكهرباء', 13, 0, 13, 666, 902, 13),
    ],
}

TD = 'border:1px solid #bbb;padding:3px'
TH = 'border:1px solid #bbb;padding:3px;background:#eee'


def team_ids(c):
    ids = {}
    for gid in (G1, G2):
        for tid, name in c.execute("select team_id, (select name_ar from teams where id=team_id) from standings where group_id=?", (gid,)):
            ids[name] = tid
    # the sheet spells two clubs differently from the DB row
    ids['الترام'] = ids.get('الترام السكندري', ids.get('الترام'))
    ids['مصر للتأمين'] = ids.get('مصر للتامين', ids.get('مصر للتأمين'))
    return ids


def upsert_matches(c, ids):
    added, updated = [], []
    for gid, home, away, sa, sb in MATCHES:
        a, b = ids[home], ids[away]
        row = c.execute("select id from matches where tournament_id=? and match_date=? and "
                        "((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",
                        (TOUR, DATE, a, b, b, a)).fetchone()
        status = 'finished' if sa is not None else 'postponed'
        if row:
            c.execute("update matches set score_a=?, score_b=?, status=?, group_id=?, round_no=6 where id=?",
                      (sa, sb, status, gid, row[0]))
            updated.append((row[0], home, away))
        else:
            cur = c.execute("insert into matches(tournament_id, stage_id, group_id, match_date, team_a_id, team_b_id, "
                            "score_a, score_b, status, round_no) values(?,?,?,?,?,?,?,?,?,6)",
                            (TOUR, 246, gid, DATE, a, b, sa, sb, status))
            added.append((cur.lastrowid, home, away))
    return added, updated


def write_standings(c, ids):
    c.execute("create table if not exists official_standings_groups(group_id integer primary key, "
              "source text, updated_at text)")
    for gid, rows in STANDINGS.items():
        c.execute("delete from standings where group_id=?", (gid,))
        for rank, (name, p, w, l, pf, pa, pts) in enumerate(rows, 1):
            c.execute("insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) "
                      "values(?,?,?,?,?,?,?,?,?,?,?)",
                      (gid, ids[name], p, w, l, pf, pa, pf - pa, pts, rank, 'official-sheet ' + DATE))
        c.execute("insert or replace into official_standings_groups(group_id,source,updated_at) values(?,?,datetime('now'))",
                  (gid, 'EBF sheet ' + DATE))


def table_html(c, gid):
    rows = list(c.execute("""select st.rank, t.name_ar, st.played, st.wins, st.losses, st.pf, st.pa, st.diff, st.pts
                             from standings st join teams t on t.id=st.team_id
                             where st.group_id=? order by st.rank""", (gid,)))
    body = []
    for rank, name, p, w, l, pf, pa, diff, pts in rows:
        page = SLUG.get(name)
        who = '<a class="tl" href="%s">%s</a>' % (page, name) if page else name
        up = '<td style="%s;color:#0B7A3B;font-weight:700">↑</td>' % TD if rank <= 4 else '<td style="%s">—</td>' % TD
        body.append('<tr><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td>'
                    '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">%+d</td>'
                    '<td style="%s"><b>%d</b></td>%s</tr>'
                    % (TD, rank, TD, who, TD, p, TD, w, TD, l, TD, pf, TD, pa, TD, diff, TD, pts, up))
    head = ('<thead><tr>' + ''.join('<th style="%s">%s</th>' % (TH, h) for h in
            ('#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط', 'الصعود')) + '</tr></thead>')
    return ('<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:13px">' + head +
            '<tbody>' + ''.join(body) + '</tbody></table>')


def cards_html():
    out = ['<!-- premb-r6 --><p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:10px 0">'
           '<b>مباريات %s (الجولة 6 إياب):</b> 8 مباريات، أربع في كل مجموعة — 7 اتعبت، ومباراة التراكم × العبور اتأجلت. '
           'الأرقام اللي فوق محسوبة بعدها.</p>' % DATE_AR]
    for gid, home, away, sa, sb in MATCHES:
        if sa is None:
            out.append('<div class="mc"><small>دوري الممتاز ب رجال | %s</small><div class="vs">'
                       '<span class="tb"><a class="tl" href="%s">%s</a></span><span class="vsm">–</span>'
                       '<span class="tb"><a class="tl" href="%s">%s</a></span></div>'
                       '<small><span class="postp">مؤجلة</span></small></div>'
                       % (DATE_AR, SLUG[home], home, SLUG[away], away))
            continue
        hw, aw = sa > sb, sb > sa
        out.append('<div class="mc done"><small>دوري الممتاز ب رجال | %s</small><div class="vs">'
                   '<span class="tb%s"><a class="tl" href="%s">%s</a><b class="sv">%d</b>%s</span>'
                   '<span class="vsm">–</span>'
                   '<span class="tb%s"><a class="tl" href="%s">%s</a><b class="sv">%d</b>%s</span></div>'
                   '<small><span class="fin">انتهت</span></small></div>'
                   % (DATE_AR, ' win' if hw else '', SLUG[home], home, sa, '<i class="wchk">✓</i>' if hw else '',
                      ' win' if aw else '', SLUG[away], away, sb, '<i class="wchk">✓</i>' if aw else ''))
    return ''.join(out)


def main():
    c = sqlite3.connect(DB)
    ids = team_ids(c)
    missing = [n for _, rows in STANDINGS.items() for (n, *_rest) in rows if n not in ids]
    if missing:
        print('missing team rows:', missing)
        return 1
    added, updated = upsert_matches(c, ids)
    write_standings(c, ids)
    c.commit()

    s = open(PAGE, encoding='utf-8').read()
    # 1) the two group tables, in page order
    tables = re.finditer(r'<table dir="rtl" style="width:100%;border-collapse:collapse;font-size:13px">.*?</table>', s, re.S)
    tables = list(tables)
    if len(tables) < 2:
        print('expected 2 standings tables, found', len(tables))
        return 1
    for m, gid in zip(reversed(tables[:2]), (G2, G1)):
        s = s[:m.start()] + table_html(c, gid) + s[m.end():]
    # 2) the «الأرقام حتى» line
    s = re.sub(r'الأرقام حتى \d{1,2}-\d{1,2}-2026 \(بعد مباريات الجولة [^)]*\)',
               'الأرقام حتى 22-12-2026 (بعد مباريات الجولة السادسة، الثلاثاء 22 ديسمبر 2026)', s, count=1)
    # 3) the round-6 cards, newest first, right under the matches heading
    s = re.sub(r'<!-- premb-r6 -->.*?(?=<div class="mc done"><small>دوري الممتاز ب رجال \| الجمعة 11 ديسمبر)', '', s, flags=re.S)
    anchor = '<h2 style="color:#1B2A41;margin:16px 0 6px">مباريات الممتاز (ب) رجال</h2>'
    if anchor not in s:
        print('matches heading not found')
        return 1
    s = s.replace(anchor, anchor + cards_html(), 1)
    open(PAGE, 'w', encoding='utf-8').write(s)
    print('premb r6: matches added %d, updated %d; tables + cards written' % (len(added), len(updated)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
