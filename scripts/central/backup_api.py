# -*- coding: utf-8 -*-
"""RETIRED 2026-12-16. The demo API login no longer authenticates and its data lives in a Durable Object (no KV to read). The real backups are scripts/central/backup_db.py (SQLite hot backup) plus the Pages mirror. Do not schedule this script.

Original purpose: daily backup of the test API database (login as the demo admin, download /api/backup, restore-test, commit to the private repo). Never prints tokens or passwords."""
import json,urllib.request,subprocess,sys,os,datetime,glob,base64
U='https://basket-api-test-m3x9.basket-egypt.workers.dev'; H='/tmp/central'; BK='/tmp/bk'
def call(m,p,tok=None,body=None):
    r=urllib.request.Request(U+p,method=m,data=json.dumps(body).encode() if body is not None else None,headers={'content-type':'application/json','user-agent':'backup/1.0',**({'authorization':'Bearer '+tok} if tok else {})})
    with urllib.request.urlopen(r,timeout=60) as x: return json.load(x)
_pwf=os.environ.get('ADMIN_PW_FILE') or '/home/sandbox/.vault/egy-basketball-admin-api-egybasketball-com-e4a00f/password'
if not os.path.exists(_pwf):
    _pwf='/tmp/api/secrets/admin.pw'
pw=open(_pwf).read().strip()
tok=call('POST','/api/login',None,{'email':'admin@demo.invalid','password':pw})['token']
b=call('GET','/api/backup',tok); day=datetime.date.today().isoformat()
f='%s/central/backups/api-backup-%s.json'%(BK,day); os.makedirs(os.path.dirname(f),exist_ok=True)
json.dump(b,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
r=subprocess.run([sys.executable,H+'/restore_test.py',f,U],capture_output=True,text=True); print(r.stdout)
if r.returncode!=0: print('RESTORE TEST FAILED'); sys.exit(2)
for old in sorted(glob.glob(BK+'/central/backups/api-backup-*.json'))[:-14]: os.remove(old)
import os as _os; _v=_os.environ.get('VAULT') or _os.path.expanduser('~/.vault')
tk=open(_v+'/github-token-elhossiendev-create-a12348/password').read().strip(); ex='Authorization: Basic '+base64.b64encode(('x-access-token:'+tk).encode()).decode()
def git(*a): return subprocess.run(['git','-C',BK,'-c','user.name=backup','-c','user.email=backup@users.noreply.github.com']+list(a),capture_output=True,text=True)
git('add','central/backups'); c=git('commit','-qm','API backup %s (restore test passed)'%day); 
p=git('-c','http.extraheader='+ex,'push','https://github.com/elhossiendev-create/BasketballEgypt-private-backup.git','HEAD:main')
print('pushed' if p.returncode==0 else 'PUSH FAILED: '+p.stderr.replace(tk,'X')[-200:]); sys.exit(0 if p.returncode==0 else 3)
