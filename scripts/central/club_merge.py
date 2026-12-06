# Club/team merge by owner order (4:18 PM 2026-12-01). IDs of survivors kept. Logged to /tmp/club_merge.log
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db')
log=[]
TT=[('tournament_teams','team_id'),('group_teams','team_id'),('standings','team_id'),('standing_adjustments','team_id'),('published_differences','team_id'),('team_page_link','team_id'),('fixtures_team_link','team_id'),('rosters','team_id'),('group_points','team_id'),('coach_assignments','team_id'),('matches','team_a_id'),('matches','team_b_id')]
def mt(d,s):
    for t,col in TT:
        n=c.execute(f"update or ignore {t} set {col}=? where {col}=?",(s,d)).rowcount
        left=c.execute(f"select count(*) from {t} where {col}=?",(d,)).fetchone()[0]
        if left: c.execute(f"delete from {t} where {col}=?",(d,))
        if n or left: log.append(f'team {d}->{s} {t}.{col}: moved {n}, dropped(dup of existing) {left}')
    c.execute("delete from names_en where kind='team' and id=?",(d,))
    c.execute("delete from teams where id=?",(d,))
def mc(d,s):
    n=c.execute("update teams set club_id=? where club_id=?",(s,d)).rowcount
    k=c.execute("update coach_assignments set club_id=? where club_id=?",(s,d)).rowcount
    c.execute("delete from names_en where kind='club' and id=?",(d,));c.execute("delete from clubs where id=?",(d,))
    log.append(f'club {d}->{s}: teams {n}, coach rows {k}')
# Gezirat El Ward: clubs 218,302,316 -> 218. Duplicate teams (same label) of 218 fold into 316's (more matches)
for lab in (None,'أ','ب','ج','د'):
    q="select id from teams where club_id=? and "+("squad_label is null" if lab is None else "squad_label=?")
    a=c.execute(q,(218,)+(() if lab is None else (lab,))).fetchone();b=c.execute(q,(316,)+(() if lab is None else (lab,))).fetchone()
    if a and b: mt(a[0],b[0])
mc(218,316);mc(302,316);c.execute("update clubs set club_code='CLB-0218' where id=316")
mc(263,224);mc(266,223);mc(312,154)
c.execute("update clubs set name_ar='مسلمين أسيوط' where id=224")
c.commit()
print('\n'.join(log))
