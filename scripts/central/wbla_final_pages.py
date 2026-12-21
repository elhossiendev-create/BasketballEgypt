# -*- coding: utf-8 -*-
"""WBLA 2026 post-final pages: the crowning report, the final's match pages and the hub titles.

Owner via Main, 21 Dec 2026:
  * the existing final news item becomes a crowning report (result, quarters, top scorers) in
    Arabic and English — no line may still read as a pre-match preview;
  * the final's match pages say «الدور النهائي» / Final instead of a group stage, and both carry
    the quarter table and the player table we hold;
  * the tournament pages' title and description name the champion and the score.

Everything comes from the database (matches 5180, box_team_stats, box_scores). Idempotent via
markers. Usage: wbla_final_pages.py [ROOT]
"""
import html
import io
import glob
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
E = lambda s: html.escape(str(s), quote=True)
AR = '٠١٢٣٤٥٦٧٨٩'
ar = lambda n: ''.join(AR[int(c)] if c.isdigit() else c for c in str(n))

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
m = db.execute("""select m.*, ta.name_ar a_ar, tb.name_ar b_ar
                  from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                  where m.id=5180""").fetchone()
q = {r['team_id']: (r['q1'], r['q2'], r['q3'], r['q4'])
     for r in db.execute("select * from box_team_stats where match_id=5180")}
aq, bq = q.get(m['team_a_id']), q.get(m['team_b_id'])
players = db.execute("""select team_id, name_ar, name_en, minutes, pts, trb, ast, is_dnp
                        from box_scores where match_id=5180 and row_type='player'
                        order by team_id, sort_order""").fetchall()
by_team = {}
for p in players:
    by_team.setdefault(p['team_id'], []).append(p)


def quarters_table(lang):
    if not (aq and bq):
        return ''
    head = ('الفريق', 'الربع ١', 'الربع ٢', 'الربع ٣', 'الربع ٤', 'المجموع') if lang == 'ar' else \
           ('Team', 'Q1', 'Q2', 'Q3', 'Q4', 'Total')
    title = 'نتيجة الأرباع' if lang == 'ar' else 'Quarter scores'
    rows = []
    for name, sc in ((m['a_ar'], aq), (m['b_ar'], bq)):
        cells = ''.join('<td style="border:1px solid #ddd;padding:3px 8px">%s</td>' % (ar(v) if lang == 'ar' else v) for v in sc)
        tot = ar(sum(sc)) if lang == 'ar' else sum(sc)
        rows.append('<tr><td style="border:1px solid #ddd;padding:3px 8px">%s</td>%s'
                    '<td style="border:1px solid #ddd;padding:3px 8px"><b>%s</b></td></tr>' % (E(name), cells, tot))
    return ('<div dir="%s" style="margin:14px 0"><h3 style="font-size:16px;color:#1B2A41;margin:0 0 6px">%s</h3>'
            '<table dir="%s" style="border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
            % ('rtl' if lang == 'ar' else 'ltr', title, 'rtl' if lang == 'ar' else 'ltr',
               ''.join('<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">%s</th>' % h for h in head),
               ''.join(rows)))


def player_tables(lang):
    out = []
    for tid, rows in by_team.items():
        name = m['a_ar'] if tid == m['team_a_id'] else m['b_ar']
        head = ('#', 'اللاعب', 'الدقائق', 'النقاط', 'المرتدات', 'التمريرات') if lang == 'ar' else \
               ('#', 'Player', 'Min', 'Pts', 'Reb', 'Ast')
        out.append('<h4 style="font-size:15px;color:#1B2A41;margin:12px 0 4px">%s</h4>' % E(name))
        out.append('<table style="border-collapse:collapse;font-size:14px"><thead><tr>%s</tr></thead><tbody>'
                   % ''.join('<th style="border:1px solid #ddd;padding:3px 8px;background:#FFF4E8">%s</th>' % h for h in head))
        for i, p in enumerate(rows, 1):
            nm = p['name_en'] or p['name_ar']
            mins = p['minutes'] or '—'
            vals = (i, E(nm), mins, p['pts'], p['trb'], p['ast'])
            out.append('<tr>' + ''.join('<td style="border:1px solid #ddd;padding:3px 8px">%s</td>' % v for v in vals) + '</tr>')
        out.append('</tbody></table>')
    if not out:
        return ''
    h = '<h3 style="font-size:16px;color:#1B2A41;margin:14px 0 4px">%s</h3>' % ('أفضل اللاعبين' if lang == 'ar' else 'Player lines')
    return h + ''.join(out)


# ---------- 1. the final's match pages: stage label + quarters + players ----------
MARK_Q, MARK_QE = '<!--FINQ-->', '<!--/FINQ-->'
MARK_P, MARK_PE = '<!--FINP-->', '<!--/FINP-->'

