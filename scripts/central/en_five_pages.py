# -*- coding: utf-8 -*-
# English pages for 5 Arabic pages the owner picked (2026-12-07):
#   rosters: Ahly / Zamalek / Ittihad ; competitions: Premier B men + women.
# Data comes from the Arabic pages themselves (real published tables) and from
# the DB name layer (names_en) for club/team English names. No invented rows.
import sqlite3,re,os,html,unicodedata
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld

ROOT='/tmp/gm'
DB='/tmp/central/multi_v3.db'
SHELL=os.path.join(ROOT,'en/p/en-premier-men.html')
BASE='https://egybasketball.com'

def clean(x):
    x=re.sub(r'[\u200e\u200f\u202a-\u202e\u2066-\u2069]','',x)
    return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',x)).strip()
POSMAP={'مركز 4 و5':'Positions 4-5','مركز 2 و3':'Positions 2-3','مركز 4':'Position 4','مركز 5':'Position 5',
 'مركز 1':'Position 1','صانع ألعاب (مركز 1)':'Point guard (1)','قائد الفريق الأول':'Team captain','مهاجم':'Forward',
 'لاعب':'Player','غير متاح':'n/a'}
def pos_en(x):
    x=x.strip()
    if x in POSMAP: return POSMAP[x]
    m=re.match(r'^مركز\s*([0-9]+)\s*و\s*([0-9]+)$',x)
    if m: return 'Positions %s-%s'%(m.group(1),m.group(2))
    return x
EXTRA={'بنها':'Benha','عصام':'Essam','أسام':'Essam','مصطفى':'Mostafa','شعبان':'Shaaban','السيد':'El-Sayed','عبدالعاطي':'Abdelaty','الزناتي':'El-Zanaty','بدوي':'Badawy','الشامي':'El-Shamy','جابر':'Gaber','سالم':'Salem','فرج':'Farag','الطيب':'El-Tayeb','حمدي':'Hamdy','صابر':'Saber','زكي':'Zaki','مرسي':'Morsy','السقا':'El-Sakka','علام':'Allam','النجار':'El-Naggar','شوقي':'Shawky','حجازي':'Hegazy','منير':'Mounir','عرفة':'Arafa','الليثي':'El-Leithy','درويش':'Darwish','الشربيني':'El-Sherbiny','القاضي':'El-Kady','سلامة':'Salama','عبدالحميد':'Abdelhamid','الشاذلي':'El-Shazly','عبدالعال':'Abdel-Aal','الحسيني':'El-Husseiny','مراد':'Morad','سمير':'Samir','فوزي':'Fawzy','بدر':'Badr','أنور':'Anwar','انور':'Anwar'}

# ---------- English name layer ----------
c=sqlite3.connect(DB).cursor()
ar2en={}
for ar,en in c.execute("""select t.name_ar,n.name_en from teams t join names_en n on n.kind='team' and n.id=t.id"""):
    if ar and en: ar2en.setdefault(ar.strip(),en)
for ar,en in c.execute("""select cl.name_ar,n.name_en from clubs cl join names_en n on n.kind='club' and n.id=cl.id"""):
    if ar and en: ar2en.setdefault(ar.strip(),en)

def team_en(ar):
    a=clean(ar).strip()
    if a in EXTRA: return EXTRA[a]
    if a in ar2en: return ar2en[a]
    a2=re.sub(r'^(نادي|فريق)\s+','',a)
    return ar2en.get(a2,a2)

