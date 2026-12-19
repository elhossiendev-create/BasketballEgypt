# -*- coding: utf-8 -*-
"""Enter Dakahlia/Damietta (region 14) results transcribed from official result cards.
Idempotent: matches by tournament + unordered team pair + nearest date; skips identical scores,
flags conflicts/unmatched instead of guessing. Also creates one standings group per league
tournament and recomputes standings (win 2 / loss 1, walkover loss 0). Run after DB edits."""
import sqlite3,datetime
db=sqlite3.connect('/tmp/central/multi_v3.db')
# card-name -> candidate DB team ids, per tournament
N={
 91:{'الحوار':[527],'جزيرة الورد':[528],'فيبا ستارز':[538],'شباب بلقاس':[540],'م ش دمياط':[537],'م ش ستاد المنصورة':[539],'ميت غمر':[534],'دمياط':[541]},
 92:{'الحوار':[527],'جزيرة الورد':[528],'فيبا ستارز':[538],'شباب بلقاس':[540],'م ش دمياط':[537],'م ش ستاد المنصورة':[539],'ميت غمر':[534],'دمياط':[541]},
 93:{'الحوار أ':[543],'الحوار ب':[542],'حوار ب':[542],'جزيرة الورد أ':[532],'جزيرة الورد ب':[535],'شباب بلقاس':[540],'م ش دمياط':[537],'م ش ستاد المنصورة':[539],'وادي دجلة':[526]},
 94:{'الحوار أ':[543],'الحوار ب':[542],'جامعة المنصورة':[547],'جزيرة الورد أ':[532],'جزيرة الورد ب':[535],'شباب بلقاس':[540],'م ش ستاد المنصورة أ':[546],'م ش ستاد المنصورة ب':[545],'م ش ستاد المنصورة':[545,546],'ميت غمر':[534],'نادي المنصورة':[544],'المنصورة':[544],'دمياط':[541],'نادي دمياط':[541],'وادي دجلة':[526]},
 95:{'الحوار':[527],'جزيرة الورد':[528],'شباب بلقاس':[540],'م ش ستاد المنصورة':[539]},
 96:{'الحوار':[527],'جامعة المنصورة':[547],'جزيرة الورد':[528],'شباب بلقاس':[540],'م ش دمياط':[537],'م ش ستاد المنصورة':[539],'الصيد':[548],'نادي الصيد':[548]},
 97:{'الحوار':[527],'جزيرة الورد':[528],'شباب بلقاس':[540],'م ش ستاد المنصورة':[539],'موهوبين الدقهلية':[549]},
 98:{'الحوار':[527],'جزيرة الورد':[528],'شباب بلقاس':[540],'م ش ستاد المنصورة':[539],'الصيد':[548],'نادي الصيد':[548]},
}
# (tid, card date, first-named team (right side, owns first score), s1, s2, second team)
R=[
 (96,'2026-10-18','جزيرة الورد',48,43,'الحوار'),
 (96,'2026-10-18','جامعة المنصورة',58,37,'شباب بلقاس'),
 (96,'2026-10-18','م ش ستاد المنصورة',20,0,'الصيد'),
 (94,'2026-10-15','وادي دجلة',33,17,'جزيرة الورد ب'),
 (94,'2026-10-15','الحوار أ',51,13,'ميت غمر'),
 (94,'2026-10-15','الحوار ب',38,20,'دمياط'),
 (94,'2026-10-15','م ش ستاد المنصورة أ',20,0,'شباب بلقاس'),
 (94,'2026-10-15','جزيرة الورد أ',56,30,'جامعة المنصورة'),
 (93,'2026-10-14','جزيرة الورد أ',63,51,'الحوار أ'),
 (93,'2026-10-14','م ش ستاد المنصورة',68,24,'جزيرة الورد ب'),
 (93,'2026-10-14','م ش دمياط',51,18,'حوار ب'),
 (93,'2026-10-14','وادي دجلة',43,23,'شباب بلقاس'),
 (96,'2026-10-11','الحوار',70,4,'م ش ستاد المنصورة'),
 (96,'2026-10-11','جزيرة الورد',53,6,'شباب بلقاس'),
 (96,'2026-10-11','م ش دمياط',34,23,'الصيد'),
 (98,'2026-10-12','الحوار',46,23,'الصيد'),
 (98,'2026-10-12','شباب بلقاس',47,43,'م ش ستاد المنصورة'),
 (95,'2026-10-12','جزيرة الورد',51,46,'الحوار'),
 (95,'2026-10-12','م ش ستاد المنصورة',43,47,'شباب بلقاس'),
 (92,'2026-10-09','جزيرة الورد',51,13,'فيبا ستارز'),
 (92,'2026-10-09','الحوار',35,9,'م ش ستاد المنصورة'),
 (91,'2026-10-09','جزيرة الورد',50,11,'فيبا ستارز'),
 (91,'2026-10-09','الحوار',35,9,'م ش ستاد المنصورة'),
 (95,'2026-10-05','جزيرة الورد',43,18,'م ش ستاد المنصورة'),
 (95,'2026-10-05','الحوار',53,31,'شباب بلقاس'),
 (93,'2026-10-07','جزيرة الورد ب',36,50,'م ش دمياط'),
 (93,'2026-10-07','جزيرة الورد أ',20,0,'شباب بلقاس'),
 (93,'2026-10-07','الحوار ب',42,29,'وادي دجلة'),
 (93,'2026-10-07','الحوار أ',50,40,'م ش ستاد المنصورة'),
 (94,'2026-10-08','دمياط',20,0,'الحوار أ'),
 (94,'2026-10-08','جزيرة الورد أ',70,24,'جزيرة الورد ب'),
 (94,'2026-10-08','الحوار ب',36,25,'جامعة المنصورة'),
 (94,'2026-10-08','نادي المنصورة',48,5,'م ش ستاد المنصورة'),
 (98,'2026-10-05','جزيرة الورد',44,20,'الصيد'),
 (98,'2026-10-05','الحوار',53,31,'شباب بلقاس'),
 (96,'2026-10-04','شباب بلقاس',41,39,'م ش ستاد المنصورة'),
 (96,'2026-10-04','جامعة المنصورة',29,64,'جزيرة الورد'),
 (96,'2026-10-04','م ش دمياط',40,39,'الحوار'),
 (91,'2026-10-02','م ش دمياط',0,20,'جزيرة الورد'),
 (93,'2026-09-30','وادي دجلة',14,55,'جزيرة الورد أ'),
 (93,'2026-09-30','م ش دمياط',31,27,'الحوار أ'),
 (93,'2026-09-30','جزيرة الورد ب',40,41,'الحوار ب'),
 (93,'2026-09-30','شباب بلقاس',19,78,'م ش ستاد المنصورة'),
 (97,'2026-09-29','جزيرة الورد',56,37,'شباب بلقاس'),
 (97,'2026-09-29','الحوار',54,37,'م ش ستاد المنصورة'),
 (96,'2026-09-27','شباب بلقاس',22,60,'م ش دمياط'),
 (96,'2026-09-27','م ش ستاد المنصورة',48,39,'جامعة المنصورة'),
 (96,'2026-09-27','الحوار',57,18,'الصيد'),
 (98,'2026-09-28','شباب بلقاس',19,64,'جزيرة الورد'),
 (98,'2026-09-28','م ش ستاد المنصورة',43,59,'الحوار'),
 (95,'2026-09-28','شباب بلقاس',19,64,'جزيرة الورد'),
 (95,'2026-09-28','م ش ستاد المنصورة',43,59,'الحوار'),
 (94,'2026-10-01','جامعة المنصورة',34,52,'الحوار أ'),
 (94,'2026-10-01','م ش ستاد المنصورة أ',39,44,'وادي دجلة'),
 (94,'2026-10-01','جزيرة الورد ب',32,10,'م ش ستاد المنصورة ب'),
 (94,'2026-10-01','الحوار ب',17,46,'جزيرة الورد أ'),
 (94,'2026-10-01','المنصورة',11,28,'ميت غمر'),
 (94,'2026-10-01','شباب بلقاس',29,24,'دمياط'),
 (94,'2026-10-22','ميت غمر',22,40,'الحوار ب'),
 (94,'2026-10-22','جزيرة الورد ب',45,6,'نادي المنصورة'),
 (94,'2026-10-22','الحوار أ',43,13,'م ش ستاد المنصورة أ'),
 (94,'2026-10-22','وادي دجلة',35,55,'جزيرة الورد أ'),
 (93,'2026-10-21','الحوار ب',51,14,'شباب بلقاس'),
 (93,'2026-10-21','م ش دمياط',56,38,'م ش ستاد المنصورة'),
 (93,'2026-10-21','وادي دجلة',17,69,'الحوار أ'),
 (93,'2026-10-21','جزيرة الورد ب',37,52,'جزيرة الورد أ'),
 (97,'2026-10-20','شباب بلقاس',58,57,'موهوبين الدقهلية'),
 (98,'2026-10-19','الحوار',56,63,'جزيرة الورد'),
 (98,'2026-10-19','الصيد',37,17,'م ش ستاد المنصورة'),
 (97,'2026-11-24','م ش ستاد المنصورة',55,78,'جزيرة الورد'),
 (97,'2026-11-24','موهوبين الدقهلية',69,25,'شباب بلقاس'),
 (98,'2026-11-23','جزيرة الورد',73,53,'الحوار'),
 (98,'2026-11-23','م ش ستاد المنصورة',41,45,'الصيد'),
 (94,'2026-11-19','جزيرة الورد أ',66,21,'شباب بلقاس'),
 (94,'2026-11-19','م ش ستاد المنصورة',43,31,'ميت غمر'),
 (94,'2026-11-19','وادي دجلة',41,30,'الحوار ب'),
 (94,'2026-11-19','جامعة المنصورة',52,37,'جزيرة الورد ب'),
 (94,'2026-11-12','الحوار ب',30,33,'جزيرة الورد ب'),
 (94,'2026-11-12','الحوار أ',30,29,'وادي دجلة'),
 (94,'2026-11-12','جزيرة الورد أ',60,29,'ميت غمر'),
 (94,'2026-11-12','شباب بلقاس',37,9,'المنصورة'),
 (97,'2026-11-10','موهوبين الدقهلية',80,41,'م ش ستاد المنصورة'),
 (97,'2026-11-10','جزيرة الورد',71,68,'الحوار'),
]
def dd(a,b): return abs((datetime.date.fromisoformat(a)-datetime.date.fromisoformat(b)).days)
ok=already=0; flags=[]
for tid,dt,na,s1,s2,nb in R:
    ia,ib=N[tid][na],N[tid][nb]
    cands=[]
    for mid,mdate,ta,tb,st,sa,sb in db.execute("select id,match_date,team_a_id,team_b_id,status,score_a,score_b from matches where tournament_id=?",(tid,)):
        if (ta in ia and tb in ib) or (ta in ib and tb in ia):
            cands.append((mid,mdate,ta,tb,st,sa,sb))
    if not cands:
        flags.append('UNMATCHED t%d %s: %s %d-%d %s (لا مباراة بالجدول)'%(tid,dt,na,s1,s2,nb)); continue
    exact=[c for c in cands if c[1]==dt]
    if exact: pick=exact[0]; note=None
    else:
        cands.sort(key=lambda c: dd(c[1],dt))
        if dd(cands[0][1],dt)>10 or (len(cands)>1 and dd(cands[0][1],dt)==dd(cands[1][1],dt)):
            flags.append('NO-DATE-MATCH t%d %s: %s×%s (أقرب جدول %s)'%(tid,dt,na,nb,cands[0][1])); continue
        pick=cands[0]; note='تاريخ البطاقة %s ≠ الجدول %s'%(dt,pick[1])
    mid,mdate,ta,tb,st,sa,sb=pick
    # الاتجاه: لازم الفريق يكون معروف من جهة واحدة بس. لو معرّف في الاتنين (ids متداخلة) منكتبش ونطلع تحذير
    if ta in ia and ta not in ib: fa,fb=s1,s2
    elif ta in ib and ta not in ia: fa,fb=s2,s1
    else:
        flags.append('AMBIGUOUS-SIDE t%d %s %s×%s (ta=%s ia=%s ib=%s)'%(tid,dt,na,nb,ta,ia,ib)); continue
    if len(exact)>1:
        # صفوف مكررة لنفس المباراة: لو فيه صف بنفس النتيجة بالحرف نتخطاه، ولو النتيجة مختلفة ما نكتبش ونطلع تحذير بالصفين
        dups=[(c[0],c[5],c[6]) for c in exact]
        if any((c[5],c[6])==(fa,fb) for c in exact): already+=1
        else: flags.append('DUP-CONFLICT t%d %s %s×%s: نسخ %s والبطاقة تقول %d-%d'%(tid,dt,na,nb,dups,fa,fb))
        continue
    if st=='cancelled':
        already+=1; continue  # فريق منسحب: مؤرشف بقرار 1/12/2026، لا يعاد إدخاله
    if st=='finished':
        if sa==fa and sb==fb: already+=1
        else: flags.append('CONFLICT m%d %s: بالقاعدة %s-%s، البطاقة تقول %d-%d'%(mid,mdate,sa,sb,fa,fb))
        continue
    db.execute("update matches set score_a=?,score_b=?,status='finished' where id=?",(fa,fb,mid))
    ok+=1
    if note: flags.append('ENTERED m%d مع ملاحظة: %s'%(mid,note))
