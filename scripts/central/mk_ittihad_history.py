import re, json, urllib.parse

SRC='/tmp/gm/p/basketball-history-egypt.html'
DST='/tmp/gm/p/ittihad-alexandria-basketball-history.html'
h=open(SRC,encoding='utf-8').read()

new_slug='ittihad-alexandria-basketball-history.html'
new_url='https://egybasketball.com/p/'+new_slug
old_url='https://egybasketball.com/p/basketball-history-egypt.html'
new_title_full='بطولات الاتحاد السكندري في كرة السلة: السجل الموثق | Egy Basketball'
new_title_og='بطولات الاتحاد السكندري في كرة السلة: السجل الموثق'
new_desc='سجل بطولات الاتحاد السكندري في كرة السلة الموثق من مصادر مستقلة: 14 دوري و13 كأس مصر و4 سوبر و7 ألقاب عربية ولقب أفريقي و9 دوري مرتبط، مع ما ينشره النادي عن سجلاته الخاصة.'

# canonical + og:url + absolute self links
h=h.replace('rel="canonical" href="'+old_url+'"','rel="canonical" href="'+new_url+'"')
h=h.replace('<meta property="og:url" content="'+old_url+'">','<meta property="og:url" content="'+new_url+'">')
# title
h=re.sub(r'<title>.*?</title>','<title>'+new_title_full+'</title>',h,count=1)
# og:title
h=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="'+new_title_og+'">',h,count=1)
# descriptions
h=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="'+new_desc+'">',h,count=1)
h=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+new_desc+'">',h,count=1)

# BlogPosting jsonld
blk=None
for mm in re.finditer(r"<script type='application/ld\+json'>([^<]*)</script>",h,re.S):
    if '"BlogPosting"' in mm.group(1):
        blk=mm; break
assert blk, 'blogposting jsonld not found'
d=json.loads(blk.group(1))
m=blk
d['headline']=new_title_full
d['description']=new_desc
d['datePublished']='2026-12-02'
d['dateModified']='2026-12-02'
if 'mainEntityOfPage' in d: d['mainEntityOfPage']={'@type':'WebPage','@id':new_url}
if 'url' in d: d['url']=new_url
h=h[:m.start(1)]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+h[m.end(1):]

# share links: rebuild all 4
enc_url=urllib.parse.quote(new_url,safe='')
enc_t=urllib.parse.quote(new_title_full,safe='')
h=re.sub(r'href="https://t\.me/share/url\?url=[^"]*"','href="https://t.me/share/url?url='+enc_url+'&amp;text='+enc_t+'"',h)
h=re.sub(r'href="https://twitter\.com/intent/tweet\?[^"]*"','href="https://twitter.com/intent/tweet?text='+enc_t+'&amp;url='+enc_url+'"',h)
h=re.sub(r'href="https://wa\.me/\?text=[^"]*"','href="https://wa.me/?text='+enc_t+'%0A'+enc_url+'"',h)
h=re.sub(r'href="https://www\.facebook\.com/sharer/sharer\.php\?u=[^"]*"','href="https://www.facebook.com/sharer/sharer.php?u='+enc_url+'"',h)

