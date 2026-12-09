# -*- coding: utf-8 -*-
"""FIBA 3x3 Africa Cup 2026 central page /p/africa-cup-3x3-2026.html (Antananarivo, Dec 3-6).
Idempotent. UPDATE PLAN: after each Egypt game day, add results; after Dec 6, final placement. Usage: africa3x3_hub.py ROOT"""
import sys,re,html,json,datetime
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sys.argv=[sys.argv[0],ROOT]
src=open('/tmp/central/news_pages.py',encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E=html.escape
U='https://egybasketball.com/p/africa-cup-3x3-2026.html'
T='كأس إفريقيا لكرة السلة 3×3 2026 في مدغشقر: كل ما يخص مشاركة مصر'
D='الصفحة المركزية لكأس إفريقيا لكرة السلة 3×3 2026 في أنتاناناريفو من 3 إلى 6 ديسمبر: نظام البطولة والمجموعات وجدول مباراتي منتخبي مصر يوم 5 ديسمبر بتوقيت القاهرة والقنوات الناقلة وتاريخ مصر في البطولة.'
SC='color:#E8590C;font-weight:700'
A=lambda u,t:'<a href="%s" style="%s">%s</a>'%(u,SC,t)
EMPTY=lambda t:'<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">%s</p>'%t
def tb(rows):
    return '<table style="border-collapse:collapse;width:100%"><tbody>'+''.join('<tr><td style="padding:6px;border-bottom:1px solid #eee;text-align:right">'+a+'</td><td style="padding:6px;border-bottom:1px solid #eee;text-align:right">'+b+'</td></tr>' for a,b in rows)+'</tbody></table>'
news=c.execute("select slug,title_ar,published_on from news where status='published' and (keywords like '%3x3%إفريقيا%' or keywords like '%3×3%أفريقيا%' or keywords like '%Africa Cup%') order by published_on desc,rowid desc").fetchall()
nl_='<ul>%s</ul>'%''.join('<li><a href="news-%s.html" style="%s">%s</a><br><small>%s</small></li>'%(s,SC,E(t),p) for s,t,p in news) if news else EMPTY('لا توجد أخبار مرتبطة بعد.')
body=(
'<p>تقام كأس إفريقيا لكرة السلة 3×3 2026 في قصر الرياضة والثقافة (Palais des Sports et de la Culture) بالعاصمة المدغشقرية أنتاناناريفو، من 3 إلى 6 ديسمبر 2026، بمشاركة 12 منتخبا في كل من مسابقتي الرجال والسيدات، بحسب FIBA. مدغشقر هي حاملة اللقب في المسابقتين (نسخة 2025). هذه الصفحة تجمع كل ما يخص مشاركة منتخبي مصر، وتُحدَّث مع كل نتيجة موثقة.</p>'
'<h2>ملخص البطولة</h2><ul>'
'<li>الموعد: 3 ديسمبر التصفيات المؤهلة، 4 و5 ديسمبر مباريات المجموعات، 6 ديسمبر الأدوار الإقصائية والنهائيات (FIBA).</li>'
'<li>المكان: قصر الرياضة والثقافة، أنتاناناريفو، مدغشقر (FIBA).</li>'
'<li>النظام: 12 منتخبا في 4 مجموعات من 3 فرق، يلعب كل منتخب مباراتين في مجموعته، ويتأهل أول وثاني كل مجموعة إلى ربع النهائي، ثم نصف النهائي والنهائي ومباراة البرونزية (FIBA).</li>'
'<li>المكافأة: بحسب AfricaSoccer، يتأهل بطل البطولة إلى نهائيات كأس العالم 2027 في سنغافورة.</li>'
'<li>البث: On Time Sports داخل مصر، وقناة FIBA 3x3 على يوتيوب عالميا مع احتمال قيود جغرافية، وFanzone TV في إفريقيا وTVM في مدغشقر (FIBA).</li></ul>'
'<h2>مباراتا منتخبي مصر يوم السبت 5 ديسمبر</h2>'
'<p>المواعيد التالية بتوقيت القاهرة كما ذكرت Sport News Africa صراحة، وهي نفس المواعيد الظاهرة في إعلان الاتحاد المصري لكرة السلة (مدغشقر تسبق القاهرة بساعة واحدة).</p>'
+ tb([('السيدات - المجموعة الرابعة','مصر × كينيا - 12:05 ظهرا'),('الرجال - المجموعة الرابعة','مصر × أوغندا - 1:05 ظهرا'),('الرجال - المجموعة الرابعة','مصر × مالي - 3:15 عصرا'),('السيدات - المجموعة الرابعة','مصر × أنجولا - 4:25 عصرا')]) +
'<p>مالي أكملت المجموعة الرابعة للرجال بعد فوزها بكل مبارياتها في التصفيات يوم 3 ديسمبر (FIBA). وفي السيدات، ذكرت FIBA يوم 4 ديسمبر أن المقعد الأخير يُحسم بين جنوب السودان وأنجولا، بينما يظهر إعلان الاتحاد المصري أنجولا منافسا لمصر، أي أن أنجولا حسمت المقعد بحسب الإعلان، ونؤكد النتيجة من FIBA فور نشرها <b style="color:#E8590C">[قيد التحقق]</b>.</p>'
'<h2>المجموعات الكاملة (FIBA)</h2>'
'<p><b>الرجال:</b> الأولى: الجزائر وجزر القمر وسيشل. الثانية: بنين ومدغشقر وزامبيا. الثالثة: كينيا ونيجيريا وتونس. الرابعة: مصر وأوغندا ومالي.</p>'
'<p><b>السيدات:</b> الأولى: بنين وتونس والمغرب. الثانية: أوغندا وجزر القمر ومالي. الثالثة: الجزائر ومدغشقر وتوغو. الرابعة: كينيا ومصر وأنجولا (بحسب إعلان الاتحاد المصري).</p>'
'<h2>قائمتا مصر</h2>'
'<p>أعلن الاتحاد المصري لكرة السلة قائمتي الرجال والسيدات في إعلان رسمي. نلتزم بعدم نشر اسم أي لاعب أو لاعبة قبل التحقق من بيانات السن من مصدر موثق، لذلك ننشر حاليا الأسماء المؤكدة فقط ونضيف الباقي فور اكتمال التحقق:</p><ul>'
'<li>ميدو طه (رجال): ذكرته FIBA ضمن أبرز لاعبي البطولة، وهو قائد تتويج مصر بلقب 2019 وأفضل لاعب في تلك النسخة.</li>'
'<li>هالة الشعراوي (سيدات): بطاقة FIBA الرسمية تسجل ميلادها في 18 يناير 1993 وطولها 184 سم، ولعبت مع منتخب السيدات في أمم إفريقيا 2017 و2019 و2021 و2025.</li></ul>'
'<p>بحسب إعلان الاتحاد تضم كل قائمة خمسة أسماء (قائد و4 لاعبين). ملاحظة توثيق: تقرير AfricaSoccer ذكر قائمة الرجال بشكل مختلف (عدّ محمد سمير مديرا للفريق وأدرج يوسف رفعت ضمن اللاعبين)، بينما يظهر إعلان الاتحاد المصري محمد سمير قائدا داخل القائمة؛ اعتمدنا إعلان الاتحاد كمصدر أول <b style="color:#E8590C">[قيد التحقق]</b>.</p>'
'<h2>ترتيب مصر عالميا وقاريا</h2>'
'<p>بحسب AfricaSoccer: سيدات مصر في المركز الأول إفريقيا و19 عالميا بعد صعود 7 مراكز عن 2025، ورجال مصر ثالث إفريقيا و36 عالميا بعد صعود 11 مركزا.</p>'
'<h2>تاريخ مصر في البطولة</h2>'
'<p>بحسب FIBA، منتخب الرجال بطل النسخة مرتين (منها 2019 بقيادة ميدو طه صاحب جائزة أفضل لاعب)، ومنتخب السيدات بطل مرتين أيضا. وتشير سجلات البطولة إلى ذهبية الرجال 2019 و2023 وذهبية السيدات 2019 و2022 <b style="color:#E8590C">[قيد التحقق سنة بسنة]</b>.</p>'
'<h2>النتائج</h2>'+EMPTY('لا توجد نتائج لمصر بعد. تُضاف نتائج مباريات 5 ديسمبر فور تأكيدها من FIBA.')+
'<h2>آخر الأخبار</h2>'+nl_+
'<h2>روابط سريعة</h2><p>'+'، '.join([A('news.html','الأخبار'),A('matches.html','المباريات'),A('tournaments.html','البطولات')])+'.</p>'
'<p class="dt">إعداد: الحسين محمود محمد</p><p class="src">المصادر: <a href="https://www.fiba.basketball/en/news/pools-confirmed-for-fiba-3x3-africa-cup-2026" rel="noopener nofollow">FIBA: المجموعات</a>، <a href="https://www.fiba.basketball/en/news/all-you-need-to-know-before-fiba-3x3-africa-cup-2026" rel="noopener nofollow">FIBA: كل ما تحتاج معرفته</a>، <a href="https://www.fiba.basketball/en/news/mali-sweep-qualifying-draw-on-day-1-of-fiba-3x3-africa-cup-2026" rel="noopener nofollow">FIBA: اليوم الأول</a>، <a href="https://www.fiba.basketball/en/news/where-to-watch-the-fiba-3x3-africa-cup-2026" rel="noopener nofollow">FIBA: القنوات الناقلة</a>، <a href="https://sportnewsafrica.com/en/alerts/egypts-33-teams-face-four-group-games-on-5-december/" rel="noopener nofollow">Sport News Africa: مواعيد مصر بتوقيت القاهرة</a>، <a href="https://africasoccer.com/egypt-name-mens-and-womens-squads-for-3x3-africa-cup/" rel="noopener nofollow">AfricaSoccer: القائمتان والترتيب</a>، إعلان الاتحاد المصري لكرة السلة.</p>')
page_body='<div class="nw">%s</div>'%body
today=datetime.date.today().isoformat()
kw='كأس إفريقيا 3x3 2026, FIBA 3x3 Africa Cup 2026, منتخب مصر 3x3, مباريات مصر 3x3 اليوم, كأس إفريقيا كرة السلة 3×3 مدغشقر, أنتاناناريفو, ميدو طه, هالة الشعراوي, On Time Sports'
jl=json.dumps([{"@context":"https://schema.org","@type":"WebPage","name":T,"description":D,"url":U,"inLanguage":"ar-EG","dateModified":today,"publisher":{"@type":"Organization","name":"Egy Basketball","url":"https://egybasketball.com/"},"about":{"@id":U+"#event"}},
{"@context":"https://schema.org","@type":"SportsEvent","@id":U+"#event","name":"FIBA 3x3 Africa Cup 2026","sport":"Basketball","startDate":"2026-12-03","endDate":"2026-12-06","eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","location":{"@type":"Place","name":"Palais des Sports et de la Culture","address":{"@type":"PostalAddress","addressLocality":"Antananarivo","addressCountry":"MG"}},"description":D}],ensure_ascii=False)
pg=mk('africa-cup-3x3-2026.html',T,D,page_body,None,1200,630,kw,jl,'2026-12-04',None)
crumbs='<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← <a href="https://egybasketball.com/p/tournaments.html">البطولات</a> ← <span>كأس إفريقيا 3×3 2026</span></nav>'
pg=pg.replace("<h1 class='post-title entry-title'>",crumbs+"<h1 class='post-title entry-title'>",1)
open(ROOT+'/p/africa-cup-3x3-2026.html','w',encoding='utf8').write(pg); print('africa3x3 hub ok')
