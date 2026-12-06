# -*- coding: utf-8 -*-
"""University basketball hub /p/university-basketball.html (user request 4 Dec 2026). Documented results only, "بحسب" wording, never claims full coverage.
Every fact below was read from the cited source page on 4 Dec 2026. Add new verified rows to DATA sections, then rerun. Usage: uni_basketball.py ROOT"""
import sys,re,html,json,datetime
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sys.argv=[sys.argv[0],ROOT]
src=open('/tmp/central/news_pages.py',encoding='utf8').read()
exec(src[:src.index("items=c.execute")])
E=html.escape
U='https://egybasketball.com/p/university-basketball.html'
T='كرة السلة الجامعية في مصر 2026-2027: أولمبياد الجامعات والبطولات الداخلية'
D='نتائج موثقة من مصادرها لكرة السلة الجامعية في مصر هذا الموسم: أولمبياد الجامعات والمعاهد المصرية 54، دوري جامعة أسيوط وبطولتها 3×3 للطالبات، وبطولات جامعة بنها. التغطية غير مكتملة وتُحدَّث.'
SC='color:#E8590C;font-weight:700'
def S(u,t): return '<a href="%s" rel="noopener nofollow" style="%s">%s</a>'%(u,SC,t)
NOTE=lambda t:'<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">%s</p>'%t
def table(head,rows):
    th=''.join('<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">%s</th>'%h for h in head)
    tr=''.join('<tr>%s</tr>'%''.join('<td style="padding:6px;border-bottom:1px solid #eee">%s</td>'%c for c in r) for r in rows)
    return '<div style="overflow-x:auto"><table style="width:100%%;border-collapse:collapse"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(th,tr)
# Assiut 3x3 women, results published by Assiut University (aun.edu.eg node 35522, 2 Dec 2026): winner only, no scores
A3=[('29 نوفمبر','الحقوق','التربية'),('29 نوفمبر','علوم الرياضة','التجارة'),('29 نوفمبر','طب الأسنان','الآداب'),('29 نوفمبر','الطفولة المبكرة','الخدمة الاجتماعية'),
('30 نوفمبر','الطفولة المبكرة','طب الأسنان'),('30 نوفمبر','الخدمة الاجتماعية','الآداب'),('30 نوفمبر','الحقوق','التجارة'),('30 نوفمبر','علوم الرياضة','التربية'),
('1 ديسمبر','علوم الرياضة','الحقوق'),('1 ديسمبر','التجارة','التربية'),('1 ديسمبر','الطفولة المبكرة','الآداب'),('1 ديسمبر','طب الأسنان','الخدمة الاجتماعية')]
from collections import OrderedDict
tally=OrderedDict()
for _,w,l in A3:
    tally.setdefault(w,[0,0]);tally.setdefault(l,[0,0]);tally[w][0]+=1;tally[l][1]+=1
