# -*- coding: utf-8 -*-
"""WBLA 2026 draw news (8 Dec 2026). Sources: koraplus.com/article/140347 (8 Dec, 1:30 PM),
3altrack.com/news/1787047127118 (8 Dec), cross-checked with sport-ivoire.ci and ec-sport.net.
Idempotent: re-running replaces the same slug."""
import sqlite3,json
db=sqlite3.connect('/tmp/central/multi_v3.db')
S='wbla-2026-draw-groups'
T='قرعة WBLA 2026: الأهلي في المجموعة الأولى مع CNSS الكونغولي وFBA الإيفواري وبريف هارتس المالاوي'
SM='قرعة بطولة إفريقيا للأندية لكرة السلة سيدات 2026 أقيمت في أبيدجان 8 ديسمبر: مجموعات البطولة الثلاثة كاملة، والأهلي حامل اللقب وممثل مصر في المجموعة الأولى، والبطولة في القاهرة من 11 إلى 20 ديسمبر.'
SC='color:#E8590C;font-weight:700'
A=lambda u,t:'<a href="%s" style="%s">%s</a>'%(u,SC,t)
G=[('المجموعة الأولى',[('الأهلي','مصر'),('الصندوق الوطني الكونغولي CNSS','الكونغو الديمقراطية'),('رابطة الأصدقاء لكرة السلة FBA','كوت ديفوار'),('بريف هارتس BRAVEHEARTS Basketball Club','مالاوي')]),
   ('المجموعة الثانية',[('فيروفياريو مابوتو','موزمبيق'),('فاير بول FireBall','غينيا'),('هيئة الموانئ الكيني KPA','كينا'),('ريج REG','رواندا')]),
   ('المجموعة الثالثة',[('APR','رواندا'),('أول أغسطس','أنجولا'),('فاب FAP','الكاميرون'),('إم إف إم كوينز MFM Queens Basketball','نيجيريا')])]
G[1][1][2]=('هيئة الموانئ الكيني KPA','كينيا')
tb='<table style="width:100%%;border-collapse:collapse"><thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">المجموعة</th><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الفريق</th><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">البلد</th></tr></thead><tbody>%s</tbody></table>'%''.join('<tr><td style="padding:6px;border-bottom:1px solid #eee">%s</td><td style="padding:6px;border-bottom:1px solid #eee">%s</td><td style="padding:6px;border-bottom:1px solid #eee">%s</td></tr>'%(g,n,k) for g,ts in G for n,k in ts)
B=('<p>أُجريت قرعة بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026) يوم الثلاثاء 8 ديسمبر في العاصمة الإيفوارية أبيدجان، ووقعت '+A('club-al-ahly-club.html','الأهلي')+'، ممثل مصر وحامل اللقب، في المجموعة الأولى مع الصندوق الوطني الكونغولي (CNSS) ورابطة الأصدقاء لكرة السلة الإيفوارية (FBA) وبريف هارتس المالاوي.</p>'
 '<h2>مجموعات WBLA 2026</h2>'+tb+
 '<h2>الأهلي حامل اللقب وممثل مصر</h2><p>يلعب الأهلي البطولة على أرضه في صالة الجزيرة، وهو حامل لقب النسخة الماضية وممثل كرة السلة المصرية الوحيد في البطولة، بحسب كورة بلس و3alTrack.</p>'
 '<h2>موعد البطولة ومكانها</h2><p>تُقام البطولة في القاهرة على صالة الأمير عبد الله الفيصل – الجزيرة من 11 إلى 20 ديسمبر 2026، بمشاركة 12 فريقًا وُزعت على ثلاث مجموعات بواقع أربعة فرق في كل مجموعة.</p>'
 '<h2>الجدول لم يُنشر بعد</h2><p>لم تُعلن مواعيد المباريات أو ترتيب الجولات حتى الآن، والمصادر المنشورة اليوم تتضمن المجموعات فقط. سنضيف الجدول هنا وفي '+A('wbla-2026.html','صفحة البطولة')+' فور إعلانه رسميًا، ولا نعد بموعد قبل ذلك.</p>'
 '<h2>نظام البطولة</h2><p>بحسب نظام المنافسة على موقع فيبا: دوري من دور واحد في كل مجموعة، يتأهل أول وثاني كل مجموعة وأفضل فريقين من أصحاب المركز الثالث إلى ربع النهائي، ثم نصف النهائي والنهائي، مع مباريات لتحديد المراكز من الثالث إلى الثاني عشر.</p>'
 '<p>روابط سريعة: '+A('wbla-2026.html','صفحة بطولة WBLA 2026')+'، '+A('news-wbla-2026-cairo-ahly-host.html','خبر استضافة القاهرة للبطولة')+'، '+A('club-al-ahly-club.html','النادي الأهلي')+'، '+A('news.html','الأخبار')+'، '+A('matches.html','المباريات القادمة')+'، '+A('results.html#d-murtabit-women','كرة السلة للسيدات')+'</p>'
 '<p class="dt">إعداد: الحسين محمود محمد</p>'
 '<p class="src">المصادر: <a href="https://koraplus.com/article/140347" rel="noopener nofollow">كورة بلس — مجموعات بطولة إفريقيا للأندية سيدات (8 ديسمبر 2026)</a>، <a href="https://3altrack.com/news/1787047127118" rel="noopener nofollow">3alTrack — مجموعات الدوري الأفريقي للسيدات (8 ديسمبر 2026)</a>، <a href="http://sport-ivoire.ci/basketball/wbla-2026-phase-finale-bravehearts-bc-pour-fba-dentr%C3%A9e" rel="noopener nofollow">Sport Ivoire</a>، <a href="https://ec-sport.net/detail1717-women-basket-africa-league-2026-cnss-est-fixe-pour-la-phase-finale" rel="noopener nofollow">EC Sport</a>.</p>')
