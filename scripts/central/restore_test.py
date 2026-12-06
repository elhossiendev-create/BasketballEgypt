# -*- coding: utf-8 -*-
"""Restore test: take the newest DB backup, decompress it to a scratch dir (never touching the live DB),
run integrity_check, and compare core table counts with the live DB.
Usage: restore_test.py [LIVE_DB] [BACKUP_DIR]"""
import os,sys,sqlite3,gzip,shutil,tempfile
LIVE=sys.argv[1] if len(sys.argv)>1 else '/tmp/central/multi_v3.db'
BDIR=sys.argv[2] if len(sys.argv)>2 else '/tmp/bk/central/backups'
TABLES=['matches','clubs','news','stages','tournaments','venues']
import glob
cands=sorted(glob.glob(os.path.join(BDIR,'multi_v3-*.db.gz')))
if not cands: print('RESTORE FAIL: no backups in %s'%BDIR); sys.exit(2)
gz=cands[-1]
tmpd=tempfile.mkdtemp(prefix='restoretest_')
out=os.path.join(tmpd,'restored.db')
with gzip.open(gz,'rb') as f, open(out,'wb') as g: shutil.copyfileobj(f,g)
print('BACKUP %s (%.1f MB gz -> %.1f MB db)'%(os.path.basename(gz),os.path.getsize(gz)/1048576,os.path.getsize(out)/1048576))
rc=sqlite3.connect(out)
ok=rc.execute('pragma integrity_check').fetchone()[0]
print('INTEGRITY %s'%ok)
def counts(db):
    c=sqlite3.connect(db); d={}
    names={r[0] for r in c.execute("select name from sqlite_master where type='table'")}
    for t in TABLES:
        d[t]=c.execute('select count(*) from "%s"'%t).fetchone()[0] if t in names else None
    d['_tables']=len(names)
    c.close(); return d
live=counts(LIVE); rest=counts(out)
bad=[]
for t in TABLES+['_tables']:
    a,b=live.get(t),rest.get(t)
    flag='ok' if a==b else 'DIFF'
    if a!=b: bad.append(t)
    print('%-12s live=%-7s restored=%-7s %s'%(t,a,b,flag))
rc.close(); shutil.rmtree(tmpd,ignore_errors=True)
print('RESULT %s'%('PASS' if ok=='ok' and not bad else 'FAIL '+','.join(bad)))
sys.exit(0 if (ok=='ok' and not bad) else 3)
