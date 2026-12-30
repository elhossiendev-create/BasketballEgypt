# -*- coding: utf-8 -*-
"""Owner correction via Main (31 Dec 2026): the Olympic U18 girls player #00 is Miral Ramadan / ميرال رمضان,
not «Mral Ramadan» / «Malak Ramadan». Renames the player record and every box-score row of hers.
Idempotent. Usage: rename_miral_ramadan_2026_12_31.py [--apply]
"""
import sqlite3, sys
DB = '/tmp/central/multi_v3.db'
APPLY = '--apply' in sys.argv
EN, AR = 'Miral Ramadan', 'ميرال رمضان'
c = sqlite3.connect(DB)
rows = c.execute("""select id,match_id,team_id,jersey,name_en,name_ar from box_scores
                    where team_id=160 and jersey='00' and (name_en like '%Ramadan%' or name_ar like '%رمضان%')""").fetchall()
print('rows:', rows)
if APPLY:
    c.execute("update players set full_name_en=?, full_name_ar=? where id=53", (EN, AR))
    for r in rows:
        c.execute("update box_scores set name_en=?, name_ar=?, player_id=coalesce(player_id,53) where id=?", (EN, AR, r[0]))
    c.commit()
    print('renamed', len(rows), 'rows + player 53')
print('applied' if APPLY else 'dry run')
