# -*- coding: utf-8 -*-
"""Coach page for إسلام الكيلاني (federation code 010978) — AR + EN.

Every line on the page comes from a named source; the sources are printed at the bottom.
Built from the site's own coach-page shell (p/coach-0101792.html) so it looks like the other
coach pages. Usage: coach_elkilany_page.py ROOT
"""
import io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
CODE = '010978'
SLUG = 'coach-%s.html' % CODE
EN_SLUG = 'en-coach-%s.html' % CODE

SRC_AHLY_2018 = 'https://www.alahlyegypt.com/ar/news/article/الكيلاني-أفضل-مدرب-في-بطولة-القاهرة-للسلة-بنات'
SRC_KORA = 'https://koraplus.com/article/125617/'
SRC_CAIRO24 = 'https://www.cairo24.com/2450830'
SRC_FIBA_TEAM = 'https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/news/2026-wbla-meet-the-team-al-ahly-sc'
SRC_AHLY_ARAB = 'https://www.alahlyegypt.com/ar/news/article/سيدات-سلة-الأهلي-يواجه-سبورتنج-في-نهائي-البطولة-العربية'
SRC_AHLY_WBLA = 'https://www.alahlyegypt.com/ar/news/article/سيدات-سلة-الأهلي-إسلام-الكيلاني-التتويج-ببطولة-إفريقيا-إنجاز-مستحق'
SRC_KHALEEJ = 'https://www.alkhaleej.ae/2026-09-13/رياضة/رياضة-عربية/سبورتنج-يسترد-زعامة-سلة-سيدات-العرب-بعد-28-عاما'

AR = """
<h1 class="pt">كابتن إسلام الكيلاني</h1>
<p><b>إسلام محمد عبد الحميد كيلاني</b> — مدرب كرة سلة مصري، المدير الفني للفريق الأول لكرة السلة سيدات بالنادي الأهلي منذ يوليو ٢٠٢٦.</p>
<h2>بيانات الاتحاد</h2>
<ul>
<li>الدرجة: B</li>
<li>الفرع: القاهرة</li>
<li>كود الاتحاد: 010978</li>
</ul>
<h2>المسيرة</h2>
<ul class="as">
<li><b>٢٠١٨ — لقب منطقة القاهرة مع آنسات الأهلي تحت ١٨ سنة، وأفضل مدرب في البطولة.</b><br><small>فاز الأهلي في النهائي على مصر للتأمين ٥٨–٣٢ على صالة مركز شباب الجزيرة، وحصد الكيلاني جائزة أفضل مدرب في البطولة. (الموقع الرسمي للنادي الأهلي، ٦ مارس ٢٠١٨)</small></li>
<li><b>٢٠١٩ — ضمن الجهاز الفني للفريق الأول رجال بالنادي الأهلي.</b><br><small>ضمن الجهاز المعاون للكابتن أشرف توفيق. (كورة بلس والقاهرة ٢٤، ٣٠ يونيو ٢٠٢٦)</small></li>
<li><b>٢٠٢٣ — ثلاثية تحت ١٨ سنة مع الأهلي: منطقة القاهرة، والمرتبط، وبطولة الجمهورية.</b><br><small>(كورة بلس والقاهرة ٢٤، ٣٠ يونيو ٢٠٢٦)</small></li>
<li><b>٢٠٢٣ — ضمن الجهاز المعاون لمنتخب مصر تحت ١٩ سنة في كأس العالم، والمنتخب أنهى البطولة في المركز ١٣.</b><br><small>مع المدير الفني الكندي كيربي شيب. (كورة بلس والقاهرة ٢٤، ٣٠ يونيو ٢٠٢٦)</small></li>
<li><b>٢٠٢٦ — المدرب العام لمنتخب مصر للناشئين تحت ١٨ سنة.</b><br><small>وقتها كان المنتخب يشارك في البطولة العربية بتونس. (كورة بلس والقاهرة ٢٤، ٣٠ يونيو ٢٠٢٦)</small></li>
<li><b>يوليو ٢٠٢٦ — مديرًا فنيًا للفريق الأول سيدات بالنادي الأهلي، خلفًا لطارق خيري، لموسم ٢٠٢٦/٢٠٢٧.</b><br><small>أعلن الأهلي القرار في ٣٠ يونيو ٢٠٢٦، وتؤكد FIBA تعيينه في يوليو ٢٠٢٦. (كورة بلس ٣٠ يونيو ٢٠٢٦ · FIBA)</small></li>
</ul>
<h2>مع الفريق الأول سيدات</h2>
<ul class="as">
<li><b>البطولة العربية للأندية للسيدات — الإسكندرية، سبتمبر ٢٠٢٦.</b><br><small>فوز على الشارقة الإماراتي ٩٨–٨٦، والفتاة الكويتي ٨٦–٧٥، والجزيرة ٩٠–٦٧، والقادسية السعودي ٨٤–٧٣، والقرين الكويتي ٧٧–٦٣ في نصف النهائي، ثم خسارة النهائي أمام سبورتنج. (الموقع الرسمي للنادي الأهلي، سبتمبر ٢٠٢٦ · الخليج، ١٣ سبتمبر ٢٠٢٦)</small></li>
<li><b>بطولة إفريقيا للأندية للسيدات (WBLA) ٢٠٢٦ — البطل.</b><br><small>فوز على فيروفياريو مابوتو الموزمبيقي ١١١–٨٢ في النهائي، واللقب الثاني على التوالي للنادي. (الموقع الرسمي للنادي الأهلي، ٢٠ ديسمبر ٢٠٢٦ · FIBA)</small></li>
</ul>
<h2>المصادر</h2>
<ul>
<li><a href="%(s1)s" rel="nofollow noopener" target="_blank">الأهلي الرسمي — أفضل مدرب في بطولة القاهرة ٢٠١٨</a></li>
<li><a href="%(s2)s" rel="nofollow noopener" target="_blank">كورة بلس — محطات إسلام الكيلاني</a></li>
<li><a href="%(s3)s" rel="nofollow noopener" target="_blank">القاهرة ٢٤ — من قطاع الناشئين إلى الفريق الأول</a></li>
<li><a href="%(s4)s" rel="nofollow noopener" target="_blank">FIBA — Al Ahly SC, 2026 WBLA</a></li>
<li><a href="%(s5)s" rel="nofollow noopener" target="_blank">الأهلي الرسمي — نهائي البطولة العربية ٢٠٢٦</a></li>
<li><a href="%(s6)s" rel="nofollow noopener" target="_blank">الأهلي الرسمي — التتويج ببطولة إفريقيا ٢٠٢٦</a></li>
<li><a href="%(s7)s" rel="nofollow noopener" target="_blank">الخليج — سبورتنج بطل سيدات العرب ٢٠٢٦</a></li>
</ul>
<p style="font-size:13px;color:#777">البيانات من قائمة المدربين المسجلين بالاتحاد المصري لكرة السلة، والإنجازات من المصادر المذكورة أعلاه.</p>
<p><a href="coaches.html">كل المدربين</a> | <a href="t-team-615.html">فريق سيدات الأهلي</a> | <a href="../index.html">الرئيسية</a></p>
"""

