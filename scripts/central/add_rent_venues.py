"""Adds a 'courts for rent' list (venue_places.rental_status='available') to p/rent-academies.html and en/p/en-rent-academies.html. Idempotent (marker RENTV). Usage: ROOT. DB-driven; rental source is the user (see rental_source)."""
import sqlite3,sys,re,html
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'; E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
rows=c.execute("select id,name_ar,gov,area,map_url from venue_places where rental_status='available' order by gov is null,gov,area is null,area,name_ar").fetchall()
def build(ar):
    h='<!--RENTV--><h2>%s</h2>'%('ملاعب للإيجار' if ar else 'Courts for rent')
    cur=None
    for r in rows:
        k=(r['gov'] or '',r['area'] or '')
        if k!=cur:
            if cur is not None: h+='</ul>'
            cur=k; lab=' - '.join(x for x in k if x) or ('مناطق أخرى' if ar else 'Other areas')
            h+='<h3>%s</h3><ul>'%E(lab)
        u=('v-%d.html'%r['id']) if ar else ('en-v-%d.html'%r['id'])
        m=(' <a href="%s" target="_blank" rel="noopener">%s</a>'%(E(r['map_url']),'📍 الخريطة' if ar else '📍 Map')) if r['map_url'] else ''
        h+='<li><a href="%s">%s</a> <span class="vst available" style="background:#d7f5e0;color:#0b5d2a;border-radius:10px;padding:2px 8px;font-size:12px;font-weight:800">%s</span>%s</li>'%(u,E(r['name_ar']),'متاح للإيجار' if ar else 'Available for rent',m)
    return h+'</ul><!--/RENTV-->'
for f,ar,anchor in (('p/rent-academies.html',True,'<h2>أكاديميات تلعب في دوري المراحل</h2>'),('en/p/en-rent-academies.html',False,'<h2>Academies playing in the age-stage league')):
    p=R+'/'+f; s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--RENTV-->.*?<!--/RENTV-->','',s,flags=re.S)
    blk=build(ar)
    if anchor and anchor in s: s=s.replace(anchor,blk+anchor,1)
    else:
        i=s.find('<!--SHR-->'); 
        if i<0: print('no anchor',f); continue
        j=s.rfind('</div>',0,i)
        s=s[:j]+blk+s[j:]
    open(p,'w',encoding='utf8').write(s); print(f,'ok',len(rows))
