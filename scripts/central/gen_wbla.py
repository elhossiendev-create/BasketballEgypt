# -*- coding: utf-8 -*-
import sqlite3,sys,html,re
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')+'/'
E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory=sqlite3.Row
TID=115
GROUPS=[(g['id'],g['name_ar']) for g in db.execute("select g.id,g.name_ar from groups g join stages s on s.id=g.stage_id where s.tournament_id=? order by g.id",(TID,))]
LETTER={GROUPS[0][0]:'A',GROUPS[1][0]:'B',GROUPS[2][0]:'C'}
teams=[]
for gid,gn in GROUPS:
    for r in db.execute("""select t.id,t.name_ar,c.name_ar club,c.governorate country from group_teams gt join teams t on t.id=gt.team_id left join clubs c on c.id=t.club_id where gt.group_id=? order by t.name_ar""",(gid,)):
        teams.append(dict(id=r['id'],ar=r['name_ar'],club=r['club'] or r['name_ar'],country=r['country'] or '',gid=gid,letter=LETTER[gid]))
EN_NAME={'الأهلي':'Al Ahly SC','سي إن إس إس':'CNSS','إف بي إيه':'Friends Basketball Association (FBA)','بريفهارتس':'Bravehearts','فيروفياريو مابوتو':'Ferroviario de Maputo','فايربول':'FireBall','كيه بي إيه':'Kenya Ports Authority (KPA)','آر إي جي':'REG','إيه بي آر':'APR','بريميرو دي أجوستو':'Primeiro de Agosto','إف إيه بي':'FAP','إم إف إم كوينز':'MFM Queens'}
EN_COUNTRY={'مصر':'Egypt','الكونغو الديمقراطية':'DR Congo','كوت ديفوار':"Cote d'Ivoire",'مالاوي':'Malawi','موزمبيق':'Mozambique','غينيا':'Guinea','كينيا':'Kenya','رواندا':'Rwanda','أنغولا':'Angola','الكاميرون':'Cameroon','نيجيريا':'Nigeria'}

SCHED=db.execute("""select m.id,m.match_date,m.match_time,m.group_id,ta.name_ar a,tb.name_ar b from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.tournament_id=? and m.status='scheduled' order by m.match_date,m.match_time""",(TID,)).fetchall()
VEN=db.execute("select distinct v.name_ar from matches m join venues v on v.id=m.venue_id where m.tournament_id=?",(TID,)).fetchall()
VEN=VEN[0]['name_ar'] if VEN else ''
def ar_date(d):
    y,mo,dd=d.split('-'); return '%d ديسمبر %d'%(int(dd),int(y))
def en_date(d):
    y,mo,dd=d.split('-'); return '%d December %d'%(int(dd),int(y))
CSS='<style>.wb-h{background:#1B2A41;color:#fff;border-radius:14px;padding:18px 16px;margin:6px 0 14px}.wb-h h1{margin:0 0 6px;font-size:24px;line-height:1.35}.wb-h .sub{color:#FFF4E8;font-size:14px;opacity:.95}.wb-t{width:100%;border-collapse:collapse;font-size:14px}.wb-t th{background:#FFF4E8;color:#1B2A41;border:1px solid #f2d9bf;padding:6px}.wb-t td{border:1px solid #f2d9bf;padding:6px}.wb-g{display:flex;gap:10px;flex-wrap:wrap}.wb-g>div{flex:1 1 240px;border:1px solid #f2d9bf;border-radius:12px;padding:10px 12px;background:#FFF4E8}.wb-g h4{margin:0 0 6px;color:#1B2A41}.wb-note{background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px;color:#1B2A41;font-size:14px}a.wb-a{color:#E8590C;font-weight:700}</style>'
def team_slug(i): return 'wbla-team-%d.html'%i
tid_of={t['ar']:t['id'] for t in teams}
b=['<div dir="rtl" style="text-align:right">',CSS]
b.append('<div class="wb-h"><h1>بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)</h1><div class="sub">القاهرة، مصر · ١١ – ٢٠ ديسمبر ٢٠٢٦ · الأهلي المستضيف وحامل لقب 2025 · ١٢ فريق</div></div>')
b.append('<p>بطولة إفريقيا للأندية لكرة السلة للسيدات (WBLA) تقام في القاهرة من ١١ إلى ٢٠ ديسمبر ٢٠٢٦ بمشاركة ١٢ فريق: فريقان متأهلان تلقائياً (حامل اللقب والمستضيف) وعشرة فرق تأهلت من تصفيات المناطق. الأهلي المصري مستضيف البطولة وحامل لقب 2025.</p>')
b.append('<h3>الفرق المشاركة</h3><div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>الفريق</th><th>البلد</th><th>المجموعة</th></tr></thead><tbody>')
for i,tm in enumerate(sorted(teams,key=lambda x:(x['letter'],x['ar'])),1):
    b.append('<tr><td>%d</td><td><a class="wb-a" href="%s">%s</a></td><td>%s</td><td>%s</td></tr>'%(i,team_slug(tm['id']),E(tm['ar']),E(tm['country']),tm['letter']))
