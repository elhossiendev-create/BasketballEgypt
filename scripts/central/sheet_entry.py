# -*- coding: utf-8 -*-
# Enter zone-committee master-sheet results into DB. Idempotent.
# Rules: match by tournament+teams (normalized); prefer exact-date scheduled fixture,
# else unique scheduled fixture for the pairing; update date to sheet date; set
# is_walkover for 20-0/0-20 (user: 20-0 = forfeit). Never touch finished matches.
import json, sqlite3, re, sys
APPLY = len(sys.argv)>1 and sys.argv[1]=='apply'

def norm(s):
    if not s: return None
    s = s.strip()
    # sheet abbreviations for the same club names used in the DB (13 Dec 2026)
    s = re.sub(r'^م\s*ش\s+', 'مركز شباب ', s)
    s = re.sub(r'^(نادى|نادي)\s+', '', s)
    s = s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
    return re.sub(r'\s+',' ',s)
ALIAS = {'الموهوبين':'موهوبين الدقهليه'}
def key_of(name): 
    n = norm(name); return ALIAS.get(n, n)

CAT = {('14','بنين'):91, ('14','بنات'):92, ('16','بنين'):93, ('16','بنات'):94,
       ('18','بنين'):95, ('18','بنات'):96, ('20','بنين'):97, ('20','بنات'):98}

rows = [r for r in json.load(open('/tmp/g_full_rows.json')) if len(r)>3 and r[1] and r[2] and r[3]]
db = sqlite3.connect('multi_v3.db'); db.row_factory = sqlite3.Row
cur = db.cursor()

entered=skipped=0; problems=[]
claimed=set()
for r in rows:
    day,d,tA,tB,tm,field,sA,sB,key2,age,gen = (list(r)+[None]*11)[:11]
    if sA is None or sB is None: continue
    tid = 99 if age is None else CAT.get((str(age),gen))
    if tid is None: problems.append(('UNMAPPED',d,tA,tB)); continue
    sA,sB = int(float(sA)), int(float(sB))
    ka,kb = key_of(tA), key_of(tB)
    allm = cur.execute("""select m.id,m.match_date d,m.status,m.score_a sa,m.score_b sb,ta.name_ar na,tb.name_ar nb
        from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
        where m.tournament_id=?""",(tid,)).fetchall()
    pair = [m for m in allm if {key_of(m['na']),key_of(m['nb'])}=={ka,kb}]
    fin = [m for m in pair if m['status']=='finished']
    sch = [m for m in pair if m['status']=='scheduled']
    # already entered?
    if any({(m['sa'],m['sb']),(m['sb'],m['sa'])} & {(sA,sB)} for m in fin):
        skipped+=1; continue
    # same-date finished with different score -> real conflict, never touch
    if any(m['d']==d for m in fin):
        problems.append(('REAL-CONFLICT',tid,d,tA,sA,sB,tB,'DB has '+';'.join('%s %s-%s %s'%(m['na'],m['sa'],m['sb'],m['nb']) for m in fin if m['d']==d))); continue
    exact = [m for m in sch if m['d']==d and m['id'] not in claimed]
    rest = sorted((m for m in sch if m['id'] not in claimed), key=lambda m:(abs((__import__('datetime').date.fromisoformat(m['d'])-__import__('datetime').date.fromisoformat(d)).days), m['d']))
    target = (exact[0] if exact else (rest[0] if rest else None))
    if not target:
        problems.append(('NO-FIXTURE',tid,d,tA,sA,sB,tB,'scheduled:'+','.join(m['d'] for m in sch))); continue
    # orient scores to DB team order
    if key_of(target['na'])==ka: fa,fb = sA,sB
    else: fa,fb = sB,sA
    wo = 1 if (fa,fb) in [(20,0),(0,20)] else 0
    note = '' if target['d']==d else ' [DATE %s->%s]'%(target['d'],d)
    print('enter t%s %s %s %s-%s %s%s%s' % (tid,d,target['na'],fa,fb,target['nb'],' [FORFEIT]' if wo else '', note))
    claimed.add(target['id'])
    if APPLY:
        cur.execute("update matches set status='finished', score_a=?, score_b=?, match_date=?, is_walkover=? where id=?",
                    (fa,fb,d,wo,target['id']))
    entered+=1
print('entered:%d skipped-already:%d problems:%d' % (entered,skipped,len(problems)))
for p in problems: print(' !!',p)
if APPLY: db.commit()
