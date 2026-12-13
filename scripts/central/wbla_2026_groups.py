# -*- coding: utf-8 -*-
"""WBLA 2026 (بطولة إفريقيا للأندية لكرة السلة سيدات) — groups from the draw held 8 Dec 2026 in Abidjan.
Sources: koraplus.com/article/140347 (8 Dec 2026, 1:30 PM) and 3altrack.com/news/1787047127118 (8 Dec 2026),
cross-checked with sport-ivoire.ci and ec-sport.net. Creates the tournament + one group stage + 3 groups + the
12 teams, and NO match rows (the schedule is not published yet). Idempotent: re-running changes nothing."""
import sqlite3
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.execute('pragma foreign_keys=on')
GROUPS=[('المجموعة الأولى',[('الأهلي','مصر',None),('الصندوق الوطني الكونغولي CNSS','الكونغو الديمقراطية',None),
        ('رابطة الأصدقاء لكرة السلة FBA','كوت ديفوار',None),('بريف هارتس BRAVEHEARTS Basketball Club','مالاوي',None)]),
 ('المجموعة الثانية',[('فيروفياريو مابوتو','موزمبيق',None),('فاير بول FireBall','غينيا',None),
        ('هيئة الموانئ الكيني KPA','كينيا',None),('ريج REG','رواندا',None)]),
 ('المجموعة الثالثة',[('APR','رواندا',None),('أول أغسطس','أنجولا',None),
        ('فاب FAP','الكاميرون',None),('إم إف إم كوينز MFM Queens Basketball','نيجيريا',None)])]
TN='بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)'
r=db.execute("select id from regions where name_ar='إفريقيا'").fetchone()
if r: rid=r[0]
else:
    db.execute("insert into regions(name_ar) values('إفريقيا')"); rid=db.execute("select id from regions where name_ar='إفريقيا'").fetchone()[0]
def club(nm,gov):
    x=db.execute("select id from clubs where region_id=? and name_ar=?",(rid,nm)).fetchone()
    if x: return x[0]
    db.execute("insert into clubs(name_ar,slug,region_id,governorate) values(?,?,?,?)",(nm,'r%d:%s'%(rid,nm),rid,gov))
    return db.execute("select id from clubs where slug=?",('r%d:%s'%(rid,nm),)).fetchone()[0]
def team(nm,gov):
    cid=club(nm,gov)
    x=db.execute("select id from teams where club_id=? and name_ar=? and squad_label is null",(cid,nm)).fetchone()
    if x: return x[0]
    n=db.execute("select max(id) from teams").fetchone()[0]+1
    db.execute("insert into teams(id,club_id,squad_label,name_ar,team_code,slug) values(?,?,?,?,?,?)",(n,cid,None,nm,'TM-%05d'%n,'tm-%05d'%n))
    return n
def team_named(nm):
    """the Egyptian club already in the database"""
    if nm=='الأهلي':
        x=db.execute("select t.id from teams t join clubs c on c.id=t.club_id where t.name_ar='الأهلي' and t.squad_label is null order by t.id limit 1").fetchone()
        if x: return x[0]
    return team(nm,'مصر')
t=db.execute("select id from tournaments where name_ar=?",(TN,)).fetchone()
if t: tid=t[0]
else:
    db.execute("insert into tournaments(season_id,region_id,age_group_id,scoring_rule_id,name_ar,status) values(1,?,15,1,?,'active')",(rid,TN))
    tid=db.execute("select id from tournaments where name_ar=?",(TN,)).fetchone()[0]
sn='دور المجموعات'
st=db.execute("select id from stages where tournament_id=? and name_ar=?",(tid,sn)).fetchone()
if st: sid=st[0]
else:
    db.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,1,1,'league')",(tid,sn))
    sid=db.execute("select id from stages where tournament_id=? and name_ar=?",(tid,sn)).fetchone()[0]
for i,(gn,teams) in enumerate(GROUPS,1):
    g=db.execute("select id from groups where stage_id=? and name_ar=?",(sid,gn)).fetchone()
    if g: gid=g[0]
    else:
        db.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,?,?,1)",(sid,gn,i))
        gid=db.execute("select id from groups where stage_id=? and name_ar=?",(sid,gn)).fetchone()[0]
    for nm,gov,_ in teams:
        tmid=team_named(nm) if nm=='الأهلي' else team(nm,gov)
        db.execute("insert or ignore into group_teams(group_id,team_id) values(?,?)",(gid,tmid))
        db.execute("insert or ignore into tournament_teams(tournament_id,team_id) values(?,?)",(tid,tmid))
db.commit()
print('tournament',tid,'stage',sid)
for gn,_ in GROUPS:
    gid=db.execute("select id from groups where stage_id=? and name_ar=?",(sid,gn)).fetchone()[0]
    rows=db.execute("select t.name_ar,c.governorate from group_teams gt join teams t on t.id=gt.team_id left join clubs c on c.id=t.club_id where gt.group_id=? order by gt.rowid",(gid,)).fetchall()
    print(gn,[r[0] for r in rows])
print('matches in tournament:',db.execute("select count(*) from matches where tournament_id=?",(tid,)).fetchone()[0])
