# -*- coding: utf-8 -*-
# Suez-Ismailia opening-night poster 2026-09-16 (user image 2026-12-01). Fixtures only, own stage without standings. Idempotent.
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db');c=db.cursor()
def vid(nm):
    r=c.execute("select id from venues where name_ar=? and region_id=15",(nm,)).fetchone()
    if r: return r[0]
    c.execute("insert into venues(name_ar,region_id) values(?,15)",(nm,));return c.lastrowid
def tm(tid,club):
    return c.execute("select t.id from teams t join clubs cl on cl.id=t.club_id join tournament_teams tt on tt.team_id=t.id where tt.tournament_id=? and cl.name_ar=?",(tid,club)).fetchone()[0]
V=vid('مركز المدينة للتنمية الشبابية')
for tid,a,b,t,no in [(103,'غزل السويس','ترسانة السويس البحرية','19:30',101),(106,'ترسانة السويس البحرية','مركز المدينة للتنمية الشبابية','21:30',102)]:
    r=c.execute("select id from stages where tournament_id=? and name_ar='مباراة افتتاحية'",(tid,)).fetchone()
    if r: sid=r[0]
    else:
        c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,0,0,'league')",(tid,'مباراة افتتاحية'));sid=c.lastrowid
    if not c.execute("select 1 from matches where tournament_id=? and match_no=?",(tid,no)).fetchone():
        c.execute("insert into matches(tournament_id,stage_id,match_date,match_time,venue_id,team_a_id,team_b_id,status,round_no,match_no,notes) values(?,?,?,?,?,?,?,'scheduled',0,?,?)",(tid,sid,'2026-09-16',t,V,tm(tid,a),tm(tid,b),no,'المصدر: جداول اتحاد كرة السلة – منطقة السويس والإسماعيلية (مباراة افتتاحية، خارج جدول الدوري)'))
db.commit();print('ok')
