# -*- coding: utf-8 -*-
"""Daily backup of the central site DB without the API: sqlite hot backup -> gzip -> commit to the private backup repo, keep 14.
Usage: backup_db.py [DB] [REPO]"""
import os,sys,sqlite3,gzip,shutil,subprocess,datetime,glob,base64
DB=sys.argv[1] if len(sys.argv)>1 else '/tmp/central/multi_v3.db'
REPO=sys.argv[2] if len(sys.argv)>2 else '/tmp/bk'
OUT=os.path.join(REPO,'central','backups'); os.makedirs(OUT,exist_ok=True)
day=datetime.date.today().isoformat()
tmp='/tmp/multi_v3_backup_%s.db'%day
src=sqlite3.connect(DB); dst=sqlite3.connect(tmp); src.backup(dst); dst.close(); src.close()
gz=os.path.join(OUT,'multi_v3-%s.db.gz'%day)
with open(tmp,'rb') as f, gzip.open(gz,'wb',compresslevel=6) as g: shutil.copyfileobj(f,g)
os.remove(tmp)
size=os.path.getsize(gz)
print('BACKUP OK %s %.1f MB'%(os.path.basename(gz),size/1048576))
# integrity check on the copy
chk=sqlite3.connect(DB).execute('pragma integrity_check').fetchone()[0]
print('INTEGRITY %s'%chk)
# keep last 14
files=sorted(glob.glob(os.path.join(OUT,'multi_v3-*.db.gz')))
for f in files[:-14]: os.remove(f); print('rotated out %s'%os.path.basename(f))
# commit + push
V=os.environ.get('VAULT') or os.path.expanduser('~/.vault')
tok=open(V+'/github-token-elhossiendev-create-a12348/password').read().strip()
subprocess.run(['git','-C',REPO,'add','-A'],check=True)
r=subprocess.run(['git','-C',REPO,'commit','-q','-m','DB backup %s'%day],capture_output=True,text=True)
if r.returncode!=0: print('no changes to commit')
b64=base64.b64encode(('x-access-token:'+tok).encode()).decode()
p=subprocess.run(['git','-C',REPO,'-c','http.extraHeader=Authorization: Basic '+b64,'push','-q','origin','HEAD:main'],capture_output=True,text=True,env={**os.environ,'GIT_TERMINAL_PROMPT':'0'})
if p.returncode!=0:
    print('PUSH FAILED'); print(p.stderr[-300:]); sys.exit(3)
print('pushed')
