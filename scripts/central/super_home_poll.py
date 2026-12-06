# Winner poll (match 2907 Ahly x Zamalek, same pm_2907 poll as the match page) under the Super Cup card on the AR homepage. Idempotent. Skips if the card is not the Super card. Usage: super_home_poll.py ROOT
import re,sys,sqlite3
sys.path.insert(0,'/tmp/central')
from poll_block import poll
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
db=sqlite3.connect('/tmp/central/multi_v3.db')
fin=db.execute("select score_a from matches where id=2907").fetchone()[0] is not None
p=R+'/index.html'; s=open(p,encoding='utf8').read()
s=re.sub(r'<!--SROW--><style>.*?</style><div class="sprow">','',s,flags=re.S)
s=s.replace('</div><!--/SROW-->','')
s=re.sub(r'<!--SPOLL-->.*?<!--/SPOLL-->','',s,flags=re.S)
i=s.find('<div class="cdb"')
if i<0 or 'p/super-men.html' not in s[i:i+9000]: print('super card not on home, skip'); open(p,'w',encoding='utf8').write(s); sys.exit()
j=s.find('</script></div></div>',i)
if j<0: print('card end not found'); sys.exit(1)
j+=len('</script></div></div>')
h=poll(2907,'الأهلي','الزمالك','https://egybasketball.com/p/m-2907.html?s=2#poll',None,'السوبر المصري رجال',fin,'')
h=h.replace("href','#mcard'","href','p/m-2907.html#mcard'").replace('شوف نتيجة المباراة بالأعلى','شوف نتيجة المباراة')
h=h.replace('المباراة، والتصويت بيقفل مع بدايتها.','المباراة الاثنين 14 ديسمبر 2026، والتصويت بيقفل مع بدايتها.')
CSS='<style>.sprow{display:flex;flex-direction:row;gap:14px;align-items:stretch;flex-wrap:wrap;margin:12px 0}.sprow>.cdb{flex:2 1 0;min-width:300px;width:auto;margin:0!important;padding:6px 10px!important;font-size:90%}.sprow>.cdb .tm{font-size:15px!important}.sprow>.cdb .bsh{gap:4px!important}.sprow>.cdb .bsh a{padding:4px 8px!important;font-size:11px!important}.sprow>#poll{flex:1 1 0;min-width:220px;margin:0!important}@media(max-width:700px){.sprow>.cdb,.sprow>#poll{flex:1 1 100%}}</style>'
s=s[:j]+'<!--SPOLL-->'+h+'<!--/SPOLL--></div><!--/SROW-->'+s[j:]
s=s[:i]+'<!--SROW-->'+CSS+'<div class="sprow">'+s[i:]
open(p,'w',encoding='utf8').write(s); print('super home poll added')
