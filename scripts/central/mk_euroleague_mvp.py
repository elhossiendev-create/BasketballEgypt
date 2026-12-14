# -*- coding: utf-8 -*-
"""EuroLeague Basketball MVP by season (owner via Main, 14 Dec 2026): AR + EN pages, every row from
the published Wikipedia list, schema ItemList of Person, no images."""
import html, json, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
P = ROOT + '/p/'; EN = ROOT + '/en/p/'
WIKI = 'https://en.wikipedia.org/wiki/EuroLeague_MVP'
rows = [l.split('\t') for l in open('/tmp/elmvp.tsv', encoding='utf8').read().split('\n') if l.strip()]

AR_NAT = {'United States': 'الولايات المتحدة', 'Greece': 'اليونان', 'Lithuania': 'ليتوانيا', 'Spain': 'إسبانيا',
          'Serbia': 'صربيا', 'Russia': 'روسيا', 'France': 'فرنسا', 'Slovenia': 'سلوفينيا',
          'Czech Republic': 'التشيك', 'Bulgaria': 'بلغاريا'}
AR_POS = {'SF': 'جناح', 'PG': 'صانع ألعاب', 'SG': 'مدافع مسدد', 'G': 'جارd', 'PF': 'قوة', '': ''}

shell = open(P + 'legend-abdel-azim-ashry.html', encoding='utf8').read()
i = shell.find("<div class='post-body"); j = shell.find("<div class='post-bottom'")
head, tail = shell[:i], shell[j:]

items = []
for season, player, pos, nat, club in rows:
    if player.startswith('Not awarded'):
        items.append((season, 'لم تُمنح', '', '', ''))
    else:
        items.append((season, player, pos, nat, club))

ar_rows = ''.join(
    '<tr><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px;font-weight:700">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px">%s</td></tr>'
    % (s, html.escape(p), AR_POS.get(pos, pos), AR_NAT.get(n, n) or '—', html.escape(c) or '—')
    for s, p, pos, n, c in items)

en_rows = ''.join(
    '<tr><td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px;font-weight:700">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px;text-align:center">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px">%s</td>'
    '<td style="border:1px solid #ddd;padding:6px">%s</td></tr>'
    % (s, html.escape(p), pos or '—', html.escape(n) or '—', html.escape(c) or '—')
    for s, p, pos, n, c in items)

ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "EuroLeague Basketball MVP by season",
      "description": "Every EuroLeague Basketball regular season MVP, season by season.",
      "itemListElement": [{"@type": "ListItem", "position": k + 1,
                           "item": {"@type": "Person", "name": p, "award": "EuroLeague MVP %s" % s}}
                          for k, (s, p, pos, n, c) in enumerate(items) if p != 'لم تُمنح']}

ar_body = (
 '<div class="nw">'
 '<h2>يعني إيه «MVP اليوروليغ»؟</h2>'
 '<p>اليوروليغ (EuroLeague) هو أعلى دوري أندية محترف لكرة السلة الرجال على مستوى أوروبا. جائزة <b>MVP اليوروليغ</b> '
 '(EuroLeague MVP أو Season MVP) بتتمنح لأفضل لاعب في الموسم، وبدأت من موسم ٢٠٠٤/٢٠٠٥. '
 'في الأول كانت بتتحسب على الموسم المنتظم ودور الـ١٦ و{{playoff}}، ودلوقتي بتتحسب على الموسم المنتظم بس.</p>'
 '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:10px 12px">'
 '<b>تنبيه:</b> الصفحة دي عن <b>الدوري الأوروبي</b> (EuroLeague) — مش عن الدوري المصري ولا عن الدوري الأفريقي. '
 'لو بتدور على كرة السلة المصرية: <a href="standings.html">جداول الترتيب المصرية</a> · '
 '<a href="matches.html">مباريات الدوري المصري</a>.</p>'
 '<h2>الفايزون بالموسم</h2>'
 '<div style="overflow-x:auto"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px">'
 '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">الموسم</th><th style="padding:6px">اللاعب</th>'
 '<th style="padding:6px">المركز</th><th style="padding:6px">الجنسية</th><th style="padding:6px">النادي</th></tr></thead>'
 '<tbody>' + ar_rows + '</tbody></table></div>'
 '<p style="font-size:13px;color:#6b7280">موسم ٢٠١٩/٢٠٢٠ ماتُمنحتش الجايزة (توقف الموسم). '
 'المصدر: قائمة ويكيبيديا الإنجليزية لجايزة EuroLeague MVP، وكل صف فيها بمراجعه — '
 '<a href="%s" target="_blank" rel="noopener">%s</a>.</p>' % (WIKI, WIKI)
 + '<p style="font-size:14px"><a href="legends.html">أساطير كرة السلة المصرية</a> · '
   '<a href="standings.html">ترتيب البطولات المصرية</a> · <a href="matches.html">كل المباريات</a></p>'
 '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></div>')

