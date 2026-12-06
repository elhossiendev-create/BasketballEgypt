# Results-table pages for competitions not (yet) in the DB. Data: /tmp/central/verified_results.json (verified published results only). Run after news.html is final. Usage: verified_results_pages.py ROOT
import re,sys,json,html
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); E=html.escape
src=open(R+'/p/news.html',encoding='utf8').read()
a=src.index('<div class="nw">'); b=src.index('</ul></div>',a)+len('</ul></div>')
sm=open(R+'/sitemap.xml',encoding='utf8').read(); add=''
for pg in json.load(open('/tmp/central/verified_results.json',encoding='utf8')):
    rows=''
    for r in pg['rows']:
        sc=('%s-%s'%(r['sa'],r['sb'])) if r['sa'] is not None else 'غير معلنة'
        extra=(' <small>(%s)</small>'%E(r['note'])) if r.get('note') else ''
        when=r['date']+((' '+r['time']) if r['time'] else '')
        rows+='<tr><td>%s</td><td>%s</td><td>%s ضد %s</td><td><b>%s</b>%s</td><td>%s</td><td><a href="news-%s.html">الخبر</a></td></tr>'%(E(when),E(r['stage']),E(r['a']),E(r['b']),sc,extra,E(r['venue']),r['news'])
    zl={9:'gharbia',5:'beheira'}[pg['zone_id']]
    body='<div class="nw"><style>.vr{width:100%;border-collapse:collapse;font-size:14px;background:#fff}.vr th{background:#1B2A41;color:#fff;padding:6px}.vr td{border-bottom:1px solid #f2d9bf;padding:6px;text-align:center}.vr b{color:#E8590C}</style><p>'+E(pg['stage_note'])+'</p><div style="overflow-x:auto"><table class="vr"><tr><th>الموعد</th><th>المرحلة</th><th>المباراة</th><th>النتيجة (الفريق الأول - الثاني)</th><th>الملعب</th><th></th></tr>'+rows+'</table></div><p><a href="z-'+zl+'.html">← صفحة المنطقة</a></p></div>'
    out=src[:a]+body+src[b:]
    out=out.replace('<title>الأخبار | Egy Basketball','<title>%s | Egy Basketball'%pg['title'],1)
    out=out.replace("<h1 class='post-title entry-title'>الأخبار","<h1 class='post-title entry-title'>%s"%pg['title'],1)
    out=out.replace('content="أخبار كرة السلة المصرية على Egy Basketball."','content="%s على Egy Basketball، النتائج الموثقة فقط."'%pg['title'])
    out=out.replace('https://egybasketball.com/p/news.html','https://egybasketball.com/p/'+pg['slug'])
    open(R+'/p/'+pg['slug'],'w',encoding='utf8').write(out)
    if pg['slug'] not in sm: add+='<url><loc>https://egybasketball.com/p/%s</loc></url>\n'%pg['slug']
    print('verified page',pg['slug'],len(pg['rows']))
if add: open(R+'/sitemap.xml','w',encoding='utf8').write(sm.replace('</urlset>',add+'</urlset>'))
