# -*- coding: utf-8 -*-
"""Add ثريا محمد to the legends hub, create the «لاعبات النادي الأهلي» list (AR+EN), and link the
player page from the Al Ahly club page. Idempotent (marker <!--SORAYA-->)."""
import html, os, re, sys
ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'; EN = ROOT + '/en/p/'

# 1) legends hub card
f = P + 'legends.html'
s = open(f, encoding='utf8').read()
card = ('<!--SORAYA--><a href="legend-soraya-mohamed.html" style="display:block;text-decoration:none;background:#FFF4E8;'
        'border:2px solid #E8590C;border-radius:14px;padding:14px;color:#1B2A41"><b style="display:block;font-size:18px;'
        'margin-bottom:4px">ثريا محمد</b><span style="display:block;font-size:12px;color:#6b7280;margin-bottom:4px">'
        'لاعبة — الأهلي ومنتخب مصر · كليوباترا السلة المصرية</span></a><!--/SORAYA-->')
if '<!--SORAYA-->' in s:
    s = re.sub(r'<!--SORAYA-->.*?<!--/SORAYA-->', card, s, count=1, flags=re.S)
else:
    grid = re.search(r'(<div style="display:grid;grid-template-columns:repeat\(auto-fit,minmax\(260px,1fr\)\);gap:12px;margin:14px 0">)', s)
    s = s[:grid.end()] + card + s[grid.end():]
if APPLY:
    open(f, 'w', encoding='utf8').write(s)

# 2) Al Ahly women players list (AR)
shell = open(P + 'legend-abdel-azim-ashry.html', encoding='utf8').read()
i = shell.find("<div class='post-body"); j = shell.find("<div class='post-bottom'")
head, tail = shell[:i], shell[j:]
ar_title = 'لاعبات النادي الأهلي لكرة السلة — الملفات والقوائم | Egy Basketball'
ar_desc = 'قائمة لاعبات النادي الأهلي لكرة السلة سيدات: ملفات اللاعبات الموثقة بمصادرها، ومنهن ثريا محمد (كليوباترا السلة المصرية).'
ar_body = ('<div class="nw"><h2>لاعبات النادي الأهلي لكرة السلة</h2>'
           '<p>القائمة بتكبر كل ما نوثّق لاعبة بمصدر منشور. كل ملف فيه سيرة اللاعبة وألقابها ومصادرها.</p>'
           '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:14px 0">'
           '<a href="legend-soraya-mohamed.html" style="display:block;text-decoration:none;background:#FFF4E8;border:2px solid #E8590C;'
           'border-radius:14px;padding:14px;color:#1B2A41"><b style="display:block;font-size:18px;margin-bottom:4px">ثريا محمد</b>'
           '<span style="display:block;font-size:13px;color:#6b7280">صانعة لعب / مدافع مسدد · الرقم ٨ · من ٢٠١٨ حتى الآن</span></a></div>'
           '<p><a href="legends.html">أساطير كرة السلة المصرية</a> · <a href="club-al-al-ahly-club.html">صفحة النادي الأهلي</a> · '
           '<a href="standings-premier-b-women.html">ترتيب الممتاز (ب) سيدات</a></p>'
           '<p style="font-size:13px;color:#6b7280">المصدر: ملف اللاعبة ومصادره (ويكيبيديا، البلد، في الجول، الموقع الرسمي للأهلي).</p></div>')
h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(ar_title, quote=False), head, count=1, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(ar_desc, quote=True), h, count=1)
h = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>https://egybasketball.com/p/ahly-women-players.html\g<2>', h, count=1)
h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', h)
h = h.replace('</head>', '<link rel="alternate" hreflang="ar" href="https://egybasketball.com/p/ahly-women-players.html"/>'
                         '<link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/en-ahly-women-players.html"/>'
                         '<link rel="alternate" hreflang="x-default" href="https://egybasketball.com/p/ahly-women-players.html"/></head>', 1)
h = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + 'لاعبات النادي الأهلي لكرة السلة' + m.group(2), h, count=1, flags=re.S)
if APPLY:
    open(P + 'ahly-women-players.html', 'w', encoding='utf8').write(h + "<div class='post-body entry-content float-container'>" + ar_body + "</div>" + tail)

# 3) EN list
en_title = 'Al Ahly women basketball players — profiles | Egy Basketball'
en_desc = 'Al Ahly women basketball players with sourced profiles, including Soraya Mohamed, the Cleopatra of Egyptian basketball.'
en_body = ('<div class="nw"><h2>Al Ahly women basketball players</h2>'
           '<p>The list grows as each player is documented with a published source.</p>'
           '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin:14px 0">'
           '<a href="en-legend-soraya-mohamed.html" style="display:block;text-decoration:none;background:#FFF4E8;border:2px solid #E8590C;'
           'border-radius:14px;padding:14px;color:#1B2A41"><b style="display:block;font-size:18px;margin-bottom:4px">Soraya Mohamed</b>'
           '<span style="display:block;font-size:13px;color:#6b7280">Point guard / shooting guard · jersey 8 · at the club since 2018</span></a></div>'
           '<p><a href="../../p/legends.html">Egyptian basketball legends</a> · <a href="en-legend-soraya-mohamed.html">Soraya Mohamed profile</a></p></div>')
he = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(en_title, quote=False), h, count=1, flags=re.S)
he = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(en_desc, quote=True), he, count=1)
he = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>https://egybasketball.com/en/p/en-ahly-women-players.html\g<2>', he, count=1)
he = he.replace('dir="rtl"', 'dir="ltr"').replace("lang='ar'", "lang='en'").replace('lang="ar"', 'lang="en"')
he = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', he)
he = he.replace('</head>', '<link rel="alternate" hreflang="ar" href="https://egybasketball.com/p/ahly-women-players.html"/>'
                           '<link rel="alternate" hreflang="en" href="https://egybasketball.com/en/p/en-ahly-women-players.html"/>'
                           '<link rel="alternate" hreflang="x-default" href="https://egybasketball.com/p/ahly-women-players.html"/></head>', 1)
he = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + 'Al Ahly women basketball players' + m.group(2), he, count=1, flags=re.S)
if APPLY:
    os.makedirs(EN, exist_ok=True)
    open(EN + 'en-ahly-women-players.html', 'w', encoding='utf8').write(he + "<div class='post-body entry-content float-container'>" + en_body + "</div>" + tail)

# 4) link from the Al Ahly club page
f = P + 'club-al-al-ahly-club.html'
if os.path.exists(f):
    s = open(f, encoding='utf8').read()
    line = ('<!--SORAYA--><p style="font-size:15px;margin:8px 0"><a href="ahly-women-players.html">لاعبات الأهلي لكرة السلة</a> · '
            '<a href="legend-soraya-mohamed.html">ثريا محمد — كليوباترا السلة المصرية</a></p><!--/SORAYA-->')
    if '<!--SORAYA-->' in s:
        s = re.sub(r'<!--SORAYA-->.*?<!--/SORAYA-->', line, s, count=1, flags=re.S)
    else:
        m = re.search(r"<div class='post-body entry-content float-container'[^>]*>", s)
        if m:
            s = s[:m.end()] + line + s[m.end():]
    if APPLY:
        open(f, 'w', encoding='utf8').write(s)
print('applied' if APPLY else 'dry run', 'ok')
