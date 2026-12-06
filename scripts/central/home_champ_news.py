# Home page: Murtabit champion article as the first box in the news grid (AR + EN). Idempotent via <!--CHN--> markers.
import sys,re,html,importlib.util
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sp=importlib.util.spec_from_file_location('nl','/tmp/central/news_links.py'); nl=importlib.util.module_from_spec(sp); sp.loader.exec_module(nl)
E=html.escape
def box2(lang):
    if lang=='ar':
        t='أنس أسامة وإيهاب أمين: مواجهة النجوم في نهائي دوري المرتبط بالأرقام'; d='كل منهما سجّل 20 نقطة في نهائي الدوري المرتبط. الأرقام الكاملة من بطاقة الاتحادية.'; sl='stars-anas-osama-ehab-amin-murtabit-final-2026'; u='https://egybasketball.com/p/news-'+sl+'.html'; href='p/news-'+sl+'.html'; dt='الاثنين 30 نوفمبر 2026'; lab='دوري المرتبط'
    else:
        t='Anas Osama vs Ehab Amin: The Murtabit Final Stars by the Numbers'; d='Each scored 20 points in the Murtabit League final. Full stats from the federation graphic.'; sl='en-news-stars-anas-osama-ehab-amin-murtabit-final-2026'; u='https://egybasketball.com/en/p/'+sl+'.html'; href='p/'+sl+'.html'; dt='Monday 30 November 2026'; lab='Murtabit League'
    return '<!--CHN--><div class="nw"><small>%s | %s</small><h3><a href="%s">%s</a></h3><p>%s</p>%s</div><!--/CHN-->'%(lab,dt,href,E(t),E(d),nl.share_row(u,t,lang))
def box3(lang):
    if lang=='ar':
        t='مدينة نصر يفوز في الإياب والزهور يلعب على المركز التاسع'; d='مدينة نصر 64–61 الزهور في إياب تحديد المراكز 9-12 للسيدات، والزهور يحسم المواجهة 7–5.'; sl='nasr-city-zohour-murtabit-women-9-12-2026'; u='https://egybasketball.com/p/news-'+sl+'.html'; href='p/news-'+sl+'.html'; dt='الاثنين 30 نوفمبر 2026'; lab='دوري المرتبط'
    else:
        t='Nasr City win the return game as Zohour advance to play for ninth'; d='Nasr City 64-61 Zohour in the 9th-12th place return leg; Zohour win the tie 7-5.'; sl='en-news-nasr-city-zohour-murtabit-women-9-12-2026'; u='https://egybasketball.com/en/p/'+sl+'.html'; href='p/'+sl+'.html'; dt='Monday 30 November 2026'; lab='Murtabit League'
    return '<!--CHN--><div class="nw"><small>%s | %s</small><h3><a href="%s">%s</a></h3><p>%s</p>%s</div><!--/CHN-->'%(lab,dt,href,E(t),E(d),nl.share_row(u,t,lang))
def box(lang):
    if lang=='ar':
        t='الاتحاد بطل الدوري المرتبط على حساب الأهلي'; d='الاتحاد السكندري يفوز 80-76 في المباراة الفاصلة ويتوج بلقب دوري المرتبط. مسار المباراة ربعاً بربع.'
        u='https://egybasketball.com/p/news-ittihad-alex-murtabit-champion-2026.html'; href='p/news-ittihad-alex-murtabit-champion-2026.html'; dt='الاثنين 30 نوفمبر 2026'; lab='دوري المرتبط'
    else:
        t='Ittihad Alexandria Beat Al Ahly to Win the Murtabit League'; d='Ittihad Alexandria won the deciding game 80-76 to take the Murtabit League title. Quarter-by-quarter report.'
        u='https://egybasketball.com/en/p/en-news-ittihad-alex-murtabit-champion-2026.html'; href='p/en-news-ittihad-alex-murtabit-champion-2026.html'; dt='Monday 30 November 2026'; lab='Murtabit League'
    return '<!--CHN--><div class="nw"><small>%s | %s</small><h3><a href="%s">%s</a></h3><p>%s</p>%s</div><!--/CHN-->'%(lab,dt,href,E(t),E(d),nl.share_row(u,t,lang))
for f,lang in (('index.html','ar'),('en/index.html','en')):
    p=R+'/'+f; s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--CHN-->.*?<!--/CHN-->','',s,flags=re.S)
    k='<div class="news">'; i=s.find(k)
    if i<0: print(f,'no anchor'); continue
    i+=len(k); s=s[:i]+box3(lang)+box2(lang)+box(lang)+s[i:]; open(p,'w',encoding='utf8').write(s); print(f,'ok')