for rel, lang in (('p/m-5180.html', 'ar'), ('en/p/wbla-match-5180.html', 'en')):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel); continue
    s = io.open(p, encoding='utf8').read()
    s = re.sub(re.escape(MARK_Q) + r'.*?' + re.escape(MARK_QE), '', s, flags=re.S)
    s = re.sub(re.escape(MARK_P) + r'.*?' + re.escape(MARK_PE), '', s, flags=re.S)
    if lang == 'ar':
        s = s.replace('المرحلة: الأدوار الإقصائية', 'المرحلة: الدور النهائي')
        anchor = '<div id="mcard">'
    else:
        s = s.replace('<tr><th>Stage</th><td>Group phase — Group —</td></tr>', '<tr><th>Stage</th><td>Final</td></tr>')
        s = s.replace('Group phase — Group —', 'Final')
        anchor = '<!--WBLARES-->'
    # the Arabic page already carries the quarter table (wbla_quarters.py); only the English one
    # needs it here, so the Arabic block holds the player lines alone and never doubles the table
    qpart = '' if lang == 'ar' else quarters_table(lang)
    block = MARK_Q + qpart + player_tables(lang) + MARK_QE
    if anchor and anchor in s:
        s = s.replace(anchor, block + anchor, 1)
    else:
        s = s.replace('</h1>', '</h1>' + block, 1)
    io.open(p, 'w', encoding='utf8').write(s)
    print(rel, ': quarters + players + stage label')

# ---------- 2. the news item becomes a crowning report ----------
TITLE_AR = 'الأهلي بطل إفريقيا للمرة الثانية على التوالي بفوزه على فيروفياريو مابوتو ١١١–٨٢'
TITLE_EN = 'Al Ahly retain the African title with a 111-82 win over Ferroviario Maputo'
DESC_AR = 'الأهلي يتوّج بلقب بطولة إفريقيا للأندية لكرة السلة سيدات 2026 بعد الفوز على فيروفياريو مابوتو ١١١–٨٢ في نهائي القاهرة.'
DESC_EN = 'Al Ahly win the 2026 FIBA Women’s Basketball League Africa, beating Ferroviario Maputo 111-82 in the Cairo final.'


def top_scorers(lang, n=4):
    rows = [p for p in players if p['team_id'] == m['team_b_id'] and not p['is_dnp']]
    rows = sorted(rows, key=lambda p: -(p['pts'] or 0))[:n]
    if lang == 'ar':
        return '، '.join('%s (%s نقطة)' % (E(p['name_ar'] or p['name_en']), ar(p['pts'] or 0)) for p in rows)
    return ', '.join('%s (%d points)' % (E(p['name_en'] or p['name_ar']), p['pts'] or 0) for p in rows)


def article_ar():
    return ('<h1>%s</h1>'
            '<p>توّج الأهلي بلقب بطولة إفريقيا للأندية لكرة السلة سيدات 2026 (WBLA) للمرة الثانية على التوالي، '
            'بعد فوزه على فيروفياريو مابوتو الموزمبيقي ١١١–٨٢ في نهائي أقيم مساء الأحد ٢٠ ديسمبر ٢٠٢٦ '
            'على صالة الأمير عبد الله الفيصل بالقاهرة.</p>'
            '<p>انتهى الشوط الأول بتقدّم الأهلي ٥٣–٤٦، ثم حسم الفريق الربع الثالث ٣٢–٢٦ والرابع ٢٦–١٠.</p>'
            '<p>أفضل مسجّلي الأهلي: %s.</p>'
            '<p>الأرباع: ٢٥–٢٥، ٢١–٢٨، ٢٦–٣٢، ١٠–٢٦ (فيروفياريو – الأهلي).</p>'
            '<p><a href="m-5180.html">صفحة المباراة بالنتيجة والأرباع</a> · '
            '<a href="wbla-2026.html">صفحة البطولة والترتيب النهائي</a></p>'
            % (TITLE_AR, top_scorers('ar')))


def article_en():
    return ('<h1>%s</h1>'
            '<p>Al Ahly retained the FIBA Women’s Basketball League Africa title with a 111-82 win over '
            'Ferroviario Maputo of Mozambique in the 2026 final, played on Sunday 20 December 2026 at the '
            'Prince Abdullah Al-Faisal Hall in Cairo.</p>'
            '<p>Al Ahly led 53-46 at half-time, then took the third quarter 32-26 and the fourth 26-10.</p>'
            '<p>Al Ahly’s top scorers: %s.</p>'
            '<p>Quarters: 25-25, 21-28, 26-32, 10-26 (Ferroviario – Al Ahly).</p>'
            '<p><a href="wbla-match-5180.html">Match page with the score and quarters</a> · '
            '<a href="en-wbla-2026.html">Tournament page and final standings</a></p>'
            % (TITLE_EN, top_scorers('en')))

