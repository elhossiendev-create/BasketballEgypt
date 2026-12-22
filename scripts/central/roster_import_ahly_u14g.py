# -*- coding: utf-8 -*-
"""Import an age-group roster and season totals from an official federation stats sheet.

Owner rule: under-14 (and younger) player names stay in the database only — never on a public
page. This writes players, rosters (team + tournament + jersey) and a season-totals row per
player into player_season_stats. It never touches rosters_public, so nothing here can surface.

Usage: roster_import.py            (data is inline below, one entry per sheet row)
"""
import sqlite3

DB = '/tmp/central/multi_v3.db'
TEAM_ID = 1                 # الاهلي
TOURNAMENT_ID = 3           # منطقة القاهرة ناشئات تحت 14 سنة
SOURCE = 'كارت/شيت منطقة القاهرة الرسمي: Ahly U14 Girls 26/27 Final Stats (21 ديسمبر 2026)'

# no, name_ar, name_en, gp, minutes, fgm, fga, fg%, p3m, p3a, p3%, ftm, fta, ft%, orb, drb, trb,
# ast, to, st, blk, pf, pts, ef
ROWS = [
    (0, 'سندي سامح', 'Sandy Sameh', 1, '10:00', 2, 3, 66.7, 1, 1, 100.0, 6, 8, 75.0, 2, 2, 4, 0, 0, 0, 0, 1, 11, 12),
    (1, 'كندة محمد', 'Kenda Mohamed', 6, '91:00', 9, 21, 42.9, 1, 4, 25.0, 3, 10, 30.0, 15, 11, 26, 2, 5, 10, 0, 9, 22, 36),
    (2, 'تمارا محمود', 'Tamara Mahmoud', 6, '90:40', 7, 38, 18.4, 0, 8, 0.0, 4, 10, 40.0, 10, 11, 21, 1, 13, 15, 0, 16, 18, 5),
    (3, 'فيروز سامي', 'Fayrouz Sami', 2, '23:46', 3, 6, 50.0, 1, 1, 100.0, 2, 2, 100.0, 0, 2, 2, 0, 2, 2, 0, 2, 9, 8),
    (4, 'لارا محمود', 'Lara Mahmoud', 1, '20:00', 1, 6, 16.7, 0, 1, 0.0, 6, 8, 75.0, 1, 1, 2, 0, 0, 1, 0, 2, 8, 4),
    (4, 'لارا صفوت', 'Lara Safwat', 2, '33:46', 5, 15, 33.3, 0, 3, 0.0, 3, 4, 75.0, 3, 3, 6, 0, 4, 1, 0, 2, 13, 5),
    (8, 'كندة محمد', 'Kenda Mohamed', 4, '65:59', 7, 22, 31.8, 3, 10, 30.0, 7, 14, 50.0, 2, 4, 6, 4, 4, 8, 0, 5, 24, 16),
    (11, 'زينة حسام', 'Zeina Hossam', 6, '154:16', 34, 83, 41.0, 5, 28, 17.9, 25, 39, 64.1, 14, 22, 36, 46, 23, 52, 2, 12, 98, 148),
    (17, 'مريم محمد', 'Mariam Mohamed', 4, '59:16', 8, 24, 33.3, 1, 7, 14.3, 6, 14, 42.9, 4, 4, 8, 4, 5, 12, 1, 6, 23, 19),
    (22, 'فيروز محمد', 'Fayrouz Mohamed', 6, '83:25', 3, 13, 23.1, 1, 6, 16.7, 4, 5, 80.0, 8, 4, 12, 2, 3, 6, 0, 1, 11, 17),
    (23, 'لارا رامي', 'Lara Rami', 4, '43:27', 5, 18, 27.8, 0, 7, 0.0, 1, 2, 50.0, 5, 0, 5, 2, 2, 4, 0, 6, 11, 8),
    (24, 'تاليا محمد', 'Talia Mohamed', 6, '92:58', 11, 31, 35.5, 3, 9, 33.3, 15, 27, 55.6, 12, 15, 27, 4, 13, 15, 2, 12, 40, 43),
    (30, 'حبيبة محمد', 'Habiba Mohamed', 1, '20:00', 2, 6, 33.3, 0, 0, 0.0, 1, 6, 16.7, 6, 0, 6, 2, 2, 0, 0, 0, 5, 2),
    (66, 'سلمى أيمن', 'Salma Ayman', 6, '135:58', 41, 82, 50.0, 0, 5, 0.0, 33, 59, 55.9, 18, 14, 32, 5, 12, 21, 5, 17, 115, 99),
    (77, 'تاليا هيثم', 'Talia Haitham', 6, '119:41', 12, 43, 27.9, 3, 18, 16.7, 20, 29, 69.0, 4, 9, 13, 13, 15, 15, 0, 8, 47, 33),
    (88, 'عالية عمر', 'Alia Omar', 6, '150:18', 28, 78, 35.9, 1, 8, 12.5, 41, 66, 62.1, 42, 30, 72, 7, 22, 20, 10, 13, 98, 110),
]


