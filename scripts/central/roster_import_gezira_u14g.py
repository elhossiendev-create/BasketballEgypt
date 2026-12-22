# -*- coding: utf-8 -*-
"""Import Gezira U14 girls season stats (Cairo region finals 26/27) from the two official
federation sheets (totals + averages) into the database.

Owner rule: under-14 player names stay in the database only — never on a public page, export,
JSON or metadata. This writes players, rosters (team + tournament + jersey) and one
player_season_stats row per player. It never touches rosters_public.

The two sheets are cross-checked: every average is recomputed from the totals and compared with
the printed average; any difference is printed and the row is still written from the TOTALS.

Usage: python3 roster_import_gezira_u14g.py [--dry]
"""
import sqlite3, sys

DB = '/tmp/central/multi_v3.db'
TEAM_ID = 6            # الجزيرة
TOURNAMENT_ID = 3      # منطقة القاهرة ناشئات تحت 14 سنة
SOURCE = 'شيت لجنة الإحصاء الرسمي: GEZIRA U14 Girls 26/27 Final Stats (نهائيات منطقة القاهرة، 21 ديسمبر 2026)'
DRY = '--dry' in sys.argv

# no_raw, name_ar, name_en, gp, minutes, fgm, fga, fg%, p3m, p3a, p3%, ftm, fta, ft%, orb, drb, trb, ast, tov, st, blk, pf, pts, ef
TOTALS = [
    ('00', 'ريتال حسام', 'Retal Hossam', 6, '119:50', 22, 55, 40.0, 0, 7, 0.0, 17, 39, 43.6, 43, 40, 83, 3, 10, 4, 3, 12, 61, 89),
    ('1', 'تاليا مازن', 'Talia Mazen', 6, '106:33', 14, 45, 31.1, 1, 7, 14.3, 12, 21, 57.1, 14, 15, 29, 12, 18, 21, 1, 19, 41, 46),
    ('4', 'علياء أبو الفتوح', 'Alia Abouelfetouh', 6, '172:26', 69, 146, 47.3, 7, 32, 21.9, 26, 37, 70.3, 47, 27, 74, 16, 14, 37, 3, 10, 171, 199),
    ('7', 'ملاك عمر', 'Malak Omar', 2, '20:42', 0, 1, 0.0, 0, 1, 0.0, 0, 0, 0.0, 2, 4, 6, 0, 2, 0, 0, 3, 0, 3),
    ('8', 'ريتال شريف', 'Retal Sherif', 6, '124:14', 17, 38, 44.7, 0, 10, 0.0, 7, 12, 58.3, 9, 6, 15, 9, 12, 10, 1, 10, 41, 38),
    ('10', 'تاليا جوشي', 'Talia Geoushy', 6, '151:31', 15, 58, 25.9, 3, 20, 15.0, 13, 25, 52.0, 3, 12, 15, 18, 25, 20, 1, 11, 46, 20),
    ('11', 'تمارا نجيب', 'Tamara Nagulb', 6, '163:18', 30, 116, 25.9, 7, 46, 15.2, 27, 36, 75.0, 17, 17, 34, 24, 23, 23, 4, 9, 94, 61),
    ('12', 'لايلا عمرو', 'Laila Amr', 6, '131:50', 11, 23, 47.8, 2, 9, 22.2, 11, 22, 50.0, 9, 14, 23, 21, 17, 20, 4, 14, 35, 63),
    ('13', 'كارما كريم', 'Karma Karim', 4, '40:00', 2, 7, 28.6, 0, 1, 0.0, 0, 0, 0.0, 3, 2, 5, 0, 2, 5, 0, 7, 4, 7),
    ('18', 'خديجة إبراهيم', 'Khadija Ibrahim', 1, '10:00', 0, 3, 0.0, 0, 0, 0.0, 1, 4, 25.0, 2, 3, 5, 2, 0, 0, 0, 1, 1, 3),
    ('20', 'نازلي سامح', 'Nazly Sameh', 2, '27:19', 3, 8, 37.5, 1, 2, 50.0, 0, 4, 0.0, 6, 1, 7, 1, 2, 1, 0, 2, 7, 5),
    ('23', 'كيندا محمود', 'Kenda Mahmoud', 5, '80:42', 4, 15, 26.7, 0, 6, 0.0, 2, 4, 50.0, 7, 10, 17, 5, 8, 11, 1, 11, 10, 23),
    ('25', 'ماليكا وليد', 'Malika Waled', 3, '36:05', 1, 7, 14.3, 0, 4, 0.0, 0, 0, 0.0, 4, 9, 13, 1, 3, 2, 0, 4, 2, 9),
    ('34', 'هانا مشرقي', 'Hana Meshreky', 1, '10:00', 2, 2, 100.0, 1, 1, 100.0, 1, 3, 33.3, 3, 0, 3, 3, 0, 1, 0, 1, 6, 11),
]

