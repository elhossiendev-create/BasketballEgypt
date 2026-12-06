# -*- coding: utf-8 -*-
"""Daily-chain step for ONE page: /tmp/gm/p/z-gz-u16-boys.html generated from the central DB.
Safe by design: never raises, never leaves a partial file. Exit 0 always. Output lines starting with ALERT are meant for the daily wake to report.
Guards: (1) DB integrity ok; (2) the live file must still be the one we last generated (hash) else SKIP+ALERT (someone changed it another way);
(3) generated page must have the same HTML skeleton (tags/classes/hrefs) as the current file, same table count, >0 rows, else keep the file."""
import os,sys,re,json,hashlib,subprocess,sqlite3,tempfile,shutil
H='/tmp/central'; PAGE='/tmp/gm/p/z-gz-u16-boys.html'; ST=H+'/gen_state.json'; DB=H+'/multi_v3.db'
sha=lambda b: hashlib.sha256(b).hexdigest()
def main():
    cur=open(PAGE,'rb').read(); st=json.load(open(ST)) if os.path.exists(ST) else {}
    if st.get('file_sha') and st['file_sha']!=sha(cur): print('ALERT gen_giza_u16: page changed outside the DB generator, skipped (no overwrite)'); return
    c=sqlite3.connect('file:'+DB+'?mode=ro',uri=True)
    if c.execute('pragma integrity_check').fetchone()[0]!='ok': print('ALERT gen_giza_u16: DB integrity failed, kept file'); return
    out=tempfile.mkdtemp(); env=dict(os.environ,SRC_FILE=PAGE,OUT_DIR=out,DB_FILE=DB)
    r=subprocess.run([sys.executable,H+'/preview_page.py','z-gz-u16-boys.html'],env=env,capture_output=True,text=True,timeout=120)
    if r.returncode or 'structure same:' not in r.stdout: print('ALERT gen_giza_u16: generation/validation failed, kept file:',(r.stderr or r.stdout)[-200:]); return
    new=open(out+'/after_clean.html','rb').read()
    sys.path.insert(0,H); import giza_u16_enh_lib
    new=giza_u16_enh_lib.enhance(new.decode('utf8'),c).encode('utf8')
    blk=lambda b: re.sub(rb'>[^<]*<',b'><',b[b.find(b'<details class="grp"'):b.rfind(b'</details>')+10])
    if b'id="u16sum"' in cur and blk(new)!=blk(cur): print('ALERT gen_giza_u16: page structure changed vs live, kept file'); return
    if len(re.findall(rb'<table',new))!=len(re.findall(rb'<table',cur)) or len(new)<0.5*len(cur): print('ALERT gen_giza_u16: sanity check failed, kept file'); return
    shutil.rmtree(out,ignore_errors=True)
    if new==cur: st['file_sha']=sha(cur); json.dump(st,open(ST,'w')); print('gen_giza_u16: no change'); return
    tmp=PAGE+'.tmpgen'; open(tmp,'wb').write(new); os.replace(tmp,PAGE)
    st['file_sha']=sha(new); json.dump(st,open(ST,'w')); print('gen_giza_u16: page regenerated from DB')
try: main()
except Exception as e: print('ALERT gen_giza_u16: error, kept file:',repr(e)[:150])
