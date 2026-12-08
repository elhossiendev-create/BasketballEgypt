# -*- coding: utf-8 -*-
"""WBLA 2026 central tournament page /p/wbla-2026.html (user approved 4 Dec 2026). Idempotent. Run at the END of daily.sh tail (after wbla_seo).
Empty sections say plainly they update after the 9 Dec draw; never promise a schedule. Latest news list = DB news rows whose keywords mention WBLA. Usage: wbla_hub.py ROOT
UPDATE PLAN: 9/12 groups, 10/12 full schedule, from 11/12 results+standings, after the final champion+runner-up. Edit SECTIONS below, then rerun."""
import sys,re,html,json,datetime
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sys.argv=[sys.argv[0],ROOT]
src=open('/tmp/central/news_pages.py',encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E=html.escape
U='https://egybasketball.com/p/wbla-2026.html'
IMG='wbla-2026-al-ahly-cairo-womens-basketball.jpg'; OG='wbla-2026-al-ahly-cairo-womens-basketball-og.jpg'
T='بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) في القاهرة'
D='الصفحة المركزية لبطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) في القاهرة من 11 إلى 20 ديسمبر: الفرق الـ12 والنظام والمجموعات والنتائج وآخر الأخبار. الأقسام الفارغة تُحدَّث بعد قرعة 8 ديسمبر.'
SC='color:#E8590C;font-weight:700'
A=lambda u,t:'<a href="%s" style="%s">%s</a>'%(u,SC,t)
EMPTY=lambda t:'<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">%s</p>'%t
teams=[('الأهلي','مصر'),('فاير بول','غينيا'),('رابطة الأصدقاء FBA','كوت ديفوار'),('MFM كوينز','نيجيريا'),('FAP','الكاميرون'),('CNSS','الكونغو الديمقراطية'),('APR','رواندا'),('REG','رواندا'),('فيروفيريو دي مابوتو','موزمبيق'),('بريميرو دي أجوستو','أنجولا'),('هيئة موانئ كينيا KPA','كينيا'),('بريف هارتس','مالاوي')]
tt='<table style="width:100%%;border-collapse:collapse"><thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الفريق</th><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">البلد</th></tr></thead><tbody>%s</tbody></table>'%''.join('<tr><td style="padding:6px;border-bottom:1px solid #eee">%s</td><td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>'%(('<a href="club-al-ahly-club.html" style="%s">%s</a>'%(SC,n)) if n=='الأهلي' else n,k) for n,k in teams)
GRP=c.execute("""select g.name_ar,t.name_ar,coalesce(cl.governorate,'') from groups g join stages st2 on st2.id=g.stage_id join tournaments tr on tr.id=st2.tournament_id join group_teams gt on gt.group_id=g.id join teams t on t.id=gt.team_id left join clubs cl on cl.id=t.club_id where tr.name_ar='بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA)' order by g.ordinal,gt.rowid""").fetchall()
if GRP:
    gtb='<table style="width:100%%;border-collapse:collapse"><thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">المجموعة</th><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الفريق</th><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">البلد</th></tr></thead><tbody>%s</tbody></table>'%''.join('<tr><td style="padding:6px;border-bottom:1px solid #eee">%s</td><td style="padding:6px;border-bottom:1px solid #eee">%s</td><td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>'%(E(g),E(n),E(k)) for g,n,k in GRP)
    gsec=gtb+'<p class="src" style="font-size:.85em;color:#555">نتائج قرعة 8 ديسمبر 2026 في أبيدجان، بحسب كورة بلس و3alTrack (منشورة في 8 ديسمبر 2026). التوزيع مطابق لما نشرته مصادر أفريقية عن فيروفيارو وCNSS.</p>'
else:
    gsec=EMPTY('لم تُعلن المجموعات بعد.')
news=c.execute("select slug,title_ar,published_on from news where status='published' and (keywords like '%WBLA%') order by published_on desc,rowid desc").fetchall()
nl_='<ul>%s</ul>'%''.join('<li><a href="news-%s.html" style="%s">%s</a><br><small>%s</small></li>'%(s,SC,E(t),p) for s,t,p in news)
body=('<p class="cap" style="font-size:.9em;color:#555;margin:4px 0 12px">الأهلي يستضيف بطولة إفريقيا للأندية لكرة السلة سيدات 2026 بمشاركة 12 فريقًا (بطاقة تصميم من الموقع)</p>'
'<p>تستضيف القاهرة بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) من 11 إلى 20 ديسمبر 2026، بحسب كورة بلس. الأهلي هو المستضيف وحامل اللقب. هذه الصفحة تجمع كل ما يخص البطولة على الموقع، وتُحدَّث بعد قرعة 8 ديسمبر ثم مع انطلاق المباريات. الخبر الأساسي: '+A('news-wbla-2026-cairo-ahly-host.html','القاهرة تستضيف بطولة إفريقيا للأندية لكرة السلة سيدات 2026')+'.</p>'
'<h2>ملخص البطولة</h2><ul><li>الموعد: من 11 إلى 20 ديسمبر 2026 (كورة بلس).</li><li>المكان: صالة الأهلي بالجزيرة، القاهرة (كورة بلس).</li><li>المستضيف وحامل اللقب: الأهلي. كان سبورتنج قد اختير للاستضافة في أبريل ثم اعتذر في سبتمبر لأسباب مادية.</li><li>القرعة: 8 ديسمبر في أبيدجان، وأُجريت قبل موعدها المعلن بيوم.</li></ul>'
'<h2>الفرق الـ12 المشاركة في WBLA 2026</h2>'+tt+
'<h2>نظام البطولة</h2><p>بحسب فيبا: 3 مجموعات من 4 فرق، وكل مجموعة دوري من دور واحد. يتأهل أول وثاني كل مجموعة وأفضل فريقين من أصحاب المركز الثالث إلى ربع النهائي، ثم نصف النهائي والنهائي، مع مباريات لتحديد المراكز من الثالث إلى الثاني عشر.</p>'
'<h2>المجموعات</h2>'+gsec+
'<h2>جدول المباريات</h2>'+EMPTY('لم يُنشر جدول المباريات بعد، وصفحة فيبا الرسمية تذكر أن المباريات لم تُحدد. نضيف الجدول هنا فور إعلانه رسميًا، ولا نعد بموعد قبل ذلك.')+
'<h2>النتائج والترتيب</h2>'+EMPTY('لا توجد نتائج بعد. تبدأ المباريات في 11 ديسمبر، ويُضاف هنا كل نتيجة موثقة وترتيب المجموعات بعد انطلاقها.')+
'<h2>آخر أخبار البطولة</h2>'+nl_+
'<h2>روابط سريعة</h2><p>'+'، '.join([A('news.html','الأخبار'),A('clubs.html','الأندية المصرية'),A('matches.html','المباريات القادمة'),A('results.html','النتائج'),A('tournaments.html','البطولات'),A('results.html#d-murtabit-women','كرة السلة للسيدات'),A('club-al-ahly-club.html','النادي الأهلي')])+'.</p>'
'<p class="dt">إعداد: الحسين محمود محمد</p><p class="src">المصادر: <a href="https://koraplus.com/article/139752/" rel="noopener nofollow">كورة بلس</a>، <a href="https://koraplus.com/article/140347" rel="noopener nofollow">قرعة البطولة (كورة بلس، 8 ديسمبر)</a>، <a href="https://3altrack.com/news/1787047127118" rel="noopener nofollow">مجموعات البطولة (3alTrack، 8 ديسمبر)</a>، <a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/competition-system" rel="noopener nofollow">نظام المنافسة (فيبا)</a>، <a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-qualifiers-2026/news/2026-wbla-lineup-complete" rel="noopener nofollow">اكتمال الفرق المشاركة (فيبا)</a>، <a href="https://sportnewsafrica.com/en/alerts/wbla-12-team-field-complete-draw-set-for-december-9/" rel="noopener nofollow">Sport News Africa</a>، <a href="https://www.gnbsports.africa/kpa-land-wbla-wild-card-eye-podium/" rel="noopener nofollow">GNB Sports Africa</a>.</p>')
imgh='<img src="../img/%s" width="1200" height="675" alt="بطولة إفريقيا للأندية لكرة السلة سيدات 2026 والأهلي المصري المستضيف">'%IMG
page_body='<div class="nw">%s%s</div>'%(imgh,body)
today=datetime.date.today().isoformat()
kw="بطولة إفريقيا للأندية لكرة السلة سيدات 2026, WBLA 2026, Women's Basketball League Africa 2026, FIBA WBLA 2026, الأهلي كرة سلة سيدات, الفرق المشاركة, قرعة البطولة, WBLA Cairo 2026, African Women's Club Championship"
jl=json.dumps([{"@context":"https://schema.org","@type":"WebPage","name":T,"description":D,"url":U,"inLanguage":"ar-EG","dateModified":today,"publisher":{"@type":"Organization","name":"Egy Basketball","url":"https://egybasketball.com/"},"about":{"@id":U+"#event"}},
{"@context":"https://schema.org","@type":"SportsEvent","@id":U+"#event","name":"بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026)","alternateName":"Women's Basketball League Africa 2026","sport":"Basketball","startDate":"2026-12-11","endDate":"2026-12-20","eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","location":{"@type":"Place","name":"صالة الأهلي بالجزيرة","address":{"@type":"PostalAddress","addressLocality":"القاهرة","addressCountry":"EG"}},"description":D}],ensure_ascii=False)
pg=mk('wbla-2026.html',T,D,page_body,IMG,1200,675,kw,jl,'2026-12-04',OG)
crumbs='<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← <a href="https://egybasketball.com/p/tournaments.html">البطولات</a> ← <span>WBLA 2026</span></nav>'
pg=pg.replace("<h1 class='post-title entry-title'>",crumbs+"<h1 class='post-title entry-title'>",1)
pg=re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>','',pg).replace('<!--seo-custom-->','')
pg=re.sub(r"<meta[^>]*(?:property=['\"]og:(?:title|description|type|url|locale)['\"]|name=['\"]twitter:(?:title|description)['\"]|name=['\"]description['\"])[^>]*>",'',pg)
tag=('<!--seo-custom--><link data-seo="1" rel="canonical" href="%s"><meta data-seo="1" name="description" content="%s">'
 '<meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:description" content="%s"><meta data-seo="1" property="og:type" content="website"><meta data-seo="1" property="og:url" content="%s"><meta data-seo="1" property="og:locale" content="ar_EG">'
 '<meta data-seo="1" name="twitter:title" content="%s"><meta data-seo="1" name="twitter:description" content="%s">')%(U,E(D,True),E('بطولة إفريقيا للأندية لكرة السلة سيدات 2026',True),E('القاهرة تستضيف 12 فريقًا في بطولة WBLA 2026',True),U,E('بطولة إفريقيا لكرة السلة سيدات 2026 في القاهرة',True),E(D,True))
pg=pg.replace('</head>',tag+'</head>',1)
open(ROOT+'/p/wbla-2026.html','w',encoding='utf8').write(pg); print('wbla hub ok',len(news),'news')
