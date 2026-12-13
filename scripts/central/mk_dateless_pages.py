# -*- coding: utf-8 -*-
"""Build p/m-<id>.html for matches that have no date in the DB (owner via Main 2026-12-13):
every match in the DB gets a link, with the date shown as «التاريخ يُعلن لاحقاً» and NO startDate in the
SportsEvent JSON-LD (never invent a date). Usage: mk_dateless_pages.py ROOT id1 id2 ..."""
import os,sys,subprocess
ROOT=sys.argv[1]; ids=[x for x in sys.argv[2:] if x.isdigit()]
assert ids, 'no ids'
src=open('/tmp/central/seo_pages.py',encoding='utf8').read()
# 1) whitelist
mloop="for (mid,d,tm,stt,wo,sa,sb,ia,na,ib,nb,vid,vn,vmu,tn,sea,agid,ra,stn,stid,gid,gn,rn,tid,slot_a,slot_b) in rows:\n"
assert mloop in src
src=src.replace(mloop,"if True:\n    pass\n"+mloop+"    if mid not in ONLY:\n        continue\n",1)
# 2) include dateless rows for the requested ids only
oldw="where m.match_date is not null and m.status in('scheduled','finished','postponed')"
assert oldw in src
src=src.replace(oldw,"where (m.match_date is not null or m.id in (%s)) and m.status in('scheduled','finished','postponed')"%','.join(ids),1)
# 3) date shown as 'to be announced' when unknown
anchor="for (mid,d,tm,stt,wo,sa,sb,ia,na,ib,nb,vid,vn,vmu,tn,sea,agid,ra,stn,stid,gid,gn,rn,tid,slot_a,slot_b) in rows:\n"
src=src.replace(anchor,"_SD=shortdate\ndef shortdate(x):\n    return _SD(x) if x else 'التاريخ يُعلن لاحقاً'\n_LD=longdate\ndef longdate(x):\n    return _LD(x) if x else 'التاريخ يُعلن لاحقاً'\n"+anchor,1)
# 4) never emit a startDate we do not have
oldsd='"startDate":d+(\'T\'+hm(tm)+\':00+02:00\' if tm else \'\'),'
assert oldsd in src
src=src.replace(oldsd,'**({"startDate":d+(\'T\'+hm(tm)+\':00+02:00\' if tm else \'\')} if d else {}),',1)
# 5) card gets an empty date instead of None
src=src.replace("cd=card(tourn,d,tm,","cd=card(tourn,d or '',tm,",1)
src="import os\nONLY=set(int(x) for x in os.environ.get('ONLY_MIDS','').split(',') if x.strip())\n"+src
src=src.replace("# groups\nng=0;titles={}","sys.exit(0)\n# groups\nng=0;titles={}",1)
p='/tmp/central/seo_dateless.py'
open(p,'w',encoding='utf8').write(src)
env=dict(os.environ,ONLY_MIDS=','.join(ids),PYTHONPATH='/tmp/central')
r=subprocess.run([sys.executable,p,ROOT],env=env,capture_output=True,text=True)
print('OUT',(r.stdout or '').strip()[-600:]); print('ERR',(r.stderr or '').strip()[-1500:]); print('rc',r.returncode)