# the printed averages sheet: no_raw -> (fgm, fga, p3m, p3a, ftm, fta, orb, drb, trb, ast, tov, st, blk, pf, pts, ef)
AVG = {
    '00': (3.7, 9.2, 0.0, 1.2, 2.8, 6.5, 7.2, 6.7, 13.8, 0.5, 1.7, 0.7, 0.5, 2.0, 10.2, 14.8),
    '1': (2.3, 7.5, 0.2, 1.2, 2.0, 3.5, 2.3, 2.5, 4.8, 2.0, 3.0, 3.5, 0.2, 3.2, 6.8, 7.7),
    '4': (11.5, 24.3, 1.2, 5.3, 4.3, 6.2, 7.8, 4.5, 12.3, 2.7, 2.3, 6.2, 0.5, 1.7, 28.5, 33.2),
    '7': (0.0, 0.5, 0.0, 0.5, 0.0, 0.0, 1.0, 2.0, 3.0, 0.0, 1.0, 0.0, 0.0, 1.5, 0.0, 1.5),
    '8': (2.8, 6.3, 0.0, 1.7, 1.2, 2.0, 1.5, 1.0, 2.5, 1.5, 2.0, 1.7, 0.2, 1.7, 6.8, 6.3),
    '10': (2.5, 9.7, 0.5, 3.3, 2.2, 4.2, 0.5, 2.0, 2.5, 3.0, 4.2, 3.3, 0.2, 1.8, 7.7, 3.3),
    '11': (5.0, 19.3, 1.2, 7.7, 4.5, 6.0, 2.8, 2.8, 5.7, 4.0, 3.8, 3.8, 0.7, 1.5, 15.7, 10.2),
    '12': (1.8, 3.8, 0.3, 1.5, 1.8, 3.7, 1.5, 2.3, 3.8, 3.5, 2.8, 3.3, 0.7, 2.3, 5.8, 10.5),
    '13': (0.5, 1.8, 0.0, 0.2, 0.0, 0.0, 0.8, 0.5, 1.2, 0.0, 0.5, 1.2, 0.0, 1.8, 1.0, 1.8),
    '18': (0.0, 3.0, 0.0, 0.0, 1.0, 4.0, 2.0, 3.0, 5.0, 2.0, 0.0, 0.0, 0.0, 1.0, 2.0, 3.0),
    '20': (1.5, 4.0, 0.5, 1.0, 0.0, 2.0, 3.0, 0.5, 3.5, 0.5, 1.0, 0.5, 0.0, 1.0, 3.5, 2.5),
    '23': (0.8, 3.0, 0.0, 1.2, 0.4, 0.8, 1.4, 2.0, 3.4, 1.0, 1.6, 2.2, 0.2, 2.2, 2.0, 4.6),
    '25': (0.3, 2.3, 0.0, 1.3, 0.0, 0.0, 1.3, 3.0, 4.3, 0.3, 1.0, 0.7, 0.0, 1.3, 0.7, 3.0),
    '34': (2.0, 2.0, 1.0, 1.0, 1.0, 3.0, 3.0, 0.0, 3.0, 3.0, 0.0, 1.0, 0.0, 1.0, 6.0, 11.0),
}


