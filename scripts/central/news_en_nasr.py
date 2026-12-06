# EN version of the Murtabit champion article (en/p/en-news-ittihad-alex-murtabit-champion-2026.html), built on the EN qadema news shell.
import re,sys,urllib.parse as U
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SL='en-news-nasr-city-zohour-murtabit-women-9-12-2026'
T='Nasr City win the return game as Zohour advance to play for ninth'
D='Nasr City beat Zohour 64-61 in the return leg of the 9th-12th place semifinals of the Egyptian Women\'s Martabet League; Zohour advance 7-5 on competition points.'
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
<p>Nasr City beat Zohour 64–61 on Saturday, November 28, in the return leg of the ninth-to-12th-place classification semifinals of the Egyptian Women's Martabet Basketball League. Zohour had won the first leg 59–46.</p>
<p>Nasr City led 38–29 at halftime and held on despite Zohour winning the fourth quarter 17–12. Hagar Sohaib scored 18 points and recorded six steals for Nasr City, while Laila Khaled led all scorers with 19 points and added eight rebounds for Zohour. They shared the game's highest efficiency rating at 21.</p>
<p>Zohour's under-16 girls won 82–76 and 78–62, giving the club a 7–5 victory on competition points. Zohour will face Olympic for ninth place, while Nasr City will meet New Giza for 11th.</p></div>'''
out=(head+"<div class='post-body entry-content float-container'>"+body+shr+shell[j:]).replace('Captain Mohamed Ragab - Coach of the Month',T)
open(R+'/en/p/'+SL+'.html','w',encoding='utf8').write(out); print('en article ok')
