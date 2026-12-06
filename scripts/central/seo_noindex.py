# Removes pages whose seo_pages.index_status is 'noindex' from sitemap.xml (editor override in seo_overrides). Run after seo_p1 in daily.sh.
import sqlite3,sys,re
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
c=sqlite3.connect('/tmp/central/multi_v3.db')
bad=[r[0] for r in c.execute("select canonical_url from seo_pages where index_status='noindex'")]
p=ROOT+'/sitemap.xml'; s=open(p,encoding='utf8').read(); n=0
for u in bad:
    t=re.sub(r'<url><loc>%s</loc>.*?</url>\n?'%re.escape(u),'',s); n+=(t!=s); s=t
open(p,'w',encoding='utf8').write(s); print('noindex removed from sitemap',n)