def check_averages():
    """Recompute every printed average from the totals; return a list of disagreements."""
    bad = []
    for row in TOTALS:
        no, ar, en, gp, mins = row[0], row[1], row[2], row[3], row[4]
        t = row[5:]
        av = AVG[no]
        pairs = [(t[0], t[1], av[0], av[1], 'FG'), (t[3], t[4], av[2], av[3], '3P'), (t[6], t[7], av[4], av[5], 'FT')]
        for tm, ta, am, aa, lbl in pairs:
            if gp and (abs(tm / gp - am) > 0.06 or abs(ta / gp - aa) > 0.06):
                bad.append('%s %s: %s %d/%d = %.2f/%.2f لكن الشيت %.1f/%.1f' % (no, ar, lbl, tm, ta, tm / gp, ta / gp, am, aa))
        # totals order: 0 fgm,1 fga,2 fg%,3 p3m,4 p3a,5 p3%,6 ftm,7 fta,8 ft%,9 orb,10 drb,11 trb,12 ast,
        # 13 tov,14 st,15 blk,16 pf,17 pts,18 ef
        flat = [t[9], t[10], t[11], t[12], t[13], t[14], t[15], t[16], t[17], t[18]]  # orb..ef
        for i, lbl in enumerate(['OR', 'DR', 'TOT', 'AS', 'TO', 'ST', 'BS', 'PF', 'PTS', 'EF']):
            if gp and abs(flat[i] / gp - av[6 + i]) > 0.06:
                bad.append('%s %s: %s %d/%d = %.2f لكن الشيت %.1f' % (no, ar, lbl, flat[i], gp, flat[i] / gp, av[6 + i]))
    return bad


def main():
    bad = check_averages()
    print('تعارض بين الإجماليات والمعدلات:', len(bad))
    for b in bad:
        print('  ', b)
    if DRY:
        print('dry run — nothing written')
        return
    db = sqlite3.connect(DB)
    c = db.cursor()
    written = 0
    for row in TOTALS:
        (no_raw, ar, en, gp, mins, fgm, fga, fgp, p3m, p3a, p3p, ftm, fta, ftp,
         orb, drb, trb, ast, tov, st, blk, pf, pts, ef) = row
        jersey = int(no_raw)
        found = c.execute("""select p.id from players p join rosters r on r.player_id=p.id
                             where p.full_name_ar=? and r.team_id=? and r.tournament_id=?
                               and coalesce(r.jersey_raw, cast(r.jersey_number as text))=?""",
                          (ar, TEAM_ID, TOURNAMENT_ID, no_raw)).fetchone()
        if found:
            pid = found[0]
            c.execute("update rosters set jersey_raw=?, jersey_number=? where player_id=? and team_id=? and tournament_id=?",
                      (no_raw, jersey, pid, TEAM_ID, TOURNAMENT_ID))
        else:
            c.execute("INSERT INTO players (full_name_ar, full_name_en, source_url, fetched_at) VALUES (?,?,?,datetime('now'))",
                      (ar, en, SOURCE))
            pid = c.lastrowid
            c.execute("""INSERT INTO rosters (player_id, team_id, tournament_id, jersey_number, jersey_raw, source_url, fetched_at)
                         VALUES (?,?,?,?,?,?,datetime('now'))""", (pid, TEAM_ID, TOURNAMENT_ID, jersey, no_raw, SOURCE))
        c.execute("""INSERT OR REPLACE INTO player_season_stats
                     (player_id,team_id,tournament_id,gp,minutes,fgm,fga,fg_pct,p3m,p3a,p3_pct,ftm,fta,ft_pct,
                      orb,drb,trb,ast,tov,st,blk,pf,pts,ef,source,fetched_at)
                     VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,datetime('now'))""",
                  (pid, TEAM_ID, TOURNAMENT_ID, gp, mins, fgm, fga, fgp, p3m, p3a, p3p, ftm, fta, ftp,
                   orb, drb, trb, ast, tov, st, blk, pf, pts, ef, SOURCE))
        written += 1
    db.commit()
    n = c.execute("select count(*) from player_season_stats where team_id=? and tournament_id=?", (TEAM_ID, TOURNAMENT_ID)).fetchone()[0]
    r = c.execute("select count(*) from rosters where team_id=? and tournament_id=?", (TEAM_ID, TOURNAMENT_ID)).fetchone()[0]
    print('صفوف مكتوبة:', written, '| إحصائيات الموسم:', n, '| روستر:', r)


if __name__ == '__main__':
    main()
