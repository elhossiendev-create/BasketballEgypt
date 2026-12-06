# EN version of the Murtabit champion article (en/p/en-news-ittihad-alex-murtabit-champion-2026.html), built on the EN qadema news shell.
import re,sys,urllib.parse as U
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SL='en-news-anas-osama-role-ittihad-title-murtabit-final-2026'
T='Anas Osama at the Heart of Ittihad\'s Win: Reading the Final\'s Two Stars'
D='A look at how Anas Osama and Ehab Amin played in the Murtabit final won 80-76 by Ittihad, and Osama\'s role in the win.'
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
<p>Ittihad Alexandria beat Al Ahly 80-76 in the deciding game of the Murtabit League final, and two names stood out: Anas Osama and Ehab Amin. This is a look at how they played and the part they had in the game, based on the Egyptian Basketball Federation's stats graphic and our own live viewing. It is a critique of performance on the court, not of anyone personally.</p>
<h2>The numbers first</h2>
<p>Both players scored 20 points and finished level on rebounds (11) and assists (6). Amin made two three-pointers to Osama's one and had an efficiency rating of 28 to 27. Osama played 36:29, Amin 38:12.</p>
<ul><li>Anas Osama: 20 points, 1 three-pointer, 11 rebounds, 6 assists, efficiency 27, 36:29.</li><li>Ehab Amin: 20 points, 2 three-pointers, 11 rebounds, 6 assists, efficiency 28, 38:12.</li></ul>
<p>Osama's 20 were exactly a quarter of Ittihad's 80, and Amin's 20 were about 26% of Al Ahly's 76. Both teams leaned on their star to a similar degree, so the gap came from the rest of the roster, especially in the fourth quarter, which Ittihad won 24-17.</p>
<h2>Anas Osama's role</h2>
<p>In our view, from watching live, Osama shone and was one of the reasons Ittihad won. He is an Egypt national team player who came back to Ittihad this season, and he led the side in a final played without Mostafa Kijo, who is injured. A player in that role is measured by more than points: 11 rebounds and 6 assists show he helped on the glass and created for teammates, not only scored.</p>
<p>The graphic does not give his points by quarter, and it does not say who scored the last six points that settled the game, so we do not credit him with any single play. What we can say is that his numbers match those of Al Ahly's star, and his team came out on top.</p>
<h2>Ehab Amin and Amr El-Gendy: a high level and one rushed moment</h2>
<p>Amin had a strong game by the same numbers, and he and Amr El-Gendy were among the stars of the match for an Al Ahly side that led for most of it. We also saw some rushing in the final seconds, which cost Al Ahly its chance to come back. That is a note about one moment in a deciding game and takes nothing away from the players' performance in it or over the season. Al Ahly were closer to winning for long stretches and set the pace in the first two quarters.</p>
<h2>Bottom line</h2>
<p>The two stars were almost level on paper, but Ittihad won and took the title. In a game this tight, with the score level at 59-59, 64-64, 66-66 and 68-68 in the fourth quarter, the difference was in small details and in how steady the team stayed to the end.</p>
<p>Full report: <a href="en-news-ittihad-alex-murtabit-champion-2026.html">Ittihad Alexandria Beat Al Ahly to Win the Murtabit League</a>. The numbers: <a href="en-news-stars-anas-osama-ehab-amin-murtabit-final-2026.html">Anas Osama vs Ehab Amin by the numbers</a>.</p>
<p class="src">Sources: Egyptian Basketball Federation (EBF) stats graphic; the site's own live viewing.</p></div>'''
out=(head+"<div class='post-body entry-content float-container'>"+body+shr+shell[j:]).replace('Captain Mohamed Ragab - Coach of the Month',T)
open(R+'/en/p/'+SL+'.html','w',encoding='utf8').write(out); print('en article ok')
