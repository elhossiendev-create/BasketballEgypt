# -*- coding: utf-8 -*-
"""Dedicated news story: Primeiro de Agosto 58-65 MFM Queens (WBLA 2026, Group C, 14 Dec).
Arabic and English, same SEO level as the shared 14 Dec results story.
Usage: news_primeiro_mfm_2026_12_14.py [ROOT]
"""
import importlib.util, io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
B = 'https://egybasketball.com'
AR_URL = B + '/p/news-wbla-primeiro-mfm-2026-12-14.html'
EN_URL = B + '/en/p/en-news-wbla-primeiro-mfm-2026-12-14.html'
OG = B + '/media/wbla/og-primeiro-mfm-2026-12-14.jpg'
SRC_AR = os.path.join(ROOT, 'p/news-wbla-results-2026-12-14.html')
SRC_EN = os.path.join(ROOT, 'en/p/en-news-wbla-results-2026-12-14.html')

sp = importlib.util.spec_from_file_location('nl', os.path.join(ROOT, 'scripts/central/news_links.py'))
nl = importlib.util.module_from_spec(sp)
try:
    sp.loader.exec_module(nl)
except SystemExit:
    pass

AR_TITLE = 'إم إف إم كوينز تكسب بريميرو دي أجوستو 65–58 في المجموعة الثالثة ببطولة إفريقيا للأندية سيدات'
AR_DESC = ('إم إف إم كوينز النيجيري كسب بريميرو دي أجوستو الأنجولي 65 مقابل 58، الاثنين 14 ديسمبر 2026 '
           'على صالة الأمير عبد الله الفيصل – الجزيرة بالقاهرة، في المجموعة الثالثة: الأرباع، أفضل مسجلة، وترتيب المجموعة بعد النتيجة.')
AR_H1 = 'إم إف إم كوينز تكسب بريميرو دي أجوستو 65–58 وتشعل المجموعة الثالثة'
EN_TITLE = 'MFM Queens beat Primeiro de Agosto 65-58 in Group C of the 2026 WBLA'
EN_DESC = ('MFM Queens of Nigeria beat Angola\'s Primeiro de Agosto 65-58 on Monday 14 December 2026 at the '
           'Prince Abdullah Al-Faisal Hall, Gezira in Cairo: quarter scores, top scorers and how Group C stands now.')
EN_H1 = 'MFM Queens beat Primeiro de Agosto 65-58 to shake up Group C'