b.append('</tbody></table></div>')
b.append('<h3>المجموعات</h3><div class="wb-g">')
for gid,gn in GROUPS:
    b.append('<div><h4>%s (المجموعة %s)</h4><ul>'%(E(gn),LETTER[gid])+''.join('<li><a class="wb-a" href="%s">%s</a> — %s</li>'%(team_slug(t['id']),E(t['ar']),E(t['country'])) for t in teams if t['gid']==gid)+'</ul></div>')
b.append('</div>')
b.append('<h3>نظام البطولة</h3><ul><li>الفرق الـ١٢ موزعة على ثلاث مجموعات، كل مجموعة أربعة فرق.</li><li>كل مجموعة تُلعب بدوري من دور واحد (كل فريق يلعب مع الباقي مرة واحدة).</li><li>يتأهل الأول والثاني من كل مجموعة، وأفضل فريقين من أصحاب المركز الثالث حسب فارق النقاط، إلى ربع النهائي.</li><li>الفرق الأربعة الخارجة تلعب مباريات تصنيف لتحديد المراكز من التاسع إلى الثاني عشر.</li><li>الفائزون في ربع النهائي إلى نصف النهائي، والخاسرون يلعبون تصفية المراكز من الخامس إلى الثامن.</li><li>الفائزان في نصف النهائي يلعبان النهائي، والخاسران مباراة تحديد المركز الثالث.</li><li>ترتيب الفرق: فرق المركز الأول تُرتّب من ١ إلى ٣ حسب الانتصارات وفارق النقاط، وفرق المركز الثاني من ٤ إلى ٦، وأفضل فريقين من أصحاب المركز الثالث من ٧ إلى ٨.</li></ul>')
b.append('<h3>جدول المباريات</h3>')
b.append('<p><a class="wb-a" href="wbla-2026-matches.html">مباريات البطولة: المواعيد وكل مباراة في صفحة</a></p>')
if VEN: b.append('<p style="font-size:14px;color:#1B2A41">الملعب: %s · التوقيت: القاهرة</p>'%E(VEN))
b.append('<div class="tw"><table class="wb-t"><thead><tr><th>التاريخ</th><th>الوقت</th><th>المجموعة</th><th>المباراة</th></tr></thead><tbody>')
for m in SCHED:
    b.append('<tr><td>%s</td><td>%s</td><td>%s</td><td><a class="wb-a" href="wbla-match-%d.html">%s</a> × <a class="wb-a" href="%s">%s</a></td></tr>'%(ar_date(m['match_date']),m['match_time'],LETTER[m['group_id']],m['id'],E(m['a']),team_slug(tid_of[m['b']]),E(m['b'])))