def main():
    db = sqlite3.connect(DB)
    c = db.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS player_season_stats (
        player_id INTEGER NOT NULL, team_id INTEGER NOT NULL, tournament_id INTEGER NOT NULL,
        gp INTEGER, minutes TEXT, fgm INTEGER, fga INTEGER, fg_pct REAL,
        p3m INTEGER, p3a INTEGER, p3_pct REAL, ftm INTEGER, fta INTEGER, ft_pct REAL,
        orb INTEGER, drb INTEGER, trb INTEGER, ast INTEGER, tov INTEGER, st INTEGER,
        blk INTEGER, pf INTEGER, pts INTEGER, ef INTEGER, source TEXT, fetched_at TEXT,
        PRIMARY KEY (player_id, team_id, tournament_id))""")
    added = 0
    for (no, ar, en, gp, mins, fgm, fga, fgp, p3m, p3a, p3p, ftm, fta, ftp,
         orb, drb, trb, ast, tov, st, blk, pf, pts, ef) in ROWS:
        # a player is identified by name inside this team+tournament roster (numbers repeat on the sheet)
        # two players can share a name on the sheet (لارا محمود / لارا صفوت, and كندة محمد twice),
        # so the roster is keyed by name AND shirt number, never by name alone
        row = c.execute("""select p.id from players p join rosters r on r.player_id=p.id
                           where p.full_name_ar=? and r.team_id=? and r.tournament_id=? and r.jersey_number=?""",
                        (ar, TEAM_ID, TOURNAMENT_ID, no)).fetchone()
        if row:
            pid = row[0]
        else:
            c.execute("INSERT INTO players (full_name_ar, full_name_en, source_url, fetched_at) VALUES (?,?,?,datetime('now'))",
                      (ar, en, SOURCE))
            pid = c.lastrowid
            c.execute("""INSERT INTO rosters (player_id, team_id, tournament_id, jersey_number, source_url, fetched_at)
                         VALUES (?,?,?,?,?,datetime('now'))""", (pid, TEAM_ID, TOURNAMENT_ID, no, SOURCE))
        c.execute("""INSERT OR REPLACE INTO player_season_stats
                     (player_id,team_id,tournament_id,gp,minutes,fgm,fga,fg_pct,p3m,p3a,p3_pct,ftm,fta,ft_pct,
                      orb,drb,trb,ast,tov,st,blk,pf,pts,ef,source,fetched_at)
                     VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,datetime('now'))""",
                  (pid, TEAM_ID, TOURNAMENT_ID, gp, mins, fgm, fga, fgp, p3m, p3a, p3p, ftm, fta, ftp,
                   orb, drb, trb, ast, tov, st, blk, pf, pts, ef, SOURCE))
        added += 1
    db.commit()
    n = c.execute("select count(*) from player_season_stats where team_id=? and tournament_id=?", (TEAM_ID, TOURNAMENT_ID)).fetchone()[0]
    print('rows written:', added, '| season-stat rows:', n)


if __name__ == '__main__':
    main()
