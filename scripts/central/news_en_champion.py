# EN version of the Murtabit champion article (en/p/en-news-ittihad-alex-murtabit-champion-2026.html), built on the EN qadema news shell.
import re,sys,urllib.parse as U
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
SL='en-news-ittihad-alex-murtabit-champion-2026'
T='Ittihad Alexandria Beat Al Ahly to Win the Murtabit League'
D='Ittihad Alexandria beat Al Ahly 80-76 in the deciding game to win the Murtabit League men\'s title.'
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
<img src="../../img/news-ittihad-champions-2026.jpg" width="900" height="1126" alt="Ittihad Alexandria, Murtabit League champions 2026" style="max-width:100%;height:auto">
<p>Ittihad Alexandria won the Murtabit League men's basketball title, beating Al Ahly 80-76 in the deciding game played on the evening of Monday 30 November 2026 in Hall 1 at Cairo International Stadium. The title returns to Alexandria after a long wait. It is Ittihad's ninth in the competition and its first since 2019, and it ends Al Ahly's run as champion.</p>
<h2>Three straight wins over Al Ahly</h2>
<p>Ittihad took the men's final with three straight wins over Al Ahly's first team: 69-63 in the first leg on Wednesday 25 November, 96-84 in the second leg on Friday 27 November, and 80-76 in the deciding game. The two clubs reached the decider level on points (6 each) because the Al Ahly U16 team won both of its final games (76-74 and 73-56), under the tournament system (2 points for a win, 1 for a loss). With the win in the decider Ittihad finished on 8 points and took the title, while Al Ahly finished second on 7.</p>
<h2>The game, quarter by quarter</h2>
<p>Al Ahly started strongly and led 24-16 after the first quarter, then kept control in the second to lead 44-35 at halftime. In the third quarter Ittihad cut the gap to three points (56-59) going into the last quarter. Ittihad took the fourth quarter 24-17 to win the game.</p>
'''+QT+'''
<p>The second and third quarter figures are worked out from the running scores reported after each period.</p>
<h2>A tense final quarter</h2>
<p>The fourth quarter saw the score level again and again, at 59-59, 64-64, 66-66 and 68-68. Ittihad's Malek Yasser was ejected in this quarter after picking up two technical fouls, but the game stayed tight to the end. With about a minute left Al Ahly led 76-74, but Ittihad scored the last 6 points of the game to win 80-76 and take the title.</p>
<h2>Anas Osama and Ittihad</h2>
<p>Ittihad are led this season by Anas Osama, an Egypt national team player who returned to the club after his spell with Tanzania's Dar City in the BAL. Ittihad went into the final without Mostafa Kijo, who is out with a calf muscle tear, so the title was a team effort. Osama scored 20 points (one three-pointer) with 11 rebounds and 6 assists in 36:29, for an efficiency rating of 27.</p>
<h2>Al Ahly: stars, and one rushed moment</h2><p>Al Ahly lost after a game in which their players performed at a high level and led for most of it, and Ehab Amin and Amr El-Gendy were among the stars of the match. Amin scored 20 points (two three-pointers) with 11 rebounds and 6 assists in 38:12, for an efficiency rating of 28. In the site's view, from watching live, rushing in the final seconds cost Al Ahly its chance to get back into the game. That is a note on one moment in a decisive game, and it takes nothing away from the players' performance in this game or across the season. The loss means Al Ahly missed out on a seventh straight title.</p>
<h2>Gezira take third place</h2>
<p>In the two third-place games, Gezira beat Smouha 67-52 and then 64-61 to take the bronze medal. Smouha finished fourth.</p>
<h2>A title missing since 2019</h2>
<p>The last time Ittihad Alexandria won the Murtabit League was in December 2019, beating Gezira in the final. Since then the title has gone to Al Ahly, including the December 2024 final, which Al Ahly won 83-80 over Ittihad, and last season's final, which Al Ahly won after Ittihad withdrew from the second leg. Al Ahly had beaten Ittihad in all four Murtabit finals between the two clubs before this season.</p>
<h2>Congratulations to Ittihad</h2>
<p>Congratulations to Ittihad Alexandria, its board, players, coaches and fans on this title, which brings Alexandria basketball back to the top. Alexandria is the capital of basketball, and the title is home again.</p>
<p class="src">Sources (in Arabic): '''+', '.join([A('https://www.cairo24.com/2538798','Cairo 24 (the decider and points)'),A('https://www.tahiamasr.com/1110375','Tahya Misr (fourth-quarter detail)'),A(UF,'FilGoal (live coverage)'),A(UY,'Yallakora'),A('https://www.btolat.com/news/416782','Btolat'),A(U7,'Youm7'),A('https://www.almasryalyoum.com/news/details/4425052','Al-Masry Al-Youm (ninth title)'),A('https://www.cairo24.com/2537945','Cairo 24 (preview)'),A('https://www.almasryalyoum.com/news/details/4422317','Al-Masry Al-Youm (second leg)'),A('https://www.filgoal.com/articles/542656','FilGoal (second leg)'),A('https://www.filgoal.com/articles/377487','FilGoal (Ittihad title, 2019)'),A('https://www.cairo24.com/2537621','Cairo 24 (Kijo absence)'),A('https://www.cairo24.com/2425130','Cairo 24 (Anas Osama)')])+'''. Egyptian Basketball Federation cards and the site's own coverage.</p></div>'''
head=re.sub(r'(property="og:image" content=")[^"]*',lambda m:m.group(1)+'https://egybasketball.com/img/news-ittihad-champions-2026.jpg',head)
head=re.sub(r"(<meta content=')[^']*(' property='og:image'/>)",lambda m:m.group(1)+'https://egybasketball.com/img/news-ittihad-champions-2026.jpg'+m.group(2),head)
out=(head+"<div class='post-body entry-content float-container'>"+body+shr+shell[j:]).replace('Captain Mohamed Ragab - Coach of the Month',T)
open(R+'/en/p/'+SL+'.html','w',encoding='utf8').write(out); print('en article ok')