b.append('</tbody></table></div>')
b.append('<div class="wb-note">دور المجموعات بس هو اللي منشور على فيبا لحد الآن. ربع النهائي ونصف النهائي والنهائي ومباريات الترتيب (١٧-٢٠ ديسمبر) لسه مش منشورة، ومش مكتوبة هنا.</div>')
b.append('<h3>جدول الترتيب</h3><div class="wb-note">جدول ترتيب المجموعات هيظهر بعد بداية المباريات ومراجعة نتايجها.</div>')
b.append('<p style="font-size:13px;color:#555">المصدر: صفحات فيبا الرسمية لبطولة WBLA 2026 (نظام البطولة وقائمة الفرق الـ١٢).</p></div>')
BODY_AR=''.join(b)
e=['<div dir="ltr" style="text-align:left">',CSS]
e.append('<div class="wb-h"><h1>FIBA Women\'s Basketball League Africa 2026 (WBLA)</h1><div class="sub">Cairo, Egypt · 11-20 December 2026 · Al Ahly SC host and 2025 champion · 12 teams</div></div>')
e.append('<p>The FIBA Women\'s Basketball League Africa 2026 is played in Cairo from 11 to 20 December 2026 with 12 clubs: two automatically qualified teams (the defending champion and the host) and ten teams from the zone qualifiers. Al Ahly SC of Egypt are the host club and the 2025 champions.</p>')
e.append('<h3>Teams</h3><div class="tw"><table class="wb-t"><thead><tr><th>#</th><th>Team</th><th>Country</th><th>Group</th></tr></thead><tbody>')
for i,tm in enumerate(sorted(teams,key=lambda x:(x['letter'],EN_NAME.get(x['ar'],x['ar']))),1):
    e.append('<tr><td>%d</td><td><a class="wb-a" href="%s">%s</a></td><td>%s</td><td>%s</td></tr>'%(i,team_slug(tm['id']),E(EN_NAME.get(tm['ar'],tm['ar'])),E(EN_COUNTRY.get(tm['country'],tm['country'])),tm['letter']))
e.append('</tbody></table></div>')
e.append('<h3>Groups</h3><div class="wb-g">')
for gid,gn in GROUPS:
    e.append('<div><h4>Group %s</h4><ul>'%LETTER[gid]+''.join('<li><a class="wb-a" href="%s">%s</a> - %s</li>'%(team_slug(t['id']),E(EN_NAME.get(t['ar'],t['ar'])),E(EN_COUNTRY.get(t['country'],t['country']))) for t in teams if t['gid']==gid)+'</ul></div>')
e.append('</div>')
e.append('<h3>Competition system</h3><ul><li>The twelve clubs are divided into three groups of four teams each.</li><li>Each group is played in a single round-robin format.</li><li>The teams ranked 1st and 2nd in each group and the two best 3rd-placed teams on point differential qualify for the quarter-finals.</li><li>The four eliminated teams play classification games for 9th-12th place.</li><li>The four quarter-final winners reach the semi-finals; the four losers play classification games for 5th-8th place.</li><li>The two semi-final winners play the final; the two losers play for 3rd place.</li><li>Ranking: group winners 1st-3rd by wins and point differential, second-placed teams 4th-6th, and the two best third-placed teams 7th-8th.</li></ul>')
e.append('<h3>Schedule</h3>')
e.append('<p><a class="wb-a" href="wbla-2026-matches.html">Tournament matches: full schedule and one page per game</a></p>')
if VEN: e.append('<p style="font-size:14px;color:#1B2A41">Venue: %s · Times are Cairo local</p>'%E(VEN))
e.append('<div class="tw"><table class="wb-t"><thead><tr><th>Date</th><th>Time</th><th>Group</th><th>Game</th></tr></thead><tbody>')
for m in SCHED:
    e.append('<tr><td>%s</td><td>%s</td><td>%s</td><td><a class="wb-a" href="wbla-match-%d.html">%s</a> vs <a class="wb-a" href="%s">%s</a></td></tr>'%(en_date(m['match_date']),m['match_time'],LETTER[m['group_id']],m['id'],E(EN_NAME.get(m['a'],m['a'])),team_slug(tid_of[m['b']]),E(EN_NAME.get(m['b'],m['b']))))