trows=sorted(tally.items(),key=lambda kv:(-kv[1][0],kv[1][1]))
s_ol='https://www.almasryalyoum.com/news/details/4414703'
s_hor='https://horus.edu.eg/hue_latest_news/horus-university-hosts-basketball-competitions-54th-egyptian-universities-olympics/'
s_msa='https://msa.edu.eg/msauniversity/ar/msa-womens-basketball-team-advances-to-the-next-rounds-of-the-egyptian-universities-championship/'
s_ben='https://fedu.bu.edu.eg/item/5675-2026-11-29-11-55-44'
s_soh='https://www.cairo24.com/2540960'
s_a3='https://aun.edu.eg/student/ar/node/35522'
s_al1='https://www.aun.edu.eg/student/ar/node/35381'
s_fa='http://b.aun.edu.eg/fine_arts/index.php/node/44078'
s_b3='https://fphe.bu.edu.eg/?start=8'
s_bi='https://bu.edu.eg/portal/index.php?act=79&kw=4853-Benha_university'
body=('<p>تجمع هذه الصفحة ما نُشر رسميًا من نتائج وأخبار كرة السلة في الجامعات المصرية للموسم 2026-2027. <b>التغطية غير مكتملة:</b> لا توجد قاعدة بيانات عامة تجمع كل مباريات الجامعات، وكثير مما نُشر أخبار تأهل دون نتيجة رقمية. نضيف هنا فقط ما أمكن التحقق منه من مصدره، بصيغة "بحسب"، ونحدّث الصفحة كلما ظهرت نتائج جديدة.</p>'
'<h2 id="map">خريطة المنافسات الجامعية</h2><ul>'
'<li><b>أولمبياد الجامعات والمعاهد المصرية (الدورة 54):</b> دوري الاتحاد الرياضي المصري للجامعات للعام 2026/2027 بمشاركة أكثر من 80 جامعة ومعهد.</li>'
'<li><b>بطولات داخلية للجامعات:</b> مثل دوري جامعة أسيوط للطلبة، وبطولة 3×3 للطالبات في أسيوط، وبطولة تنشيطية للطالبات في جامعة بنها.</li>'
'<li><b>لقاءات جامعية أخرى:</b> مثل أولمبياد الفتاة الجامعية (النسخة العاشرة) بالأقصر في نوفمبر 2026.</li></ul>'
'<h2 id="olympiad">أولمبياد الجامعات والمعاهد المصرية 54</h2>'
'<p>بحسب المصري اليوم (19 نوفمبر 2026)، تُقام منافسات الدور التمهيدي في تجمعات رياضية موزعة على الأقاليم السبعة، ومواعيد كرة السلة فيه: <b>الطلبة من 21 إلى 23 نوفمبر 2026</b>، و<b>الطالبات من 29 نوفمبر إلى 1 ديسمبر 2026</b>. ومن المقرر إقامة نهائيات الألعاب الجماعية خلال الفصل الدراسي الثاني. المصدر: '+S(s_ol,'المصري اليوم')+'.</p>'
'<h3>ما نُشر عن التأهل والنتائج</h3>'+table(['الجامعة','الفئة','ما نُشر','المصدر'],[
 ['جامعة بنها','طلبة، المستوى A','تأهل منتخب الجامعة إلى الدور قبل النهائي، بحسب موقع كلية التربية بجامعة بنها (26 نوفمبر). لم تُنشر نتائج المباريات.',S(s_ben,'جامعة بنها')],
 ['جامعة السلام','طلبة','تأهل منتخب الجامعة إلى الأدوار النهائية. شاركت ثلاث جامعات في التجمع الذي استضافته جامعة حورس (حورس والسلام والدلتا). لم تُنشر نتائج المباريات.',S(s_hor,'جامعة حورس')],
 ['جامعة حورس','طالبات','فازت على جامعة الدلتا وتأهلت إلى الأدوار النهائية. لم يُنشر الحساب.',S(s_hor,'جامعة حورس')],
 ['جامعة أكتوبر للعلوم الحديثة والآداب (MSA)','طالبات','فازت على جامعة المنصورة 49-24، ثم على الجامعة الألمانية بالقاهرة 39-37، وتأهلت إلى الأدوار التالية (1 ديسمبر).',S(s_msa,'جامعة MSA')],
 ['جامعة سوهاج','طالبات','فازت على جامعة قنا 44-30 وتأهلت إلى النهائي في دورة الشهيد الرفاعي الـ54 التي استضافتها جامعة قنا، بحسب كايرو 24 (4 ديسمبر). الهدف المعلن: الصعود إلى دوري المستوى الثاني.',S(s_soh,'كايرو 24')],
])+
'<h2 id="assiut">جامعة أسيوط</h2><h3>دوري الجامعة للطلبة</h3><p>بحسب قطاع شؤون التعليم والطلاب بجامعة أسيوط، استمرت فعاليات دوري الجامعة في كرة السلة للطلبة في 25 أكتوبر 2026، وفاز فريق كلية الفنون الجميلة على فريق كلية الهندسة ضمن مباريات الدوري (24 أكتوبر). الترتيب النهائي والنتائج الكاملة غير مؤكدين لدينا. المصادر: '+S(s_al1,'قطاع شؤون الطلاب')+'، '+S(s_fa,'كلية الفنون الجميلة')+'.</p>'
'<h3>بطولة كرة السلة 3×3 للطالبات</h3><p>بحسب جامعة أسيوط، تقام البطولة من 29 نوفمبر إلى 3 ديسمبر 2026 بالصالة المغطاة القديمة، بمشاركة ثماني كليات. المنشور حتى 1 ديسمبر 12 نتيجة (اسم الفائز فقط دون أرقام):</p>'+
table(['اليوم','الفائز','الخاسر'],[[d,'<b>%s</b>'%w,l] for d,w,l in A3])+
'<h4>سجل الفوز والخسارة من النتائج المنشورة (حتى 1 ديسمبر)</h4>'+table(['الكلية','فوز','خسارة'],[[k,v[0],v[1]] for k,v in trows])+
NOTE('هذا الجدول حساب من النتائج المنشورة فقط، وليس الترتيب الرسمي. لم نجد منشورًا لنتائج 2 و3 ديسمبر ولا الترتيب النهائي للبطولة.')+
'<p>المصدر: '+S(s_a3,'جامعة أسيوط، إدارة الأسر الطلابية (2 ديسمبر 2026)')+'.</p>'
'<h2 id="benha">جامعة بنها</h2><ul><li>بحسب موقع جامعة بنها (14 نوفمبر 2026)، حصلت كلية علوم الرياضة على المركز الأول في بطولة كرة السلة التنشيطية للطالبات بالجامعة. المصدر: '+S(s_bi,'جامعة بنها')+'.</li>'
'<li>بحسب موقع كلية علوم الرياضة بجامعة بنها، فاز فريق كرة السلة الثلاثية (طالبات) بالمركز الثاني في أولمبياد الفتاة الجامعية بالأقصر. المصدر: '+S(s_b3,'كلية علوم الرياضة ببنها')+'.</li></ul>'
'<h2 id="analysis">قراءة سريعة في المنشور</h2><ul>'
'<li>المنشور عن الأولمبياد أخبار تأهل في الأغلب، وأرقام النتائج متاحة لثلاث مباريات فقط (MSA وسوهاج). لا يمكن بناء ترتيب أو مقارنة بين الجامعات من هذه البيانات.</li>'
'<li>في بطولة 3×3 بأسيوط، كان فريقا علوم الرياضة والطفولة المبكرة الوحيدين اللذين فازا في كل مبارياتهما الثلاث المنشورة حتى 1 ديسمبر، ولم يلتقيا في النتائج المنشورة.</li>'
'<li>في مباراتي MSA، كان الفارق 25 نقطة في الأولى ونقطتان في الثانية، وهو ما يعكس تفاوتًا في مستوى المباريات داخل التجمع نفسه.</li>'
'<li>سوهاج فازت بفارق 14 نقطة على قنا في دور تأهل للنهائي.</li></ul>'
'<h2 id="missing">ما لم نتمكن من توثيقه بعد</h2><ul>'
'<li>كشف مباريات المستويين A وB كاملًا، ونتائج الطلبة والطالبات في الدور التمهيدي بالأرقام.</li>'
'<li>أرقام نتائج جامعتي بنها والسلام، وترتيب المجموعات، وأدوار النهائيات.</li>'
'<li>الترتيب النهائي لدوري جامعة أسيوط للطلبة ولبطولتها 3×3 للطالبات.</li>'
'<li>نتائج بقية الجامعات والمعاهد. إذا كان لديكم نتيجة موثقة، راسلونا عبر صفحة التواصل بالموقع.</li></ul>'
'<p>تابعوا أيضًا: '+'، '.join(['<a href="tournaments.html" style="%s">البطولات</a>'%SC,'<a href="news.html" style="%s">الأخبار</a>'%SC,'<a href="results.html" style="%s">النتائج</a>'%SC])+'.</p>'
'<p class="dt">إعداد: الحسين محمود محمد</p>')
page_body='<div class="nw"><p class="dt">تحديث 4 ديسمبر 2026</p>%s</div>'%body
today=datetime.date.today().isoformat()
kw='كرة السلة الجامعية, أولمبياد الجامعات والمعاهد المصرية 54, دوري الجامعات المصرية كرة السلة, جامعة أسيوط كرة السلة, جامعة بنها كرة السلة, كرة السلة 3x3 طالبات, الاتحاد الرياضي المصري للجامعات'
jl=json.dumps({"@context":"https://schema.org","@type":"WebPage","name":T,"description":D,"url":U,"inLanguage":"ar-EG","dateModified":today,"publisher":{"@type":"Organization","name":"Egy Basketball","url":"https://egybasketball.com/"}},ensure_ascii=False)
pg=mk('university-basketball.html',T,D,page_body,None,1200,630,kw,jl,'2026-12-04',None)
crumbs='<nav class="crumbs" aria-label="مسار التنقل"><a href="https://egybasketball.com/index.html">الرئيسية</a> ← <a href="https://egybasketball.com/p/tournaments.html">البطولات</a> ← <span>كرة السلة الجامعية</span></nav>'
pg=pg.replace("<h1 class='post-title entry-title'>",crumbs+"<h1 class='post-title entry-title'>",1)
pg=re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>','',pg).replace('<!--seo-custom-->','')
pg=re.sub(r"<meta[^>]*(?:property=['\"]og:(?:title|description|type|url|locale)['\"]|name=['\"]twitter:(?:title|description)['\"]|name=['\"]description['\"])[^>]*>",'',pg)
tag=('<!--seo-custom--><link data-seo="1" rel="canonical" href="%s"><meta data-seo="1" name="description" content="%s"><meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:description" content="%s"><meta data-seo="1" property="og:type" content="website"><meta data-seo="1" property="og:url" content="%s"><meta data-seo="1" property="og:locale" content="ar_EG"><meta data-seo="1" name="twitter:title" content="%s"><meta data-seo="1" name="twitter:description" content="%s">')%(U,E(D,True),E(T,True),E(D,True),U,E(T,True),E(D,True))
pg=pg.replace('</head>',tag+'</head>',1)
open(ROOT+'/p/university-basketball.html','w',encoding='utf8').write(pg); print('uni hub ok')
# homepage tile removed 4 Dec (user: menu only); menu link is added by menu_uni.py
ip=ROOT+'/index.html'
h=open(ip,encoding='utf8').read()
import re as _r
h2=_r.sub(r'<!--UNI--><div class="tl2"><a class="tn" href="p/university-basketball.html">[^<]*</a></div>','',h)
if h2!=h: open(ip,'w',encoding='utf8').write(h2);print('home tile removed')