EN = """
<h1 class="pt">Captain Islam El Kilani</h1>
<p><b>Islam Mohamed Abdel Hamid Kilani</b> — Egyptian basketball coach, head coach of Al Ahly's women's first team since July 2026.</p>
<h2>Federation record</h2>
<ul>
<li>Grade: B</li>
<li>Branch: Cairo</li>
<li>Federation code: 010978</li>
</ul>
<h2>Career</h2>
<ul class="as">
<li><b>2018 — Cairo region title with Al Ahly U18 girls, and best coach of the tournament.</b><br><small>Al Ahly beat Misr for Insurance 58–32 in the final at Gezira Youth Centre. (Al Ahly official site, 6 March 2018)</small></li>
<li><b>2019 — Al Ahly men's first-team coaching staff.</b><br><small>Assistant to Ashraf Tawfik. (Kora Plus and Cairo24, 30 June 2026)</small></li>
<li><b>2023 — U18 treble with Al Ahly: Cairo region, Mortabet and Republic championship.</b><br><small>(Kora Plus and Cairo24, 30 June 2026)</small></li>
<li><b>2023 — Egypt U19 coaching staff at the World Cup; Egypt finished 13th.</b><br><small>With Canadian head coach Kirby Schepp. (Kora Plus and Cairo24, 30 June 2026)</small></li>
<li><b>2026 — General coach of Egypt U18.</b><br><small>The team was playing the Arab championship in Tunisia. (Kora Plus and Cairo24, 30 June 2026)</small></li>
<li><b>July 2026 — Head coach of Al Ahly women's first team, succeeding Tarek Khairy, for 2026-27.</b><br><small>Al Ahly announced the decision on 30 June 2026; FIBA records the appointment in July 2026. (Kora Plus, 30 June 2026 · FIBA)</small></li>
</ul>
<h2>With the women's first team</h2>
<ul class="as">
<li><b>Arab Clubs Women's Championship — Alexandria, September 2026.</b><br><small>Wins over Sharjah 98–86, Al Fatat 86–75, Al Jazeera 90–67 and Al Qadisiya 84–73, and Al Qarain 77–63 in the semi-final, then a loss to Sporting in the final. (Al Ahly official site, September 2026 · Al Khaleej, 13 September 2026)</small></li>
<li><b>Women's Basketball League Africa 2026 — champions.</b><br><small>Beat Ferroviario Maputo 111–82 in the final, the club's second straight title. (Al Ahly official site, 20 December 2026 · FIBA)</small></li>
</ul>
<h2>Sources</h2>
<ul>
<li><a href="%(s1)s" rel="nofollow noopener" target="_blank">Al Ahly — best coach of the Cairo championship 2018</a></li>
<li><a href="%(s2)s" rel="nofollow noopener" target="_blank">Kora Plus — Islam El Kilani's milestones</a></li>
<li><a href="%(s3)s" rel="nofollow noopener" target="_blank">Cairo24 — from the youth sector to the first team</a></li>
<li><a href="%(s4)s" rel="nofollow noopener" target="_blank">FIBA — Al Ahly SC, 2026 WBLA</a></li>
<li><a href="%(s5)s" rel="nofollow noopener" target="_blank">Al Ahly — Arab championship final 2026</a></li>
<li><a href="%(s6)s" rel="nofollow noopener" target="_blank">Al Ahly — 2026 African title</a></li>
<li><a href="%(s7)s" rel="nofollow noopener" target="_blank">Al Khaleej — Sporting win the Arab women's title 2026</a></li>
</ul>
<p style="font-size:13px;color:#777">Federation data from the Egyptian Basketball Federation coaches list; achievements from the sources listed above.</p>
<p><a href="en-coaches.html">All coaches</a> | <a href="en-t-team-615.html">Al Ahly women's team</a> | <a href="../index.html">Home</a></p>
"""

