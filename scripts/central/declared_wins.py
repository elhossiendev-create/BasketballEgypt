# -*- coding: utf-8 -*-
"""Declared wins: finished matches whose score was never recorded but whose winner is known
from the owner. They count as played + win/loss and their points (2/1); no score is ever
invented, so pf/pa and the difference stay as the recorded matches give them.

Stored in match_declared_win(match_id, winner_team_id, note, declared_at). Every generator that
counts points reads it: fix_group_standings.py (standings rows + group/stage pages),
murtabit_women_table.py (consolidated + tournament group tables, note under the table),
match_card.py / seo_pages.py (the card and the match page).

Run before fix_group_standings in daily.sh. Idempotent.

Usage: declared_wins.py
"""
import sqlite3

DB = '/tmp/central/multi_v3.db'
DECLARED = [
    # match_id, winner_team_id, note
    (3539, 499, 'فوز السكة الحديد على جزيرة الورد 31 اكتوبر 2026 - بدون نتيجة مسجلة'),
]

db = sqlite3.connect(DB)
db.execute("""create table if not exists match_declared_win(
                match_id integer primary key,
                winner_team_id integer not null,
                note text,
                declared_at text)""")
for mid, wid, note in DECLARED:
    db.execute("insert or ignore into match_declared_win(match_id,winner_team_id,note,declared_at) "
               "values(?,?,?,datetime('now'))", (mid, wid, note))
db.commit()
print('declared wins:', db.execute("select count(*) from match_declared_win").fetchone()[0])
