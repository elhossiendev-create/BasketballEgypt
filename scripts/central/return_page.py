# -*- coding: utf-8 -*-
"""Builds p/return-to-basket.html ("ارجع للباسكت"): adult play-again registration (request_type=play) -> worker /api/academy/submit. Derived from the generated academy page. Usage: return_page.py ROOT"""
import sys,re
R=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/')
t=open(R+'/p/academy-back-to-basket.html',encoding='utf8').read()
OLD='العودة للسلة: أكاديمية كرة سلة خاصة في القاهرة'; NEW='ارجع للباسكت: سجّل وارجع العب كرة سلة'
t=t.replace(OLD,NEW).replace('academy-back-to-basket.html','return-to-basket.html')
DESC='سجّل لو عندك 18 سنة أو أكتر وعايز تلعب كرة سلة تاني، بتختار منطقتك ومواعيدك، ومع زيادة العدد في كل منطقة بنعمل مجموعة واتساب ونتواصل معاك.'
t=re.sub(r'(content=")أكاديمية كرة سلة خاصة[^"]*',lambda m:m.group(1)+DESC,t)
t=re.sub(r'("description": ")أكاديمية كرة سلة خاصة[^"]*',lambda m:m.group(1)+DESC,t)
t=t.replace('<p>أكاديمية خاصة للكبار 18 سنة فأكتر، في القاهرة</p>','<p>للكبار 18 سنة فأكتر، في القاهرة</p>')
i=t.index('<div class="vn">'); j=t.index('<div class="warn">')
intro='''<div class="vn">
<p>كنت بتلعب كرة سلة وبعدت؟ أو نفسك تبدأ؟ سجّل بياناتك وارجع الملعب مع ناس زيك.</p>
<div class="card"><h3>إزاي بتشتغل</h3>
<div>• بتسجّل بياناتك وبتختار منطقتك في القاهرة.</div>
<div>• لما يتجمّع عدد كفاية في منطقة، بنعمل مجموعة واتساب لأهل المنطقة دي.</div>
<div>• بنتواصل معاك بالمواعيد المقترحة وحجز الملعب، وبتتأكد معاك في المجموعة.</div>
<div>• التسجيل للكبار 18 سنة فأكتر، ومن كل المستويات.</div></div>'''
intro=intro.replace('<div class="card"><h3>إزاي بتشتغل</h3>','<div class="card"><h3>إزاي بتشتغل</h3>',1)
t=t[:i]+intro+'<div class="card"><h3>عايز تدريب خاص؟</h3><div>• لو عايز تدريب مع مدرب، فردي أو لمجموعة، شوف <a href="academy-back-to-basket.html" style="color:#E8590C!important;font-weight:800">العودة للسلة</a>.</div></div>'+t[j:]
t=t.replace('الأكاديمية للكبار 18 سنة فأكتر بس.','التسجيل للكبار 18 سنة فأكتر بس.')
# form: fixed type play, no home field, relabel
t=re.sub(r'<label for="rt">نوع الطلب \*</label><select id="rt".*?</select>','<input type="hidden" id="rt" value="play">',t,flags=re.S)
t=t.replace('<label for="ad">الأيام والمواعيد المناسبة ليك (اختياري)</label>','<label for="ad">الأيام والمواعيد المناسبة ليك</label>')
t=t.replace('مكان التدريب بيتحدد حسب عدد المسجلين في كل منطقة. لما يكتمل عدد كفاية في منطقة هنتواصل معاك.','حسب عدد المسجلين في كل منطقة، بنعمل مجموعة واتساب للمنطقة دي ونتواصل معاك بالمواعيد وحجز الملعب. التسجيل مش تأكيد لحجز أو التزام بموعد.')
t=t.replace('وافق إن بياناتي تتبعت لإدارة الأكاديمية عشان تتواصل معايا بخصوص التسجيل بس.','وافق إن بياناتي تتبعت لإدارة الموقع عشان تتواصل معايا بخصوص المجموعات بس.').replace('موافق إن بياناتي تتبعت لإدارة الأكاديمية عشان تتواصل معايا بخصوص التسجيل بس.','موافق إن بياناتي تتبعت لإدارة الموقع عشان تتواصل معايا بخصوص مجموعات اللعب بس.')
t=t.replace('وصلنا طلبك. هنتواصل معاك على رقمك قريب.','تم تسجيلك. لما تتكوّن مجموعة في منطقتك هنتواصل معاك على رقمك.')
open(R+'/p/return-to-basket.html','w',encoding='utf8').write(t); print('return page ok')