en_body = (
 '<div class="nw">'
 '<h2>What the EuroLeague MVP award is</h2>'
 '<p>The EuroLeague is the top-tier men\'s professional club basketball league in Europe. The <b>EuroLeague MVP</b> '
 '(Season MVP) has been awarded since the 2004-05 season, first across the regular season, Top 16 and playoffs, '
 'and today on regular season performance alone.</p>'
 '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:10px;padding:10px 12px"><b>Note:</b> this page is about the '
 '<b>European</b> EuroLeague, not the Egyptian league. For Egyptian basketball: '
 '<a href="../../p/standings.html">Egyptian standings</a> · <a href="../../p/matches.html">Egyptian league games</a>.</p>'
 '<h2>Winners by season</h2>'
 '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14px">'
 '<thead><tr style="background:#1B2A41;color:#fff"><th style="padding:6px">Season</th><th style="padding:6px">Player</th>'
 '<th style="padding:6px">Pos.</th><th style="padding:6px">Nationality</th><th style="padding:6px">Club</th></tr></thead>'
 '<tbody>' + en_rows + '</tbody></table></div>'
 '<p style="font-size:13px;color:#6b7280">No award in 2019-20 (season stopped). Source: the English Wikipedia list of '
 'EuroLeague MVP winners, which cites each row — <a href="%s" target="_blank" rel="noopener">%s</a>.</p>' % (WIKI, WIKI)
 + '<p style="font-size:14px"><a href="../../p/standings.html">Egyptian standings</a> · <a href="../../p/matches.html">All matches</a></p>'
 '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></div>')

ar_title = 'MVP اليوروليغ — كل الفايزين بالموسم | EuroLeague MVP | Egy Basketball'
ar_desc = ('قائمة MVP اليوروليغ (EuroLeague MVP) كل موسم من ٢٠٠٤/٢٠٠٥ لحد ٢٠٢٥/٢٠٢٦: اللاعب والنادي والجنسية، '
           'من قائمة موثقة — ودي عن الدوري الأوروبي مش المصري.')
en_title = 'EuroLeague MVP list by season | Egy Basketball'
en_desc = ('Every EuroLeague Basketball MVP by season from 2004-05 to 2025-26: player, club and nationality, '
           'from the published winners list.')

def build(title, desc, body, canonical, lang, alt_ar, alt_en, h1):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title, quote=False), h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(desc, quote=True), h, count=1)
    h = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>' + canonical + r'\g<2>', h, count=1)
    h = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*"/>', '', h)
    if lang == 'en':
        h = h.replace('dir="rtl"', 'dir="ltr"').replace("lang='ar'", "lang='en'").replace('lang="ar"', 'lang="en"')
    h = h.replace('</head>', '<link rel="alternate" hreflang="ar" href="%s"/><link rel="alternate" hreflang="en" href="%s"/>'
                             '<link rel="alternate" hreflang="x-default" href="%s"/></head>' % (alt_ar, alt_en, alt_ar), 1)
    h = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)", lambda m: m.group(1) + h1 + m.group(2), h, count=1, flags=re.S)
    return h + "<div class='post-body entry-content float-container'>" + body + "</div>" + tail

ar_page = build(ar_title, ar_desc, ar_body, 'https://egybasketball.com/p/euroleague-mvp.html', 'ar',
                'https://egybasketball.com/p/euroleague-mvp.html', 'https://egybasketball.com/en/p/en-euroleague-mvp.html',
                'MVP اليوروليغ — الدوري الأوروبي لكرة السلة')
en_page = build(en_title, en_desc, en_body, 'https://egybasketball.com/en/p/en-euroleague-mvp.html', 'en',
                'https://egybasketball.com/p/euroleague-mvp.html', 'https://egybasketball.com/en/p/en-euroleague-mvp.html',
                'EuroLeague MVP by season')
if APPLY:
    open(P + 'euroleague-mvp.html', 'w', encoding='utf8').write(ar_page)
    os.makedirs(EN, exist_ok=True)
    open(EN + 'en-euroleague-mvp.html', 'w', encoding='utf8').write(en_page)
print(('wrote' if APPLY else 'would write'), 'euroleague-mvp pages,', len(items), 'rows')
