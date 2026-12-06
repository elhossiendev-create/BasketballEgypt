# -*- coding: utf-8 -*-
"""Clubs page redesigned: grouped by zone, cards (not a table). Idempotent; keeps a JSON snapshot of the old table rows. Run: clubs_zones.py ROOT"""
import re,sys,json,os,html
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
P=R+'/p/clubs.html'; SNAP='/tmp/central/clubs_rows.json'
s=open(P,encoding='utf8').read()
snap=json.load(open(SNAP)) if os.path.exists(SNAP) else {}
# parse any old-style table sections (h2 followed by table)
for m in re.finditer(r'<h2>([^<]*?)\s*\(\d+\)</h2><div class="tw"><table>.*?</table></div>',s,re.S):
    zone=m.group(1).strip()
    for h,n,a,t,mp in re.findall(r'<tr><td><a href="((?:club|t-team)-[^"]+)">([^<]+)</a></td><td>([^<]*)</td><td>(\d+)</td>(?:<td>(?:<a href="([^"]+)">)?)?',m.group(0)):
        snap.setdefault(h,{'name':n,'area':('' if ('منطقة' in a or 'الدوريات' in a) else a),'teams':int(t),'map':mp,'zone':zone})
json.dump(snap,open(SNAP,'w'),ensure_ascii=False)
def zn(z):
    if z.startswith('القاهرة والمحافظات'): return 'القاهرة والمحافظات'
    if z.startswith('الدوريات الوطنية'): return 'أندية الدوريات الوطنية'
    return z.replace('منطقة ','')
ORDER=['القاهرة والمحافظات','الإسكندرية','كفرالشيخ','أسيوط','قنا والأقصر والبحر الأحمر','أندية الدوريات الوطنية']
G={}
for h,v in snap.items(): G.setdefault(zn(v['zone']),[]).append((h,v))
zs=[z for z in ORDER if z in G]+[z for z in G if z not in ORDER]
CSS='<style data-cz="1">.cz-chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 16px}.cz-chips a{background:#E8590C;color:#fff!important;border-radius:16px;padding:6px 14px;font-weight:700;font-size:14px;text-decoration:none}.cz-chips a small{opacity:.85;font-weight:600}details.cz{margin:12px 0;border:2px solid #E8590C;border-radius:14px;background:#fff;overflow:hidden}details.cz>summary{cursor:pointer;list-style:none;padding:12px 14px;font-weight:800;font-size:18px;color:#1B2A41;background:#FFF4E8;display:flex;justify-content:space-between;align-items:center}details.cz>summary::-webkit-details-marker{display:none}details.cz>summary:after{content:"\\25BE";color:#E8590C;font-size:22px}details.cz[open]>summary:after{transform:rotate(180deg)}.cz-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;padding:12px}.cz-c{display:flex;flex-direction:column;gap:4px;border:1px solid #f2d9bf;border-radius:12px;background:#FFF4E8;padding:10px;text-align:center;position:relative}.cz-c .av{width:44px;height:44px;border-radius:50%;background:#1B2A41;color:#fff;font-weight:800;font-size:20px;display:flex;align-items:center;justify-content:center;margin:0 auto 2px}.cz-c a.nm{font-weight:800;color:#1B2A41!important;text-decoration:none;font-size:14px;line-height:1.4}.cz-c a.nm:after{content:"";position:absolute;inset:0}.cz-c small{color:#666;font-size:12px}.cz-c a.mp{position:relative;z-index:2;font-size:12px;color:#E8590C!important;font-weight:700}</style>'
def card(h,v):
    ini=E((re.sub(r'^(ال|ا)(?=\S{3})','',re.sub(r'[^\w ]','',v['name']).strip()) or v['name'])[:1])
    t='<small>%d فريق</small>'%v['teams'] if v['teams'] else '<small>لا فرق مسجلة بعد</small>'
    ar='<small>%s</small>'%E(v['area']) if v['area'] else ''
    mp='<a class="mp" href="%s" rel="noopener">📍 الخريطة</a>'%E(v['map']) if v.get('map') else ''
    return '<div class="cz-c"><div class="av">%s</div><a class="nm" href="%s">%s</a>%s%s%s</div>'%(ini,h,E(v['name']),t,ar,mp)
slug=lambda i:'cz-%d'%i
chips=''.join('<a href="#%s">%s <small>(%d)</small></a>'%(slug(i),E(z),len(G[z])) for i,z in enumerate(zs))
secs=''
for i,z in enumerate(zs):
    lst=sorted(G[z],key=lambda x:x[1]['name'])
    secs+='<details class="cz" id="%s" open><summary><span>%s</span><span style="font-size:14px;color:#E8590C">%d نادي</span></summary><div class="cz-grid">%s</div></details>'%(slug(i),E(z),len(lst),''.join(card(h,v) for h,v in lst))
body='<!--CZ--><p>كل الأندية مقسمة حسب المنطقة. اضغط على النادي لتشوف فرقه في كل الفئات والبطولات.</p><div class="cz-chips">%s</div>%s<!--/CZ-->'%(chips,secs)
s=re.sub(r'<style data-cz="1">.*?</style>','',s,flags=re.S)
if '<!--CZ-->' in s: s=re.sub(r'<!--CZ-->.*?<!--/CZ-->',lambda m:body,s,flags=re.S)
else:
    a=s.find('<p>كل الأندية في مكان واحد'); 
    assert a>0
    e=s.find('</div></div>',s.rfind('</table></div>'))  # end of last table wrapper
    e=s.rfind('</table></div>')+len('</table></div>')
    # last section may be followed by other content: keep tail after final table
    s=s[:a]+body+s[e:]
s=s.replace('</head>',CSS+'</head>',1)
open(P,'w',encoding='utf8').write(s)
json.dump([(i,z) for i,z in enumerate(zs)],open('/tmp/central/clubs_zones.json','w'),ensure_ascii=False)
print('clubs zones',[(z,len(G[z])) for z in zs])