AR_BODY = """
<div class="nw">
<p>إم إف إم كوينز النيجيري كسب بريميرو دي أجوستو الأنجولي <b>65 مقابل 58</b>، الاثنين 14 ديسمبر 2026، على صالة الأمير عبد الله الفيصل – الجزيرة بالقاهرة، في مباراة الجولة الأولى بالمجموعة الثالثة من بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA).</p>

<h2>الأرباع</h2>
<table style="width:100%;max-width:460px;border-collapse:collapse;margin:8px 0">
<thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الربع</th>
<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">بريميرو دي أجوستو</th>
<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">إم إف إم كوينز</th></tr></thead>
<tbody>
<tr><td style="padding:6px;border-bottom:1px solid #eee">الأول</td><td style="padding:6px;border-bottom:1px solid #eee">12</td><td style="padding:6px;border-bottom:1px solid #eee">16</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">الثاني</td><td style="padding:6px;border-bottom:1px solid #eee">16</td><td style="padding:6px;border-bottom:1px solid #eee">10</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">الثالث</td><td style="padding:6px;border-bottom:1px solid #eee">14</td><td style="padding:6px;border-bottom:1px solid #eee">21</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">الرابع</td><td style="padding:6px;border-bottom:1px solid #eee">16</td><td style="padding:6px;border-bottom:1px solid #eee">18</td></tr>
<tr><td style="padding:6px"><b>المجموع</b></td><td style="padding:6px"><b>58</b></td><td style="padding:6px"><b>65</b></td></tr>
</tbody></table>
<p>بريميرو بدأ أقوى وأنهى الربع الأول 12–16، وردّ في الثاني 16–10، لكن إم إف إم حسمت المباراة في الربع الثالث 21–14، وحافظت على الفارق في الأخير رغم 16 نقطة لبريميرو.</p>

<h2>أفضل مسجلة</h2>
<p><b>Idubamo Beggi</b> (إم إف إم كوينز) 32 نقطة، و<b>Denise Pascoal</b> (بريميرو دي أجوستو) 25 نقطة.</p>

<h2>ترتيب المجموعة الثالثة بعد النتيجة</h2>
<table style="width:100%;border-collapse:collapse;margin:8px 0">
<thead><tr><th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">#</th>
<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">الفريق</th>
<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">لعب</th>
<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">فاز</th>
<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">خسر</th>
<th style="text-align:right;padding:6px;border-bottom:2px solid #E8590C">النقاط</th></tr></thead>
<tbody>
<tr><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee"><a href="wbla-club-mfm-queens.html">إم إف إم كوينز</a></td><td style="padding:6px;border-bottom:1px solid #eee">2</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee"><b>3</b></td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">2</td><td style="padding:6px;border-bottom:1px solid #eee"><a href="wbla-club-fap.html">القوات المسلحة والشرطة (FAP)</a></td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">0</td><td style="padding:6px;border-bottom:1px solid #eee">2</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">3</td><td style="padding:6px;border-bottom:1px solid #eee"><a href="wbla-club-apr.html">الجيش الرواندي (APR)</a></td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">0</td><td style="padding:6px;border-bottom:1px solid #eee">2</td></tr>
<tr><td style="padding:6px">4</td><td style="padding:6px"><a href="wbla-club-primeiro-de-agosto.html">بريميرو دي أجوستو</a></td><td style="padding:6px">2</td><td style="padding:6px">0</td><td style="padding:6px">2</td><td style="padding:6px">2</td></tr>
</tbody></table>
<p>النظام: الفوز بنقطتين والخسارة بنقطة. إم إف إم بقى ليها 3 نقاط من مباراتين، وبريميرو فضل على نقطتين بعد خسارتين، وده بيخلي مباراة APR مع FAP النهاردة (5:30 مساءً) هي اللي بتحدد مين يقعد على قمة المجموعة.</p>

<h2>باقي مباريات المجموعة الثالثة</h2>
<ul>
<li>12 ديسمبر: <a href="wbla-club-fap.html">FAP</a> 78–38 <a href="wbla-club-mfm-queens.html">إم إف إم كوينز</a></li>
<li>12 ديسمبر: <a href="wbla-club-apr.html">APR</a> 76–60 <a href="wbla-club-primeiro-de-agosto.html">بريميرو دي أجوستو</a></li>
<li>14 ديسمبر 5:30 م: APR × FAP</li>
<li>16 ديسمبر 3:00 م: إم إف إم كوينز × APR</li>
<li>16 ديسمبر 5:30 م: بريميرو دي أجوستو × FAP</li>
</ul>

<h2>لينكات</h2>
<p><a href="m-4874.html">صفحة المباراة والإحصاءات</a> · <a href="wbla-2026-standings.html">ترتيب المجموعات الثلاث</a> · <a href="wbla-2026-results.html">كل نتايج البطولة</a> · <a href="wbla-2026.html">صفحة البطولة</a></p>
<p class="dt">إعداد: الحسين محمود محمد</p>
<p class="src">المصدر: <a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/games/137878-AGO-MFM" rel="noopener nofollow" target="_blank">صفحة المباراة الرسمية على فيبا</a> (14 ديسمبر 2026).</p>
</div>
"""