print('entered',ok,'already',already,'flags',len(flags))
for f in flags: print(' ',f)
# standings: one group per league tournament (91-98), standings across all its league stages
now=datetime.datetime.now().isoformat(timespec='seconds')
for tid in (91,92,93,94,95,96,97,98,99):
    st=[r[0] for r in db.execute("select id from stages where tournament_id=? and has_standings=1 order by ordinal",(tid,))]
    if not st: continue
    g=db.execute("select g.id from groups g join stages s on s.id=g.stage_id where s.tournament_id=?",(tid,)).fetchone()
    if g: gid=g[0]
    else:
        cur=db.execute("insert into groups(stage_id,name_ar,ordinal,is_official) values(?,'المجموعة 1',1,0)",(st[0],)); gid=cur.lastrowid
    db.execute("delete from group_teams where group_id=? and team_id in (select team_id from tournament_teams where tournament_id=? and coalesce(withdrawn,0)=1)",(gid,tid))
    db.execute("insert or ignore into group_teams(group_id,team_id) select ?,team_id from tournament_teams where tournament_id=? and coalesce(withdrawn,0)=0",(gid,tid))
    db.execute("update matches set group_id=? where tournament_id=? and status<>'cancelled' and stage_id in (%s)"%(','.join(map(str,st))),(gid,tid))
    T={r[0]:[0,0,0,0,0,0] for r in db.execute('select team_id from group_teams where group_id=?',(gid,))}
    for a,b,x,y,wo in db.execute("select team_a_id,team_b_id,score_a,score_b,is_walkover from matches where group_id=? and status='finished' and team_a_id is not null and team_b_id is not null",(gid,)):
        if x is None or y is None: continue   # a finished row with no score never counts
        for t,f,ag in ((a,x,y),(b,y,x)):
            r=T.setdefault(t,[0,0,0,0,0,0]); r[0]+=1; r[3]+=(f or 0); r[4]+=(ag or 0)
            if f>ag: r[1]+=1
            else:
                r[2]+=1
                if wo: r[5]+=1
    rows=sorted(T.items(),key=lambda kv:(-(kv[1][1]*2+kv[1][2]-kv[1][5]),-(kv[1][3]-kv[1][4]),-kv[1][3]))
    db.execute('delete from standings where group_id=?',(gid,))
    for i,(t,r) in enumerate(rows,1):
        db.execute('insert into standings(group_id,team_id,played,wins,losses,pf,pa,diff,pts,rank,computed_at) values(?,?,?,?,?,?,?,?,?,?,?)',(gid,t,r[0],r[1],r[2],r[3],r[4],r[3]-r[4],r[1]*2+r[2]-r[5],i,now))
    print('t%d group %d standings %d teams'%(tid,gid,len(rows)))
db.commit(); print('done')
