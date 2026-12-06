# -*- coding: utf-8 -*-
"""Restore test: rebuild an empty schema_v3 database from a backup JSON, then prove it is equivalent.
usage: restore_test.py backup.json [live_url]   (exit 0 = all checks pass)"""
import sqlite3,json,sys,os,hashlib,urllib.request
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from v2core import Svc
H=os.path.dirname(os.path.abspath(__file__)); b=json.load(open(sys.argv[1],encoding='utf8')); live=sys.argv[2] if len(sys.argv)>2 else None
assert b['format']=='egy-central-backup-1'
P='/tmp/restore_test.db'
if os.path.exists(P): os.remove(P)
n=sqlite3.connect(P); n.executescript(open(H+'/schema_v3.sql',encoding='utf8').read())
if 'pw_hash' in b['tables']['users']['cols']:
    n.execute('alter table users add column pw_salt text'); n.execute('alter table users add column pw_hash text')
n.execute('pragma foreign_keys=off')
order=[t for t in b['tables'] if t not in ('standings',)]+['standings']
for t in order:
    v=b['tables'][t]
    if not n.execute("select 1 from sqlite_master where name=?",(t,)).fetchone():
        print('  note: table %s not in schema_v3 (extra table in backup), created from column names'%t); n.execute('create table %s(%s)'%(t,','.join(v['cols'])))
    for r in v['rows']: n.execute('insert into %s(%s) values(%s)'%(t,','.join(v['cols']),','.join('?'*len(v['cols']))),r)
n.commit(); R=[]
def rec(name,ok,d=''): R.append(ok); print(('PASS ' if ok else 'FAIL ')+name,d)
rec('1. every table restored with the same row count',all(n.execute('select count(*) from %s'%t).fetchone()[0]==len(v['rows']) for t,v in b['tables'].items()),'%d tables, %d rows'%(len(b['tables']),sum(len(v['rows']) for v in b['tables'].values())))
rec('2. integrity_check ok, no broken foreign keys',n.execute('pragma integrity_check').fetchone()[0]=='ok' and not n.execute('pragma foreign_key_check').fetchall())
# standings recomputed from restored matches must equal the backed-up standings
old={(r[0],r[1]):(r[2:9]) for r in n.execute('select group_id,team_id,played,wins,losses,pf,pa,diff,pts from standings')}
S=Svc(n)
for (sid,) in n.execute('select id from stages').fetchall(): S.recompute(sid)
new={(r[0],r[1]):(r[2:9]) for r in n.execute('select group_id,team_id,played,wins,losses,pf,pa,diff,pts from standings')}
rk_old={(r[0],r[1]):r[2] for r in n.execute('select group_id,team_id,rank from standings')}
rec('3. standings recomputed from restored matches = backed-up standings',old==new,'%d rows'%len(new))
# history: every match version above 1 has history rows
bad=n.execute('select count(*) from matches m where m.version-1<>(select count(*) from match_history h where h.match_id=m.id)').fetchone()[0]
rec('4. match history complete (version-1 = history rows)',bad==0,'%d mismatches'%bad)
if 'pw_hash' in b['tables']['users']['cols'] and os.path.exists('/tmp/api/secrets/admin.pw'):
    pw=open('/tmp/api/secrets/admin.pw').read().strip(); u=n.execute("select pw_salt,pw_hash from users where email='admin@demo.invalid'").fetchone()
    rec('5. restored demo-admin login still verifies (password hash intact)',hashlib.pbkdf2_hmac('sha256',pw.encode(),u[0].encode(),100000,32).hex()==u[1])
if live:
    cnt=json.load(urllib.request.urlopen(urllib.request.Request(live+'/api/health',headers={'user-agent':'t/1'})))['matches']
    rec('6. live API match count = restored',cnt==n.execute('select count(*) from matches').fetchone()[0],str(cnt))
sha=hashlib.sha256(json.dumps(b['tables'],ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:12]
print('backup content hash',sha,'created',b['created_at']); sys.exit(0 if all(R) else 1)