KW="بطولة إفريقيا للأندية لكرة السلة سيدات 2026, WBLA 2026, قرعة WBLA 2026, مجموعات WBLA, الأهلي كرة سلة سيدات, Women's Basketball League Africa 2026, FIBA Africa, CNSS, FBA, BRAVEHEARTS Basketball Club, KPA, REG, APR, MFM Queens Basketball, صالة الأمير عبد الله الفيصل – الجزيرة"
U='https://egybasketball.com/p/news-%s.html'%S
JL=json.dumps([{"@context":"https://schema.org","@type":"NewsArticle","mainEntityOfPage":{"@type":"WebPage","@id":U},"headline":T,"description":SM,"datePublished":"2026-12-08T15:10:00+02:00","dateModified":"2026-12-08T15:10:00+02:00","inLanguage":"ar-EG","image":{"@type":"ImageObject","url":"https://egybasketball.com/img/wbla-2026-al-ahly-cairo-womens-basketball.jpg","width":1200,"height":675},"author":{"@type":"Person","name":"الحسين محمود محمد"},"publisher":{"@type":"Organization","name":"Egy Basketball","url":"https://egybasketball.com/"},"about":{"@id":U+"#event"},"keywords":KW},
 {"@context":"https://schema.org","@type":"SportsEvent","@id":U+"#event","name":"بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA 2026)","sport":"Basketball","startDate":"2026-12-11","endDate":"2026-12-20","eventStatus":"https://schema.org/EventScheduled","eventAttendanceMode":"https://schema.org/OfflineEventAttendanceMode","location":{"@type":"Place","name":"صالة الأمير عبد الله الفيصل – الجزيرة","address":{"@type":"PostalAddress","addressLocality":"القاهرة","addressCountry":"EG"}},"description":SM}],ensure_ascii=False)
db.execute("delete from news where slug=?",(S,))
db.execute("""insert into news(slug,title_ar,summary_ar,body_html,image,image_w,image_h,image_alt,published_on,source_note,status,label,keywords,jsonld)
 values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(S,T,SM,B,'wbla-2026-al-ahly-cairo-womens-basketball.jpg',1200,675,'قرعة بطولة إفريقيا للأندية لكرة السلة سيدات 2026 ومجموعاتها الثلاث','2026-12-08','إعداد: الحسين محمود محمد','published','بطولة إفريقيا',KW,JL))
# the older article still says the draw is on 9 December: point it to the draw news instead
old=db.execute("select body_html from news where slug='wbla-2026-cairo-ahly-host'").fetchone()
if old:
    b=old[0]
    b=b.replace('<h2>قرعة البطولة يوم 9 ديسمبر في أبيدجان</h2><p>تُجرى القرعة يوم 9 ديسمبر في أبيدجان، وتُعلن المجموعات والجدول بعدها.',
                '<h2>قرعة البطولة أُجريت يوم 8 ديسمبر في أبيدجان</h2><p>أُجريت القرعة يوم 8 ديسمبر في أبيدجان، والمجموعات كاملة في <a href="news-wbla-2026-draw-groups.html" style="color:#E8590C;font-weight:700">خبر القرعة</a> وفي <a href="wbla-2026.html" style="color:#E8590C;font-weight:700">صفحة البطولة</a>.')
    b=b.replace('موعد القرعة.','موعد القرعة.')  # summary keeps its wording
    db.execute("update news set body_html=? where slug='wbla-2026-cairo-ahly-host'",(b,))
db.commit()
print('news row written',S)
