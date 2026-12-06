# -*- coding: utf-8 -*-
"""Service layer for schema v2 (pilot): permissions, edits with history + audit, standings engine."""
import sqlite3,json,datetime as dt
def now(): return dt.datetime.now().isoformat(timespec='seconds')
class Denied(Exception): pass
class Svc:
    def __init__(s,db): s.db=db; s.db.row_factory=None
    def can(s,uid,perm,tournament_id=None):
        return s.db.execute('''select 1 from user_roles ur join role_permissions rp on rp.role_id=ur.role_id join permissions p on p.id=rp.permission_id
          where ur.user_id=? and p.code=? and (ur.tournament_id is null or ur.tournament_id=?) limit 1''',(uid,perm,tournament_id)).fetchone() is not None
    def audit(s,uid,action,table,row,before,after,source='api'):
        s.db.execute('insert into audit_log(at,user_id,action,table_name,row_id,before_json,after_json,source) values(?,?,?,?,?,?,?,?)',(now(),uid,action,table,row,json.dumps(before,ensure_ascii=False) if before is not None else None,json.dumps(after,ensure_ascii=False) if after is not None else None,source))
    def match(s,mid):
        c=s.db.execute('select * from matches where id=?',(mid,)); r=c.fetchone(); return dict(zip([x[0] for x in c.description],r))
    def edit_match(s,uid,mid,changes,reason,kind='edit'):
        m=s.match(mid); perm={'edit':'match.edit','result':'match.edit','postpone':'match.postpone'}[kind]
        if not s.can(uid,perm,m['tournament_id']):
            s.audit(uid,'denied:'+perm,'matches',mid,None,changes); s.db.commit(); raise Denied('user %s has no %s'%(uid,perm))
        old={k:m[k] for k in changes}
        if all(m[k]==v for k,v in changes.items()): return m
        sets=','.join('%s=?'%k for k in changes)
        s.db.execute('update matches set %s,version=version+1 where id=?'%sets,list(changes.values())+[mid])
        s.db.execute('insert into match_history(match_id,changed_at,changed_by,change_type,old_values,new_values,reason) values(?,?,?,?,?,?,?)',(mid,now(),uid,kind,json.dumps(old,ensure_ascii=False),json.dumps(changes,ensure_ascii=False),reason))
        s.audit(uid,'update','matches',mid,old,changes); s.recompute(m['stage_id']); s.db.commit(); return s.match(mid)
    def rank(s,T,order,ms,pr):
        """Sort teams by configurable tie-break tokens: pts, diff, pf, h2h (mini-table among the teams still tied; points use the tournament's own scoring rule)."""
        wp,lp,wwp,wlp=pr
        def key(t,tok):
            r=T[t]; return {'pts':r[5],'diff':r[3]-r[4],'pf':r[3]}[tok]
        def h2h(teams):
            S_={t:0 for t in teams}
            for a,b,x,y,wo in ms:
                if a in S_ and b in S_:
                    for t,f,ag in ((a,x,y),(b,y,x)): S_[t]+=(wwp if wo else wp) if f>ag else (wlp if wo else lp)
            return S_
        def go(teams,toks):
            if len(teams)<2 or not toks: return sorted(teams)
            tok=toks[0]
            if tok=='h2h': k=h2h(teams)
            else: k={t:key(t,tok) for t in teams}
            out=[]
            for v in sorted(set(k.values()),reverse=True): out+=go([t for t in teams if k[t]==v],toks[1:] if (tok!='h2h' or len(set(k.values()))>1 or True) else toks)
            return out
        return [(t,T[t]) for t in go(list(T),order)]
    def recompute(s,stage_id):
        rule=s.db.execute('select r.win_pts,r.loss_pts,r.walkover_winner_pts,r.walkover_loser_pts from stages st join tournaments t on t.id=st.tournament_id join scoring_rules r on r.id=t.scoring_rule_id where st.id=?',(stage_id,)).fetchone()
        wp,lp,wwp,wlp=rule
        for (g,) in s.db.execute('select id from groups where stage_id=?',(stage_id,)).fetchall():
            s.db.execute('delete from standings where group_id=?',(g,)); T={}
            for a,b,x,y,wo in s.db.execute("""select team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id=? and status='finished' union all select m.team_a_id,m.team_b_id,m.score_a,m.score_b,m.is_walkover from matches m join group_carry_over c on c.group_id=? and m.stage_id=c.source_stage_id where m.status='finished' and m.team_a_id in (select team_id from group_teams where group_id=?) and m.team_b_id in (select team_id from group_teams where group_id=?)""",(g,g,g,g)).fetchall():
                for t,f,ag in ((a,x,y),(b,y,x)):
                    r=T.setdefault(t,[0,0,0,0,0,0]); r[0]+=1; r[3]+=f; r[4]+=ag
                    if f>ag: r[1]+=1; r[5]+=wwp if wo else wp
                    else: r[2]+=1; r[5]+=wlp if wo else lp
            for t,p in s.db.execute('select team_id,sum(points) from standing_adjustments where group_id=? group by team_id',(g,)).fetchall():
                T.setdefault(t,[0,0,0,0,0,0]); T[t][5]+=p
            order=(s.db.execute('select r.tiebreak_order from stages st join tournaments t on t.id=st.tournament_id join scoring_rules r on r.id=t.scoring_rule_id where st.id=?',(stage_id,)).fetchone() or ['pts;diff;pf'])[0].split(';')
            ms=s.db.execute("""select team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id=? and status='finished' union all select m.team_a_id,m.team_b_id,m.score_a,m.score_b,m.is_walkover from matches m join group_carry_over c on c.group_id=? and m.stage_id=c.source_stage_id where m.status='finished' and m.team_a_id in (select team_id from group_teams where group_id=?) and m.team_b_id in (select team_id from group_teams where group_id=?)""",(g,g,g,g)).fetchall()
            rows=s.rank(T,order,ms,(wp,lp,wwp,wlp))
            for i,(t,r) in enumerate(rows):
                s.db.execute('insert into standings values(?,?,?,?,?,?,?,?,?,?,?)',(g,t,r[0],r[1],r[2],r[3],r[4],r[3]-r[4],r[5],i+1,now()))
