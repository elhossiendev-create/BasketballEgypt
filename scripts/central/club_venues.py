# -*- coding: utf-8 -*-
"""club_venues(club_id, place_id): venues belonging to a club (user-supplied). Idempotent."""
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
c.execute("create table if not exists club_venues(club_id integer not null, place_id integer not null, note text, name_en text, primary key(club_id,place_id))")
for k in ('قنا والأقصر والبحر الأحمر|صاله الومنيوم','قنا والأقصر والبحر الأحمر|ملعب الومنيوم'):
    r=c.execute("select id from venue_places where key=?",(k,)).fetchone()
    if r: c.execute("insert or ignore into club_venues(club_id,place_id,note) values(275,?,'المستخدم 2026-12-01: ملعبا نادي الألومنيوم')",(r[0],))
for pid,en in ((139,'Aluminium Hall (covered hall)'),(192,'Aluminium Court (outdoor court)')): c.execute('update club_venues set name_en=? where club_id=275 and place_id=?',(en,pid))
c.commit(); print('club_venues',c.execute("select count(*) from club_venues").fetchone()[0])
