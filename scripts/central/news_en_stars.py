# EN version of the Murtabit champion article (en/p/en-news-ittihad-alex-murtabit-champion-2026.html), built on the EN qadema news shell.
import re,sys,urllib.parse as U
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SL='en-news-stars-anas-osama-ehab-amin-murtabit-final-2026'
T='Anas Osama vs Ehab Amin: The Murtabit Final Stars by the Numbers'
D='Anas Osama (Ittihad) and Ehab Amin (Al Ahly) each scored 20 points in the Murtabit League final won 80-76 by Ittihad.'
shell=open(R+'/en/p/en-news-qadema-men-senior.html',encoding='utf8').read()
i=shell.find("<div class='post-body"); j=shell.find("<div class='post-bottom'")
mid=shell[i:j]; k=mid.find('<!--SHR-->'); shr=mid[k:]
OT='Upcoming matches: Men'; OS='en-news-qadema-men-senior'
def fix(x):
    x=x.replace(OS,SL).replace(U.quote(OT,safe=''),U.quote(T,safe='')).replace(OT,T)
    return x
head=fix(shell[:i])
head=head.replace('Captain Mohamed Ragab - Coach of the Month',T).replace("data-title='"+T+" | Egy Basketball'","data-title='"+T+" | Egy Basketball'").replace("<a href='../index.html'>Coach of the Month</a></div><p>Captain Mohamed Ragab</p>","<a href='../index.html'>Egy Basketball</a></div><p>Basketball in Egypt</p>")
head=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+D,head)
head=re.sub(r'(property="og:description" content=")[^"]*',lambda m:m.group(1)+D,head)
head=re.sub(r'(name="twitter:description" content=")[^"]*',lambda m:m.group(1)+D,head)
shr=fix(shr)
A=lambda u,t:'<a href="%s" rel="noopener nofollow" target="_blank">%s</a>'%(u,t)
TH='<th style="border:1px solid #bbb;padding:4px;background:#eee">%s</th>'
TD='<td style="border:1px solid #bbb;padding:4px">%s</td>'
def tbl(hs,rows):
    return '<div class="tw"><table dir="ltr" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(''.join(TH%h for h in hs),''.join('<tr>'+''.join(TD%c for c in r)+'</tr>' for r in rows))
QT=tbl(('Quarter','Ittihad Alexandria','Al Ahly','Score after'),[('1st','16','24','16-24'),('2nd','19','20','35-44 (halftime)'),('3rd','21','15','56-59'),('4th','24','17','80-76'),('Total','80','76','')])
UF,UY,U7=[open(x).read().strip() for x in ('/tmp/central/u_fil.txt','/tmp/central/u_yk.txt','/tmp/central/u_y7.txt')]
body='''<div class="nw"><p class="dt">Monday 30 November 2026</p>
<p>In the deciding game of the Murtabit League men's final, which Ittihad Alexandria won 80-76 over Al Ahly, the two teams' stars Anas Osama and Ehab Amin finished level on points, with 20 each.</p>
<img src="../../img/news-final-stars-2026.jpg" width="1200" height="636" alt="Anas Osama and Ehab Amin stats in the Murtabit final">
<h2>The numbers</h2>
'''+tbl(('Player','Minutes','Points','3-pointers','Rebounds','Assists','Efficiency'),[('Anas Osama (Ittihad)','36:29','20','1','11','6','27'),('Ehab Amin (Al Ahly)','38:12','20','2','11','6','28')])+'''
<p>Both players matched each other in points, rebounds and assists (20, 11 and 6). Amin made two three-pointers to Osama's one, and had an efficiency rating one point higher (28 to 27).</p>
<p>Full report: <a href="en-news-ittihad-alex-murtabit-champion-2026.html">Ittihad Alexandria Beat Al Ahly to Win the Murtabit League</a>.</p>
<p class="src">Source: Egyptian Basketball Federation (EBF) stats graphic from the final.</p></div>'''
out=(head+"<div class='post-body entry-content float-container'>"+body+shr+shell[j:]).replace('Captain Mohamed Ragab - Coach of the Month',T)
open(R+'/en/p/'+SL+'.html','w',encoding='utf8').write(out); print('en article ok')