e.append('</tbody></table></div>')
e.append('<div class="wb-note">Only the group phase is published by FIBA so far. The quarter-finals, semi-finals, final and classification games (17-20 December) are not published and are not entered here.</div>')
e.append('<h3>Standings</h3><div class="wb-note">Group standings will appear once games are played and their results are verified.</div>')
e.append('<p style="font-size:13px;color:#555">Source: official FIBA WBLA 2026 pages (competition system and the 12-team line-up).</p></div>')
BODY_EN=''.join(e)
def shell(src,dst,body,title,desc,canon,en_href,ar_href):
    s=open(src,encoding='utf-8').read()
    a=s.find('<article'); a=s.find('>',a)+1
    z=s.find('</article>')
    out=s[:a]+body+s[z:]
    selfurl=re.search(r'<link data-seo="1" rel="canonical" href="([^"]+)"',s)
    selfurl=selfurl.group(1) if selfurl else None
    out=re.sub(r'<title>.*?</title>','<title>%s</title>'%E(title),out,count=1,flags=re.S)
    out=re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*',lambda m:m.group(1)+E(desc),out,count=1)
    out=re.sub(r'(<meta data-seo="1" property="og:title" content=")[^"]*',lambda m:m.group(1)+E(title),out,count=1)
    out=re.sub(r'(<meta name="twitter:title" content=")[^"]*',lambda m:m.group(1)+E(title),out,count=1)
    out=re.sub(r'(<meta name="twitter:description" content=")[^"]*',lambda m:m.group(1)+E(desc),out,count=1)
    out=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda m:m.group(1)+E(desc),out,count=1)
    if selfurl: out=out.replace(selfurl,canon)
    out=re.sub(r'(<link data-seo="1" rel="canonical" href=")[^"]*',lambda m:m.group(1)+canon,out,count=1)
    alt='<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'%(ar_href,en_href)
    out=out.replace('</head>',alt+'</head>',1)
    open(dst,'w',encoding='utf-8').write(out)
    return len(out)
print('ar',shell(R+'p/z-dk-u20-girls.html',R+'p/wbla-2026.html',BODY_AR,'بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) | Egy Basketball','بطولة إفريقيا للأندية لكرة السلة سيدات 2026 في القاهرة ١١-٢٠ ديسمبر: الفرق الـ١٢ والمجموعات ونظام البطولة.','https://egybasketball.com/p/wbla-2026.html','https://egybasketball.com/en/p/wbla-2026.html','https://egybasketball.com/p/wbla-2026.html'))
print('en',shell(R+'en/p/en-c-u20-girls.html',R+'en/p/wbla-2026.html',BODY_EN,"FIBA Women's Basketball League Africa 2026 (WBLA) | Egy Basketball",'WBLA 2026 in Cairo, 11-20 December: the 12 clubs, the groups and the competition system.','https://egybasketball.com/en/p/wbla-2026.html','https://egybasketball.com/en/p/wbla-2026.html','https://egybasketball.com/p/wbla-2026.html'))
from wbla_team_data import DATA
def facts_ar(tm,d):
    rows=[('الاسم الرسمي',d['en']),('الاسم العربي',tm['ar']),('المدينة',d['city_ar']),('البلد',d['country_ar'])]
    if d['founded']: rows.append(('سنة التأسيس',d['founded']))
    if d['owner_ar']: rows.append(('الجهة المالكة / التابعة',d['owner_ar']))
    if d['arena']: rows.append(('الملعب',d['arena']))
    if d['coach_ar']: rows.append(('المدير الفني',d['coach_ar']))
    if d['history_ar']: rows.append(('المشاركة في البطولة',d['history_ar']))
    rows.append(('المجموعة','المجموعة %s'%tm['letter']))
    return '<div class="tw"><table class="wb-t"><tbody>'+''.join('<tr><th style="text-align:right;width:34%%">%s</th><td>%s</td></tr>'%(E(k),E(v)) for k,v in rows)+'</tbody></table></div>'
def facts_en(tm,d):
    rows=[('Official name',d['en']),('Arabic name',tm['ar']),('City',d['city_en']),('Country',d['country_en'])]
    if d['founded']: rows.append(('Founded',d['founded']))
    if d['owner_en']: rows.append(('Owner / parent body',d['owner_en']))
    if d['arena']: rows.append(('Arena',d['arena']))
    if d['coach_en']: rows.append(('Head coach',d['coach_en']))
    if d['history_en']: rows.append(('WBLA record',d['history_en']))
    rows.append(('Group','Group %s'%tm['letter']))
    return '<div class="tw"><table class="wb-t"><tbody>'+''.join('<tr><th style="text-align:left;width:34%%">%s</th><td>%s</td></tr>'%(E(k),E(v)) for k,v in rows)+'</tbody></table></div>'