NM, NME = '<!--FINNEWS-->', '<!--/FINNEWS-->'
for rel, lang, title, desc in (
        ('p/news-wbla-final-ahly-ferroviario-2026-12-20.html', 'ar', TITLE_AR, DESC_AR),
        ('en/p/en-news-wbla-final-ahly-ferroviario-2026-12-20.html', 'en', TITLE_EN, DESC_EN)):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel); continue
    s = io.open(p, encoding='utf8').read()
    # drop the old preview article inside the news wrapper, keep the image/date line
    art = article_ar() if lang == 'ar' else article_en()
    i = s.find('<div class="nw">')
    if i < 0:
        print(rel, ': no nw wrapper'); continue
    if re.search(re.escape(NM) + r'.*?' + re.escape(NME), s, flags=re.S):
        # already converted: refresh the block in place (idempotent)
        s = re.sub(re.escape(NM) + r'.*?' + re.escape(NME), NM + art + NME, s, flags=re.S)
        j = -1
    else:
        s = re.sub(re.escape(NM) + r'.*?' + re.escape(NME), '', s, flags=re.S)
        j = s.find('<h1', i)
        if j < 0:
            print(rel, ': no inner h1'); continue
    depth, k = 1, i + len('<div class="nw">')
    while depth and k < len(s):
        nxt_o = s.find('<div', k)
        nxt_c = s.find('</div>', k)
        if nxt_c < 0:
            break
        if 0 <= nxt_o < nxt_c:
            depth += 1; k = nxt_o + 4
        else:
            depth -= 1; k = nxt_c + 6
    if j >= 0:
        end = k - 6
        s = s[:j] + NM + art + NME + s[end:]
    # titles
    s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % E(title), s, flags=re.S, count=1)
    s = re.sub(r'(<h1 class=[\'"]post-title entry-title[\'"]>).*?(</h1>)',
               lambda mm: mm.group(1) + E(title) + mm.group(2), s, flags=re.S, count=1)
    s = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda mm: mm.group(1) + E(desc) + mm.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*property=["\']og:title["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda mm: mm.group(1) + E(title) + mm.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*property=["\']og:description["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda mm: mm.group(1) + E(desc) + mm.group(2), s, count=1)
    io.open(p, 'w', encoding='utf8').write(s)
    print(rel, ': crowning report + title/desc')

# ---------- 3. tournament hub titles ----------
HUB = {
    'p/wbla-2026.html': (
        'بطولة إفريقيا للأندية لكرة السلة سيدات 2026: الأهلي البطل بفوزه على فيروفياريو ١١١–٨٢',
        'الأهلي بطل بطولة إفريقيا للأندية لكرة السلة سيدات 2026 في القاهرة: فوز ١١١–٨٢ على فيروفياريو مابوتو في النهائي، '
        'مع الترتيب النهائي وتصفية المراكز ونتائج كل المباريات.'),
    'en/p/en-wbla-2026.html': (
        'WBLA 2026: Al Ahly champions after beating Ferroviario Maputo 111-82',
        'Al Ahly win the 2026 FIBA Women’s Basketball League Africa in Cairo, beating Ferroviario Maputo 111-82 '
        'in the final — final standings, placement games and every result.'),
}
for rel, (title, desc) in HUB.items():
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print('missing', rel); continue
    s = io.open(p, encoding='utf8').read()
    s = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % E(title), s, flags=re.S, count=1)
    s = re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda mm: mm.group(1) + E(desc) + mm.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*property=["\']og:title["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda mm: mm.group(1) + E(title) + mm.group(2), s, count=1)
    s = re.sub(r'(<meta[^>]*property=["\']og:description["\'][^>]*content=["\'])[^"\']*(["\'])',
               lambda mm: mm.group(1) + E(desc) + mm.group(2), s, count=1)
    io.open(p, 'w', encoding='utf8').write(s)
    print(rel, ': hub title/desc')

OLD_AR = 'الأهلي على بُعد خطوة من عرش إفريقيا.. مواجهة نارية أمام فيروفياريو مابوتو في نهائي سيدات السلة 2026'
OLD_EN = 'Al Ahly one step from the African throne: WBLA 2026 final against Ferroviario Maputo'
NEW_AR = 'الأهلي بطل إفريقيا للمرة الثانية على التوالي بفوزه على فيروفياريو مابوتو ١١١–٨٢'
NEW_EN = 'Al Ahly retain the African title with a 111-82 win over Ferroviario Maputo'


def retitle_links(root):
    """the pre-final headline still fed the related-news lists and the AR share card;
    the final report replaces it everywhere, so no 'one step from' teaser survives."""
    n = 0
    for rel in glob.glob('p/*.html') + glob.glob('en/p/*.html'):
        s = io.open(os.path.join(root, rel), encoding='utf-8').read()
        o = s
        s = s.replace(OLD_EN, NEW_EN).replace(OLD_AR, NEW_AR)
        if s != o:
            io.open(os.path.join(root, rel), 'w', encoding='utf-8').write(s)
            n += 1
    print('retitled pages:', n)


retitle_links(ROOT)