# ---------- personal-name romanisation (Egyptian, common spellings) ----------
NMAP=dict(list({'x':'y'}.items())) or {'محمد':'Mohamed','أحمد':'Ahmed','احمد':'Ahmed','محمود':'Mahmoud','مصطفى':'Mostafa','مصطفي':'Mostafa',
'إبراهيم':'Ibrahim','ابراهيم':'Ibrahim','يوسف':'Youssef','يوسف ':'Youssef','عبدالله':'Abdullah','عبد الله':'Abdullah',
'عبدالرحمن':'Abdelrahman','عبد الرحمن':'Abdelrahman','عبدالعزيز':'Abdelaziz','عبد العزيز':'Abdelaziz',
'عبدالفتاح':'Abdelfattah','عمر':'Omar','عمرو':'Amr','علي':'Ali','على':'Ali','حسن':'Hassan','حسين':'Hussein',
'خالد':'Khaled','طارق':'Tarek','شريف':'Sherif','سامي':'Samy','سيف':'Seif','كريم':'Karim','هشام':'Hesham',
'أيمن':'Ayman','ايمن':'Ayman','إيهاب':'Ehab','ايهاب':'Ehab','أمين':'Amin','امين':'Amin','مؤمن':'Moamen',
'مومن':'Moamen','خيري':'Khairy','الجندي':'El-Gendy','سمير':'Samir','ياسر':'Yasser','وليد':'Walid',
'أشرف':'Ashraf','اشرف':'Ashraf','رمضان':'Ramadan','صلاح':'Salah','ماجد':'Maged','نادر':'Nader','أدهم':'Adham',
'زياد':'Ziad','مروان':'Marwan','أنس':'Anas','انس':'Anas','زياد':'Ziad','حمزة':'Hamza','حمزه':'Hamza',
'أدهم':'Adham','بيتر':'Peter','مينا':'Mina','جون':'John','ديفيد':'David','عادل':'Adel','عماد':'Emad',
'سيد':'Sayed','فتحي':'Fathy','رامي':'Ramy','شادي':'Shady','تامر':'Tamer','بلال':'Belal','مهدي':'Mahdi',
'منصور':'Mansour','صالح':'Saleh','عبده':'Abdo','سعيد':'Saeed','جمعة':'Gomaa','سليمان':'Soliman','عثمان':'Othman',
'إسماعيل':'Ismail','اسماعيل':'Ismail','الشحات':'El-Shaht','الشرقاوي':'El-Sharkawy','منصور':'Mansour',
'نبيل':'Nabil','جمال':'Gamal','كمال':'Kamal','هاني':'Hany','هشام':'Hesham','أمير':'Amir','امير':'Amir',
'أسامة':'Osama','اسامة':'Osama','إسلام':'Islam','اسلام':'Islam','محسن':'Mohsen','ناصر':'Nasser','سامح':'Sameh',
'رئيس':'Raies','إياد':'Eyad','زياد':'Ziad','عمران':'Omran','زيد':'Zaid','مالك':'Malek','مازن':'Mazen',
'طه':'Taha','ياسين':'Yassin','عوض':'Awad','عواد':'Awad','الشيمي':'El-Shimy','شعبان':'Shaaban','رمزي':'Ramzy'}
def person_en(ar):
    ar=re.sub(r'[\u064B-\u065F\u0640]','',ar).strip()
    out=[]
    for w in ar.split():
        w2=w.replace('أ','ا').replace('إ','ا').replace('آ','ا')
        if w in NMAP: out.append(NMAP[w])
        elif w2 in NMAP: out.append(NMAP[w2])
        else:
            m={'ا':'a','ب':'b','ت':'t','ث':'th','ج':'g','ح':'h','خ':'kh','د':'d','ذ':'z','ر':'r','ز':'z',
               'س':'s','ش':'sh','ص':'s','ض':'d','ط':'t','ظ':'z','ع':'a','غ':'gh','ف':'f','ق':'q','ك':'k',
               'ل':'l','م':'m','ن':'n','ه':'h','و':'o','ي':'i','ى':'a','ة':'a','ئ':'e','ؤ':'o','ء':''}
            s=''.join(m.get(ch,ch) for ch in w2)
            s=s.replace('aa','a').replace('ee','e').replace('ii','i').replace('oo','o')
            out.append(s.capitalize())
    return ' '.join(out)

# ---------- shell ----------
sh=clean_shell(open(SHELL,encoding='utf-8').read())
i=sh.find("<main")
head=sh[:i]
j=sh.find("</main>")
tail=sh[j+len("</main>"):]

