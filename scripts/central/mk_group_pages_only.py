# Build p/g-<id>.html for a whitelist of group ids using seo_pages.py machinery. Usage: mk_group_pages_only.py ROOT gid1 gid2 ...
import os,sys,subprocess
ROOT=sys.argv[1]; gids=[x for x in sys.argv[2:] if x.isdigit()]
src=open('/tmp/central/seo_pages.py',encoding='utf8').read()
mloop="for (mid,d,tm,stt,wo,sa,sb,ia,na,ib,nb,vid,vn,vmu,tn,sea,agid,ra,stn,stid,gid,gn,rn,tid,slot_a,slot_b) in rows:\n"
assert mloop in src
src=src.replace(mloop,mloop+"    if mid not in ONLY_M: continue\n",1)
gloop="for gid,gn,stn,tid,tn,sea,rn,ra,_ in G:\n"
assert gloop in src
src=src.replace(gloop,gloop+"    if ONLY_G and gid not in ONLY_G: continue\n",1)
src="import os\nONLY_M=set(int(x) for x in os.environ.get('ONLY_MIDS','').split(',') if x.strip())\nONLY_G=set(int(x) for x in os.environ.get('ONLY_GIDS','').split(',') if x.strip())\n"+src
src=src.replace("# real 404 page","sys.exit(0)\n# real 404 page",1)
open('/tmp/central/seo_group_only.py','w',encoding='utf8').write(src)
env=dict(os.environ,ONLY_MIDS=','.join(sys.argv[3:]),ONLY_GIDS=','.join(gids),PYTHONPATH='/tmp/central')
r=subprocess.run([sys.executable,'/tmp/central/seo_group_only.py',ROOT],env=env,capture_output=True,text=True)
print('OUT',(r.stdout or '').strip()[-400:]); print('ERR',(r.stderr or '').strip()[-800:]); print('rc',r.returncode)