EN_BODY = """
<div class="nw">
<p>MFM Queens of Nigeria beat Angola's Primeiro de Agosto <b>65-58</b> on Monday 14 December 2026 at the Prince Abdullah Al-Faisal Hall, Gezira in Cairo, in Group C of the FIBA Women's Basketball League Africa 2026 (WBLA).</p>

<h2>Quarter scores</h2>
<table style="width:100%;max-width:460px;border-collapse:collapse;margin:8px 0">
<thead><tr><th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">Quarter</th>
<th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">Primeiro de Agosto</th>
<th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">MFM Queens</th></tr></thead>
<tbody>
<tr><td style="padding:6px;border-bottom:1px solid #eee">First</td><td style="padding:6px;border-bottom:1px solid #eee">12</td><td style="padding:6px;border-bottom:1px solid #eee">16</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">Second</td><td style="padding:6px;border-bottom:1px solid #eee">16</td><td style="padding:6px;border-bottom:1px solid #eee">10</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">Third</td><td style="padding:6px;border-bottom:1px solid #eee">14</td><td style="padding:6px;border-bottom:1px solid #eee">21</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">Fourth</td><td style="padding:6px;border-bottom:1px solid #eee">16</td><td style="padding:6px;border-bottom:1px solid #eee">18</td></tr>
<tr><td style="padding:6px"><b>Total</b></td><td style="padding:6px"><b>58</b></td><td style="padding:6px"><b>65</b></td></tr>
</tbody></table>
<p>Primeiro started the better side and led 16-12 after the first quarter; MFM answered 16-10 in the second, then took the game in the third at 21-14 and held on through a 16-point fourth quarter from the Angolans.</p>

<h2>Top scorers</h2>
<p><b>Idubamo Beggi</b> (MFM Queens) 32 points, <b>Denise Pascoal</b> (Primeiro de Agosto) 25.</p>

<h2>Group C after the result</h2>
<table style="width:100%;border-collapse:collapse;margin:8px 0">
<thead><tr><th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">#</th>
<th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">Team</th>
<th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">P</th>
<th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">W</th>
<th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">L</th>
<th style="text-align:left;padding:6px;border-bottom:2px solid #E8590C">Pts</th></tr></thead>
<tbody>
<tr><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee"><a href="en-wbla-team-626.html">MFM Queens</a></td><td style="padding:6px;border-bottom:1px solid #eee">2</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee"><b>3</b></td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">2</td><td style="padding:6px;border-bottom:1px solid #eee"><a href="en-wbla-team-625.html">FAP</a></td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">0</td><td style="padding:6px;border-bottom:1px solid #eee">2</td></tr>
<tr><td style="padding:6px;border-bottom:1px solid #eee">3</td><td style="padding:6px;border-bottom:1px solid #eee"><a href="en-wbla-team-623.html">APR</a></td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">1</td><td style="padding:6px;border-bottom:1px solid #eee">0</td><td style="padding:6px;border-bottom:1px solid #eee">2</td></tr>
<tr><td style="padding:6px">4</td><td style="padding:6px"><a href="en-wbla-team-624.html">Primeiro de Agosto</a></td><td style="padding:6px">2</td><td style="padding:6px">0</td><td style="padding:6px">2</td><td style="padding:6px">2</td></tr>
</tbody></table>
<p>Two points for a win, one for a loss. MFM have three points from two games; Primeiro stay on two after two defeats, which makes tonight's APR-FAP game (17:30) the one that settles the top of the group.</p>

<h2>Group C fixtures</h2>
<ul>
<li>12 December: <a href="en-wbla-team-625.html">FAP</a> 78-38 <a href="en-wbla-team-626.html">MFM Queens</a></li>
<li>12 December: <a href="en-wbla-team-623.html">APR</a> 76-60 <a href="en-wbla-team-624.html">Primeiro de Agosto</a></li>
<li>14 December 17:30: APR v FAP</li>
<li>16 December 15:00: MFM Queens v APR</li>
<li>16 December 17:30: Primeiro de Agosto v FAP</li>
</ul>

<h2>Links</h2>
<p><a href="wbla-match-4874.html">Match page and stats</a> · <a href="en-wbla-2026-standings.html">Group standings</a> · <a href="en-wbla-2026-results.html">All tournament results</a> · <a href="en-wbla-2026.html">Tournament page</a></p>
<p class="dt">By Elhossien Mohamed</p>
<p class="src">Source: <a href="https://www.fiba.basketball/en/events/womens-basketball-league-africa-2026/games/137878-AGO-MFM" rel="noopener nofollow" target="_blank">official FIBA game page</a> (14 December 2026).</p>
</div>
"""


def build(src, out, title, desc, h1, body, url, alt_url, lang):
    s = io.open(src, encoding='utf8').read()
    old_url = re.search(r'rel="canonical" href="([^"]+)"', s).group(1)
    old_title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    mdesc = re.search(r'<meta[^>]*name=["\']description["\'][^>]*>', s)
    old_desc = re.search(r'content=["\']([^"\']*)["\']', mdesc.group(0)).group(1)
    s = s.replace(old_url, url)
    s = s.replace(old_title, title)
    s = s.replace(old_desc, desc.replace('"', '&quot;'))
    s = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*>)', lambda m: m.group(1), s, count=1)
    s = s.replace('https://egybasketball.com/img/og-default.jpg', OG)
    # h1
    s = re.sub(r"(<h1[^>]*>).*?(</h1>)", lambda m: m.group(1) + h1 + m.group(2), s, count=1, flags=re.S)
    # body between h1 and the share row
    i = s.find('</h1>') + 5
    j = s.find('<!--SHR-->')
    s = s[:i] + body + s[j:]
    # share row
    try:
        row = nl.share_row(url, title, 'ar' if lang == 'ar' else 'en')
        s = re.sub(r'(<!--SHR-->)(.*?)(<div class=\'post-bottom\'>)',
                   lambda m: m.group(1) + row + m.group(3), s, count=1, flags=re.S)
    except Exception as e:
        print('share row skipped:', e)
    # hreflang pair
    s = re.sub(r'<link[^>]*hreflang="[^"]*"[^>]*>', '', s)
    trio = ('<link rel="alternate" hreflang="ar" href="%s"/>'
            '<link rel="alternate" hreflang="en" href="%s"/>'
            '<link rel="alternate" hreflang="x-default" href="%s"/>') % (AR_URL, EN_URL, AR_URL)
    s = s.replace('</head>', trio + '</head>', 1)
    io.open(os.path.join(ROOT, out), 'w', encoding='utf8').write(s)
    print('wrote', out)


build(SRC_AR, 'p/news-wbla-primeiro-mfm-2026-12-14.html', AR_TITLE, AR_DESC, AR_H1, AR_BODY, AR_URL, EN_URL, 'ar')
build(SRC_EN, 'en/p/en-news-wbla-primeiro-mfm-2026-12-14.html', EN_TITLE, EN_DESC, EN_H1, EN_BODY, EN_URL, AR_URL, 'en')