for tm in teams:
    sl=team_slug(tm['id']); d=DATA[tm['id']]
    ar=['<div dir="rtl" style="text-align:right">',CSS,'<div class="wb-h"><h1>%s</h1><div class="sub">%s · المجموعة %s · بطولة إفريقيا للأندية لكرة السلة سيدات 2026</div></div>'%(E(d['en']),E(d['country_ar']),tm['letter'])]
    ar.append(facts_ar(tm,d))
    ar.append('<h3>قائمة اللاعبات</h3><div class="wb-note">لم تُعلن بعد. فيبا مابتنشرش قوايم كاملة ولا أرقام قمصان ولا مراكز لكل اللاعبات.</div>')
    if d['players_ar']:
        ar.append('<h3>لاعبات بارزات حسب فيبا</h3><ul>'+''.join('<li>%s%s</li>'%(E(n),(' — '+E(r)) if r else '') for n,r in d['players_ar'])+'</ul>')
        ar.append('<p style="font-size:13px;color:#555">الأسماء والمراكز زي ما ذكرتها فيبا في مقال Meet the Team. من غير أرقام قمصان.</p>')
    else:
        ar.append('<h3>لاعبات بارزات حسب فيبا</h3><div class="wb-note">فيبا ماذكرتش أسماء لاعبات للفريق ده.</div>')
    if d['note_ar']: ar.append('<div class="wb-note">%s</div>'%E(d['note_ar']))
    ar.append('<p><a class="wb-a" href="wbla-2026.html">كل البطولة: الفرق والمجموعات وجدول المباريات</a></p></div>')
    shell(R+'p/z-dk-u20-girls.html',R+'p/'+sl,''.join(ar),'%s | بطولة إفريقيا للأندية لكرة السلة سيدات 2026 | Egy Basketball'%d['en'],'%s (%s) في بطولة إفريقيا للأندية لكرة السلة سيدات 2026 بالقاهرة: البيانات والمدرب واللاعبات البارزات.'%(d['en'],d['ar']),'https://egybasketball.com/p/'+sl,'https://egybasketball.com/en/p/'+sl,'https://egybasketball.com/p/'+sl)
    en2=['<div dir="ltr" style="text-align:left">',CSS,'<div class="wb-h"><h1>%s</h1><div class="sub">%s · Group %s · FIBA Women\'s Basketball League Africa 2026</div></div>'%(E(d['en']),E(d['country_en']),tm['letter'])]
    en2.append(facts_en(tm,d))
    en2.append('<h3>Roster</h3><div class="wb-note">Not announced yet. FIBA has not published full rosters, shirt numbers or full position lists.</div>')
    if d['players_en']:
        en2.append('<h3>Notable players named by FIBA</h3><ul>'+''.join('<li>%s%s</li>'%(E(n),(' - '+E(r)) if r else '') for n,r in d['players_en'])+'</ul>')
        en2.append('<p style="font-size:13px;color:#555">Names and positions as listed in FIBA\'s Meet the Team article. No shirt numbers.</p>')
    else:
        en2.append('<h3>Notable players named by FIBA</h3><div class="wb-note">FIBA did not name any players for this club.</div>')
    if d['note_en']: en2.append('<div class="wb-note">%s</div>'%E(d['note_en']))
    en2.append('<p><a class="wb-a" href="wbla-2026.html">Full tournament: teams, groups and schedule</a></p></div>')
    shell(R+'en/p/en-c-u20-girls.html',R+'en/p/'+sl,''.join(en2),'%s | WBLA 2026 | Egy Basketball'%d['en'],'%s at the FIBA Women\'s Basketball League Africa 2026 in Cairo: club facts, coach and notable players.'%d['en'],'https://egybasketball.com/en/p/'+sl,'https://egybasketball.com/en/p/'+sl,'https://egybasketball.com/p/'+sl)
print('team pages',len(teams)*2)
