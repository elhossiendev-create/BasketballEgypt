# -*- coding: utf-8 -*-
"""Copy VERIFIED place map links (venue_places.loc_status='verified') onto venues.map_url when the venue has none, via venue_alias. Never guesses. Idempotent."""
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
n=0
for vid,mu in c.execute("""select va.venue_id,vp.map_url from venue_alias va join venue_places vp on vp.id=va.place_id
  join venues v on v.id=va.venue_id where va.venue_id is not null and vp.loc_status='verified' and vp.map_url!='' and (v.map_url is null or v.map_url='') order by va.id""").fetchall():
    if c.execute("select map_url from venues where id=?",(vid,)).fetchone()[0]: continue
    c.execute("update venues set map_url=? where id=?",(mu,vid)); n+=1
c.commit(); print('venue map links synced',n)
