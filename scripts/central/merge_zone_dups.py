# -*- coding: utf-8 -*-
# Merge exact duplicate clubs inside the same zone (region_id). Owner order 2026-12-01 4:24 PM. DRY=1 to preview.
import sqlite3,collections,sys,os,en_fix
DRY=os.environ.get('DRY')=='1'
c=sqlite3.connect('/tmp/central/multi_v3.db');c.row_factory=sqlite3.Row
log=[];amb=[];dead_slugs=set()
G=collections.defaultdict(list)
for r in c.execute("select * from clubs"): G[(en_fix.nz(r['name_ar']),r['region_id'])].append(r)
OTH=[('tournament_teams','team_id'),('group_teams','team_id'),('standings','team_id'),('standing_adjustments','team_id'),('published_differences','team_id'),('team_page_link','team_id'),('fixtures_team_link','team_id'),('rosters','team_id'),('group_points','team_id'),('coach_assignments','team_id')]
def pair_exists(m,a,b):
    return c.execute("select * from matches where id<>? and group_id is ? and match_date is ? and ((team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?))",(m['id'],m['group_id'],m['match_date'],a,b,b,a)).fetchone()
def merge_team(d,s):
    # returns False (ambiguous) if they meet each other / share a group
    if c.execute("select 1 from matches where (team_a_id=? and team_b_id=?) or (team_a_id=? and team_b_id=?)",(d,s,s,d)).fetchone(): return 'play each other'
    if c.execute("select 1 from group_teams a join group_teams b on a.group_id=b.group_id where a.team_id=? and b.team_id=?",(d,s)).fetchone(): return 'same group'
    for m in c.execute("select * from matches where team_a_id=? or team_b_id=?",(d,d)).fetchall():
        a=s if m['team_a_id']==d else m['team_a_id'];b=s if m['team_b_id']==d else m['team_b_id']
        e=pair_exists(m,a,b)
        if e:
            if m['score_a'] is not None and e['score_a'] is None:
                c.execute("update matches set score_a=?,score_b=?,status=?,is_walkover=? where id=?",(m['score_a'],m['score_b'],m['status'],m['is_walkover'],e['id']))
            elif m['score_a'] is not None and (m['score_a'],m['score_b'])!=(e['score_a'],e['score_b']): return 'conflicting scores match %d/%d'%(m['id'],e['id'])
            c.execute("delete from matches where id=?",(m['id'],)); log.append('  dup match %d folded into %d'%(m['id'],e['id']))
        else: c.execute("update matches set team_a_id=?,team_b_id=? where id=?",(a,b,m['id']))
    for t,col in OTH:
        c.execute(f"update or ignore {t} set {col}=? where {col}=?",(s,d));c.execute(f"delete from {t} where {col}=?",(d,))
    for r in c.execute("select page_slug from team_page_link where team_id=?",(d,)): dead_slugs.add(r[0])
    c.execute("delete from names_en where kind='team' and id=?",(d,));c.execute("delete from teams where id=?",(d,))
    return None
nm=0
for (k,reg),L in sorted(G.items(),key=lambda x:str(x[0])):
    if len(L)<2 or reg is None: continue
    nt=lambda cid:c.execute("select count(*) from teams where club_id=?",(cid,)).fetchone()[0]
    L=sorted(L,key=lambda r:(r['club_code'] is None,-nt(r['id']),r['id']));s=L[0]
    c.execute("savepoint sp")
    bad=None
    for d in L[1:]:
        for t in c.execute("select * from teams where club_id=?",(d['id'],)).fetchall():
            peers=[x for x in c.execute("select * from teams where club_id=?",(s['id'],)).fetchall() if (x['squad_label'] or '')==(t['squad_label'] or '') and en_fix.nz(x['name_ar'])==en_fix.nz(t['name_ar'])]
            if peers:
                bad=merge_team(t['id'],peers[0]['id'])
                if bad: bad='teams %d/%d: %s'%(t['id'],peers[0]['id'],bad);break
            else:
                try: c.execute("update teams set club_id=? where id=?",(s['id'],t['id']))
                except sqlite3.IntegrityError: bad='label clash team %d'%t['id'];break
        if bad: break
        c.execute("update coach_assignments set club_id=? where club_id=?",(s['id'],d['id']))
        c.execute("delete from names_en where kind='club' and id=?",(d['id'],));c.execute("delete from clubs where id=?",(d['id'],))
    if bad:
        c.execute("rollback to sp");amb.append((k,reg,[r['id'] for r in L],bad));continue
    c.execute("release sp");nm+=1
    log.append('club %s (zone %s): kept %d, merged %s'%(s['name_ar'],reg,s['id'],[r['id'] for r in L[1:]]))
print('\n'.join(log));print('MERGED groups',nm,'AMBIGUOUS',len(amb))
for a in amb:print(' AMB',a)
print('dead page slugs',len(dead_slugs))
open('/tmp/dead_slugs.txt','w').write('\n'.join(sorted(x for x in dead_slugs if x)))
if DRY: c.rollback()
else: c.commit()