F = dict(s1=SRC_AHLY_2018, s2=SRC_KORA, s3=SRC_CAIRO24, s4=SRC_FIBA_TEAM,
         s5=SRC_AHLY_ARAB, s6=SRC_AHLY_WBLA, s7=SRC_KHALEEJ)


def build(src, out, opener, block, title, desc, lang):
    s = io.open(src, encoding='utf-8').read()
    i = s.find(opener)
    j = s.find('</div></div>', i)
    if i < 0 or j < 0:
        raise SystemExit('shell marker not found in %s' % src)
    j += len('</div></div>')
    pre, post = s[:i], s[j:]
    pre = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % title, pre, count=1)
    pre = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, pre, count=1)
    pre = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, pre, count=1)
    pre = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + desc, pre, count=1)
    pre = re.sub(r'<html([^>]*)lang="[^"]*"', lambda m: '<html' + m.group(1) + 'lang="%s"' % lang, pre, count=1)
    h = pre + opener + block % F + '</div></div>' + post
    io.open(out, 'w', encoding='utf-8').write(h)
    print('wrote', os.path.relpath(out, ROOT), len(h))


build(ROOT + '/p/coach-0101792.html', ROOT + '/p/' + SLUG,
      '<div dir="rtl" style="text-align:right">', AR,
      'كابتن إسلام الكيلاني: مدرب كرة سلة | Egy Basketball',
      'إسلام الكيلاني، المدير الفني لفريق سيدات النادي الأهلي، ومسيرته مع قطاعات الأهلي والمنتخبات المصرية.', 'ar')
build(ROOT + '/en/p/en-coach-ali-samir.html', ROOT + '/en/p/' + EN_SLUG,
      '<div dir="ltr" style="text-align:left">', EN,
      'Captain Islam El Kilani: Basketball Coach | Egy Basketball',
      'Islam El Kilani, head coach of Al Ahly women, and his career in Al Ahly age groups and Egypt national teams.', 'en')

# registry + current assignment, so the team page and the coach index pick him up
db = sqlite3.connect(DB)
db.execute("update coaches set profile_slug=? where federation_code=?", (SLUG, CODE))
cid = db.execute('select id from coaches where federation_code=?', (CODE,)).fetchone()[0]
row = db.execute("select id from coach_assignments where coach_id=? and team_id=615 and is_current=1", (cid,)).fetchone()
if not row:
    db.execute("""insert into coach_assignments (coach_id, club_id, club_text, team_id, role, is_current,
                  source_url, source_kind, fetched_at, note)
                  values (?,1,'النادي الأهلي',615,'المدير الفني',1,?,'official_site',datetime('now'),
                  'سيدات الأهلي 2026/27 — أعلن النادي 30 يونيو 2026، وتؤكد FIBA تعيينه في يوليو 2026')""",
               (cid, SRC_FIBA_TEAM))
    print('assignment added for coach', cid)
db.commit()