# content swap
a=h.find('<article class="learn">')
b=h.find('</article>',a)
assert a>0 and b>a
body='''<article class="learn">
<h1>بطولات الاتحاد السكندري في كرة السلة: السجل الموثق</h1>
<p class="lead">نادي الاتحاد السكندري من أعرق أندية كرة السلة في مصر والوطن العربي. ترصد هذه الصفحة ألقاب فريق الرجال وفق ما توثقه السجلات الرسمية والتغطية الصحفية المستقلة، مع تمييز واضح لما ينشره النادي عن سجلاته الخاصة. (آخر تحديث: ديسمبر 2026)</p>
<h2>الألقاب الموثقة من مصادر مستقلة</h2>
<table>
<tr><th>البطولة</th><th>عدد الألقاب</th><th>سنوات التتويج</th></tr>
<tr><td>الدوري المصري الممتاز</td><td>14</td><td>1979، 1982، 1983، 1984، 1986، 1987، 1990، 1992، 1995، 1999، 2009، 2010، 2020، 2024</td></tr>
<tr><td>كأس مصر</td><td>13</td><td>1976، 1978، 1982، 1983، 1984، 1986، 1989، 2010، 2012، 2020، 2021، 2024، 2025</td></tr>
<tr><td>كأس السوبر المصري</td><td>4</td><td>2020، 2021، 2022، 2024</td></tr>
<tr><td>البطولة العربية للأندية</td><td>7</td><td>1987، 1991، 1994، 1996، 2002، 2018، 2019</td></tr>
<tr><td>البطولة الأفريقية للأندية البطلة</td><td>1</td><td>1987</td></tr>
<tr><td>دوري المرتبط</td><td>9</td><td>2004، 2008، 2009، 2010، 2011، 2012، 2015، 2016، 2019</td></tr>
</table>
<p class="note">ملحوظة عن عد الألقاب: يعلن النادي 16 لقب دوري و15 كأس مصر، باحتساب مواسم مسجلة في سجل الاتحاد المصري «لم تُستكمل» (الدوري: 1984-1985 و1995-1996، والكأس: 1984-1985 و1986-1987). نعتمد في هذا السجل الألقاب المكتملة الموثقة من سجل الاتحاد والتغطية الصحفية فقط، ولهذا قد تختلف أرقامنا عن أرقام النادي.</p>
<h2>ألقاب أخرى حسب النادي</h2>
<p>ينشر النادي ضمن سجله ألقاباً في بطولات ودورات ودية ومحلية لا تتوفر لها تغطية مستقلة يمكن التحقق منها، وهي (حسب النادي):</p>
<ul>
<li>دورة منطقة الإسكندرية: 9 ألقاب</li>
<li>دورة الحريري الدولية: 6 ألقاب</li>
<li>دورة حلب الدولية: 3 ألقاب</li>
<li>بطولة دبي: لقب واحد</li>
<li>كأس أخبار اليوم: لقب واحد</li>
<li>بطولة مصر الدولية: لقب واحد</li>
<li>دورة الوحدة: لقب واحد</li>
<li>سوبر مصر - البحرين: لقب واحد</li>
</ul>
<p class="note">تنبيه: نسخة 2024 من كأس السوبر المصري أُقيمت في البحرين وفاز بها الاتحاد على حساب الأهلي، وهي محسوبة ضمن ألقاب السوبر الأربعة في الجدول أعلاه.</p>
<h2>المصادر</h2>
<ul>
<li>سجل أبطال الدوري المصري المنقول عن الموقع الرسمي للاتحاد المصري لكرة السلة (عبر صفحة دوري السوبر المصري لكرة السلة، ويكيبيديا)</li>
<li>قوائم أبطال كأس مصر وكأس السوبر المصري لكرة السلة (ويكيبيديا)</li>
<li>تغطيات التتويجات الصحفية: اليوم السابع (كأس مصر 2025)، في الجول وماسبيرو (كأس مصر 2024)، التلفزيون المصري (كأس مصر 2021)، المصري اليوم (الدوري 2024)</li>
</ul>
<h2>صفحات ذات صلة</h2>
<ul>
<li><a href="club-alex-ittihad.html">صفحة نادي الاتحاد (الإسكندرية): الفرق والنتائج والمباريات</a></li>
<li><a href="news-ittihad-alex-murtabit-champion-2026.html">تتويج الاتحاد بلقب دوري المرتبط 2026</a></li>
<li><a href="basketball-history-egypt.html">تاريخ كرة السلة في مصر وأفريقيا والعالم العربي</a></li>
</ul>
<p>وتابع <a href="matches.html">مباريات كرة السلة اليوم</a> و<a href="standings.html">جداول الترتيب</a> على موقعنا.</p>
</article>'''
h=h[:a]+body+h[b+len('</article>'):]

open(DST,'w',encoding='utf-8').write(h)
print('written',len(h))

# verify no leftover old refs in wrong places
h2=open(DST,encoding='utf-8').read()
print('old canonical remains:', old_url in h2.replace(new_url,''))
print('canonical ok:', 'rel="canonical" href="'+new_url+'"' in h2)
print('byline:', 'إعداد: الحسين محمود محمد' in h2)
print('h1:', '<h1>بطولات الاتحاد السكندري' in h2)
print('learn articles:', h2.count('<article class="learn">'))
