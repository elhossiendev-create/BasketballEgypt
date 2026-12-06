# -*- coding: utf-8 -*-
"""WBLA 2026 news: custom SEO head (user-approved plan 4 Dec 2026). Idempotent. Run LAST in daily.sh tail (after seo_m / news_pages).
Body, keywords and JSON-LD live in the DB news row 'wbla-2026-cairo-ahly-host'; this script sets title/description/og/canonical and the seo-custom marker. Usage: wbla_seo.py ROOT"""
import sys,re,html
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
P=R+'/p/news-wbla-2026-cairo-ahly-host.html'
U='https://egybasketball.com/p/news-wbla-2026-cairo-ahly-host.html'
T='بطولة إفريقيا لكرة السلة سيدات 2026.. 12 فريقًا في القاهرة'
D='تعرف على تفاصيل بطولة إفريقيا للأندية لكرة السلة سيدات 2026 في القاهرة من 11 إلى 20 ديسمبر، والفرق الـ12 المشاركة ونظام البطولة وموعد القرعة.'
OT='بطولة إفريقيا لكرة السلة سيدات 2026'
OD='القاهرة تستضيف 12 فريقًا في بطولة WBLA 2026'
TT='بطولة إفريقيا لكرة السلة سيدات 2026 في القاهرة.. تعرف على الفرق الـ12 وموعد القرعة'
TD='تستعد القاهرة لاستضافة بطولة إفريقيا للأندية لكرة السلة سيدات (WBLA 2026) خلال الفترة من 11 إلى 20 ديسمبر، بمشاركة 12 ناديًا من مختلف أنحاء القارة، بقيادة الأهلي المصري حامل اللقب. تعرف على الفرق المشاركة ونظام البطولة وموعد إجراء القرعة.'
IMG='https://egybasketball.com/img/wbla-2026-al-ahly-cairo-womens-basketball-og.jpg'
E=lambda x:html.escape(x,quote=True)
s=open(P,encoding='utf8').read()
s=re.sub(r'<meta data-seo="1"[^>]*>|<link data-seo="1"[^>]*>','',s)
s=s.replace('<!--seo-custom-->','')
s=re.sub(r'<title>.*?</title>','<title>%s | Egy Basketball</title>'%E(T),s,count=1,flags=re.S)
# drop template og/twitter title+description+type+locale tags (any quote style) so only ours remain
s=re.sub(r"<meta[^>]*(?:property=['\"]og:(?:title|description|type|url|locale)['\"]|name=['\"]twitter:(?:title|description)['\"]|name=['\"]description['\"])[^>]*>",'',s)
tag=('<!--seo-custom--><link data-seo="1" rel="canonical" href="%s"><meta data-seo="1" name="description" content="%s">'
     '<meta data-seo="1" property="og:title" content="%s"><meta data-seo="1" property="og:description" content="%s">'
     '<meta data-seo="1" property="og:type" content="article"><meta data-seo="1" property="og:url" content="%s"><meta data-seo="1" property="og:locale" content="ar_EG">'
     '<meta data-seo="1" property="og:image:alt" content="بطولة إفريقيا للأندية لكرة السلة سيدات 2026 والأهلي المصري المستضيف">'
     '<meta data-seo="1" name="twitter:title" content="%s"><meta data-seo="1" name="twitter:description" content="%s">'
     '<meta data-seo="1" property="article:published_time" content="2026-12-04T12:00:00+02:00"><meta data-seo="1" property="article:modified_time" content="2026-12-04T14:30:00+02:00">')%(U,E(D),E(OT),E(OD),U,E(TT),E(TD))
s=s.replace('</head>',tag+'</head>',1)
open(P,'w',encoding='utf8').write(s); print('wbla seo ok')
