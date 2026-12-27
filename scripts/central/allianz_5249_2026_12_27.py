# -*- coding: utf-8 -*-
"""Allianz Super League 26 (tournament 132) — Sporting 68-57 Zohour, Sunday 27 Dec 2026, 6:00 PM.

Source: the federation's official platform, read live 27 Dec 2026:
  * schedule page  https://ebl.web.geniussports.com/competitions/?cu=EGEBL/schedule
    → «Allianz Super League 26 - Sunday, December 27, 2026»,
      DATE / TIME: Dec 27, 2026, 6:00 PM, VENUE: Alexandria Sporting Club,
      Alexandria Sporting Club 68 – Zohour Sporting Club 57, Full Time
  * box score      http://www.fibalivestats.com/webcast/EBL/2968029/
    → quarters (period scores): ASC 11-19-20-18 = 68, ZSC 17-19-11-10 = 57

Match 5249 was still 'scheduled' with no score. Home side is Sporting (venue 159, صالة سبورتنج),
which is what the platform's VENUE line says, so the orientation is Sporting 68 – Zohour 57.
Numbers only: no player rows are written.

Usage: allianz_5249_2026_12_27.py
"""
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
MID = 5249
SPORTING, ZOHOUR = 164, 26
SA, SB = 68, 57
QA = (11, 19, 20, 18)
QB = (17, 19, 11, 10)
NOTE = ('النتيجة والأرباع: منصة الاتحاد المصري الرسمية (Genius Sports / EBL، مسابقة 50668) — '
        'جدول ٢٧ ديسمبر ٢٠٢٦ ٦:٠٠ م، الصالة: نادي سبورتنج، والنتيجة من كشف المباراة الرسمي. اتقرأ لايف ٢٧ ديسمبر ٢٠٢٦.')


def main():
    assert sum(QA) == SA and sum(QB) == SB, (sum(QA), sum(QB))
    c = sqlite3.connect(DB)
    row = c.execute('select team_a_id, team_b_id, notes from matches where id=?', (MID,)).fetchone()
    assert row, 'match %d not found' % MID
    a, b, notes = row
    assert (a, b) == (SPORTING, ZOHOUR), (a, b)
    new_notes = notes or ''
    if 'منصة الاتحاد المصري الرسمية (Genius Sports / EBL' not in new_notes:
        new_notes = (new_notes + ' | ' if new_notes else '') + NOTE
    c.execute('update matches set score_a=?, score_b=?, status=?, sheet_verified=1, notes=? where id=?',
              (SA, SB, 'finished', new_notes, MID))
    c.execute('create table if not exists box_team_stats(match_id integer, team_id integer, q1 integer, q2 integer, '
              'q3 integer, q4 integer, pot integer, primary key(match_id, team_id))')
    for tid, qs in ((SPORTING, QA), (ZOHOUR, QB)):
        c.execute('insert or replace into box_team_stats(match_id,team_id,q1,q2,q3,q4) values(?,?,?,?,?,?)',
                  (MID, tid) + tuple(qs))
    c.execute('create table if not exists box_match_meta(match_id integer primary key, game_no integer, '
              'sheet_competition text, attendance integer, duration text, report_generated text, crew_chief text, '
              'umpires text, venue_note text, lead_changes integer, times_tied integer, source_note text)')
    c.execute('insert or replace into box_match_meta(match_id,sheet_competition,venue_note,source_note) '
              'values(?,?,?,?)',
              (MID, 'Allianz Super League 26', 'نادي سبورتنج — الإسكندرية',
               'منصة الاتحاد المصري الرسمية (Genius Sports / EBL 50668) + كشف المباراة الرسمي (webcast EBL/2968029)'))
    c.commit()
    print('allianz 5249: Sporting %d-%d Zohour recorded (quarters %s / %s)' % (SA, SB, QA, QB))
    return 0


if __name__ == '__main__':
    sys.exit(main())