def build(out_path,ar_path,title,desc,h1,intro_paras,sections,extra_ld=''):
    canon=BASE+'/'+out_path.lstrip('/')
    h=head
    h=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%html.escape(title),h,count=1)
    def setmeta(pat,val):
        nonlocal h
        if re.search(pat,h): h=re.sub(pat,lambda m:m.group(1)+html.escape(val,quote=True)+m.group(2),h,count=1)
    setmeta(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])([^"\']*)(["\'])','x') if False else None
    h=re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(desc,quote=True)+m.group(2),h,count=1)
    h=re.sub(r'(<link[^>]*rel=["\']canonical["\'][^>]*href=["\'])[^"\']*(["\'])',lambda m:m.group(1)+canon+'"',h,count=1)
    h=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):title["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(title,quote=True)+m.group(2),h)
    h=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+html.escape(desc,quote=True)+m.group(2),h)
    h=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):url["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+canon+m.group(2),h)
    h=re.sub(r'(<link[^>]*hreflang=["\']ar["\'][^>]*href=["\'])[^"\']*(["\'])',lambda m:m.group(1)+BASE+'/'+ar_path.lstrip('/')+m.group(2),h)
    h=re.sub(r'(<link[^>]*hreflang=["\']x-default["\'][^>]*href=["\'])[^"\']*(["\'])',lambda m:m.group(1)+BASE+'/'+ar_path.lstrip('/')+m.group(2),h)
    h=re.sub(r'(<link[^>]*hreflang=["\']en["\'][^>]*href=["\'])[^"\']*(["\'])',lambda m:m.group(1)+canon+m.group(2),h)
    body=["<main class='centered-bottom' id='main' role='main' tabindex='-1'>",
          "<h1 class='post-title entry-title'>%s</h1>"%html.escape(h1),
          "<div class='post-body entry-content float-container'><div class='nw'>"]
    body+=["<p>%s</p>"%html.escape(p) for p in intro_paras]
    body+=sections
    body.append("<p class='src'><a href='%s'>النسخة العربية</a> · Arabic version of this page</p>"%(BASE+ar_path))
    body.append("</div></div></main>")
    open(os.path.join(ROOT,out_path.lstrip('/')),'w',encoding='utf-8').write(h+'\n'.join(body)+tail)
    return out_path

def table(headers,rows):
    s=["<table class='sup'><thead><tr>"]+["<th>%s</th>"%html.escape(x) for x in headers]+["</tr></thead><tbody>"]
    for r in rows: s.append("<tr>"+''.join("<td>%s</td>"%html.escape(str(x)) for x in r)+"</tr>")
    s.append("</tbody></table>")
    return ''.join(s)

made=[]
# Verified professional numbers (same sources as the Arabic roster pages). Age as of 7 December 2026.
EN_STATS={
 'en/p/ahly-basketball-roster.html':[('Justin Wright-Foreman','29','183 cm',
   'Spanish Liga ACB 2025/2026 with Casademont Zaragoza: 11.6 points and 1.5 assists in 14 games',
   '4 NBA games with the Utah Jazz in 2019/2020','Unconfirmed report: Cairo24, 17 September 2026',
   [('https://acb.com/es/liga/jugadores/justin-wright-foreman-30005316','ACB'),
    ('https://www.basketball-reference.com/players/w/wrighju02.html','Basketball-Reference')])],
 'en/p/zamalek-basketball-roster.html':[('Pierre Jackson','35','178 cm',
   'Egyptian league 2025/2026 with Al Ittihad Alexandria: 17.6 points, 6.0 assists and 3.8 rebounds, 45.5% shooting',
   '8 NBA games with the Dallas Mavericks in 2016/2017','Unconfirmed report: btolat.com, 5 December 2026',
   [('https://basketplayer.com/players/pierre-jackson-1','BasketPlayer'),
    ('https://www.basketball-reference.com/players/j/jackspi01.html','Basketball-Reference')])],
 'en/p/ittihad-basketball-roster.html':[('Frank Mason III','32','180 cm',
   'French Betclic ELITE 2025/2026 with Limoges: 11.9 points and 4.4 assists in 25 games',
   '103 NBA games: Sacramento 90, Milwaukee 9, Orlando 4','',
   [('https://www.basketball-reference.com/players/m/masonfr01.html','Basketball-Reference'),
    ('https://www.basketball-reference.com/international/france-lnb-pro-a/2026_per_game.html','French league 2025/2026')])]}
# ---------- rosters ----------
ROST=[('p/ahly-basketball-roster.html','en/p/ahly-basketball-roster.html','Al Ahly basketball roster (men) 2026/2027',
       'Al Ahly men roster for 2026/2027 as published by the club from its pre-season camp in Serbia on 4 and 8 September 2026.'),
      ('p/zamalek-basketball-roster.html','en/p/zamalek-basketball-roster.html','Zamalek basketball roster (men) 2026/2027',
       'Zamalek men roster for 2026/2027 with every name the club has confirmed for the season.'),
      ('p/ittihad-basketball-roster.html','en/p/ittihad-basketball-roster.html','Al Ittihad Alexandria basketball roster (men) 2026/2027',
       'Al Ittihad of Alexandria men roster for 2026/2027 with every name the club has confirmed for the season.')]
for ar,en,title,desc in ROST:
    h=open(os.path.join(ROOT,ar),encoding='utf-8').read()
    t=re.search(r'<table.*?</table>',h,re.S)
    rows=re.findall(r'<tr[^>]*>(.*?)</tr>',t.group(0),re.S) if t else []
    data=[]
    for r in rows[1:]:
        tds=[clean(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]
        if len(tds)>=3 and tds[1]:
            pos=tds[2] if len(tds)>2 else ''
            pos=pos_en(pos)
            jr=tds[3] if len(tds)>3 else ''
            data.append((tds[0],person_en(tds[1]),'' if pos in ('غير متاح','') else pos,'' if jr in ('غير متاح','') else jr))
    h1=clean(re.findall(r'<h1[^>]*>(.*?)</h1>',h,re.S)[0])
    intro=["%d players are listed on this roster. Names are given in English as the club published them in Arabic; positions and jersey numbers are marked \"n/a\" where the club did not publish them."%len(data),
           "This is a pre-season/camp list, not necessarily the final registered squad."]
    sec=["<h2>Roster</h2>",table(['#','Player','Position','Jersey'],[(a,b,c or 'n/a',d or 'n/a') for a,b,c,d in data])]
    st=EN_STATS.get(en) or []
    if st:
        sec.append("<h2>Professional numbers</h2>")
        sec.append(table(['Player','Age','Height','Last season','NBA'],[(r[0]+(' ('+r[5]+')' if r[5] else ''),r[1],r[2],r[3],r[4]) for r in st]))
        links=[]
        for r in st:
            for u,lab in r[6]:
                a='<a href="%s" rel="noopener" target="_blank">%s</a>'%(u,html.escape(lab))
                if a not in links: links.append(a)
        sec.append("<p>Sources: "+' | '.join(links)+". Season figures as published by the source; ages as of 7 December 2026.</p>")
    made.append(build(en,ar,title,desc,title,intro,sec))

# ---------- competitions ----------
COMPS=[('p/c-premier-b-men.html','en/p/c-premier-b-men.html','Egyptian Premier League B (men) 2026/2027 standings',
        'Standings and results for the Egyptian basketball Premier League B, men, 2026/2027 season.'),
       ('p/c-premier-b-women.html','en/p/c-premier-b-women.html','Egyptian Premier League B (women) 2026/2027 standings',
        'Standings and results for the Egyptian basketball Premier League B, women, 2026/2027 season.')]
for ar,en,title,desc in COMPS:
    h=open(os.path.join(ROOT,ar),encoding='utf-8').read()
    tabs=re.findall(r'<table.*?</table>',h,re.S)
    h2s=[clean(x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>',h,re.S)]
    sec=[];teams=set()
    for k,t in enumerate(tabs):
        rows=re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S)
        out=[]
        for r in rows[1:]:
            tds=[clean(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]
            if len(tds)>=9:
                out.append((tds[0],team_en(tds[1]),tds[2],tds[3],tds[4],tds[5],tds[6],tds[7],tds[8]))
                teams.add(tds[1])
        label='Group %s'%('A' if k==0 else 'B')
        sec.append("<h2>%s standings</h2>"%label)
        sec.append(table(['#','Team','P','W','L','PF','PA','Diff','Pts'],out))
    intro=["Standings for the 2026/2027 Egyptian Premier League B, %s, with played, wins, losses, points for, points against, difference and points."%('men' if 'men' in en else 'women'),
           "%d teams appear across the two groups."%len(teams)]
    made.append(build(en,ar,title,desc,title,intro,sec))
print('\n'.join(made))
