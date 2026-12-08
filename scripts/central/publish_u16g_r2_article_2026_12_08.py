#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish the Cairo U16 girls second-round results (Tuesday 08/12/2026) as one news article.

Everything numeric comes from the DB (stage 228), never typed by hand: the eight results, the
four group tables, the leaders. The only outside facts are the two official Cairo zone result
posters (already stored as the article images).

Usage: publish_u16g_r2_article_2026_12_08.py [ROOT]
"""
import html
import json
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 'cairo-u16g-round2-results-2026-12-08'
PUB = '2026-12-08'
SID, TID = 228, 7
IMG1 = 'u16g-r2-results-1-2026-12-08.jpg'
IMG2 = 'u16g-r2-results-2-2026-12-08.jpg'
OG = 'u16g-r2-results-2026-12-08-og.jpg'
E = lambda s: html.escape(str(s), quote=False)

AR_TITLE = 'ناشئات 16 سنة منطقة القاهرة: نتائج الدور الثاني من دوري السوبر والترتيب بعد 3 جولات'
AR_DESC = ('الدور الثاني من دوري السوبر لناشئات تحت 16 سنة بمنطقة القاهرة على تلات جولات: نتايج الثلاثاء 8 ديسمبر '
           'والترتيب بعد 3 جولات، والثمانية فرق اللي صعدوا للدور قبل النهائي: الجزيرة (أ) وهليوبوليس (أ) والزهور (أ) '
           'ووادي دجلة والأهلي (أ) ومصر للبترول والشمس (ب) ومدينة نصر.')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def short(nm):
    return nm


def groups():
    return [dict(r) for r in c.execute(
        'select id,name_ar,ordinal from groups where stage_id=? order by ifnull(ordinal,id)', (SID,))]


def table(gid):
    agg = {}
    order = []
    for na, nb, sa, sb in c.execute(
            """select ta.name_ar,tb.name_ar,m.score_a,m.score_b from matches m
               join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
               where m.stage_id=? and m.group_id=?""", (SID, gid)):
        for n in (na, nb):
            if n not in agg:
                agg[n] = {'p': 0, 'w': 0, 'l': 0, 'f': 0, 'a': 0}
                order.append(n)
        if sa is None or sb is None:
            continue
        A, B = agg[na], agg[nb]
        A['p'] += 1; B['p'] += 1
        A['f'] += sa; A['a'] += sb
        B['f'] += sb; B['a'] += sa
        if sa > sb:
            A['w'] += 1; B['l'] += 1
        else:
            B['w'] += 1; A['l'] += 1
    rows = sorted(agg.items(), key=lambda kv: (-(kv[1]['w'] * 2 + kv[1]['l']), -(kv[1]['f'] - kv[1]['a'])))
    return rows


def results(gid, day=None):
    out = []
    for r in c.execute(
            """select m.id,m.match_time,m.score_a,m.score_b,ta.name_ar a,tb.name_ar b
               from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
               where m.stage_id=? and m.group_id=? and m.match_date=? order by m.match_time,m.id""",
            (SID, gid, day or PUB)):
        out.append(dict(r))
    return out


def artime(t):
    if not t:
        return ''
    hh, mm = t.split(':')[:2]
    h = int(hh)
    ap = 'م' if h >= 12 else 'ص'
    h12 = h - 12 if h > 12 else (12 if h == 0 else h)
    return '%d:%s %s' % (h12, mm, ap)


CS = 'border:1px solid #bbb;padding:4px 3px;text-align:center'
HDR = ''.join('<th style="%s;background:#eee;font-size:11px;white-space:nowrap">%s</th>' % (CS, h)
              for h in ['#', 'الفريق', 'لعب', 'فوز', 'خسارة', 'له', 'عليه', 'الفارق', 'النقاط'])


def standings_html(rows):
    b = ''
    for i, (nm, s) in enumerate(rows, 1):
        d = s['f'] - s['a']
        b += ('<tr><td style="%s">%d</td><td style="%s">%s</td><td style="%s">%d</td><td style="%s">%d</td>'
              '<td style="%s">%d</td><td style="%s">%d</td><td style="%s">%d</td><td style="%s">\u200e%+d\u200e</td>'
              '<td style="%s"><b>%d</b></td></tr>') % (
            CS, i, CS, E(nm), CS, s['p'], CS, s['w'], CS, s['l'], CS, s['f'], CS, s['a'], CS, d, CS,
            s['w'] * 2 + s['l'])
    return ('<table dir="rtl" style="width:100%%;max-width:100%%;border-collapse:collapse;font-size:12px;'
            'margin:4px 0 14px;table-layout:auto"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>') % (HDR, b)


# ---------------- body ----------------
parts = []
parts.append('<p class="by" style="margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700">'
             'إعداد: الحسين محمود محمد</p>')
parts.append('<p class="byc" style="margin:0 0 12px;font-size:13px;color:#6b7280">للتواصل: '
             '<a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;'
             'font-weight:700">egyptbasketballhub@gmail.com</a></p>')
parts.append('<p>الدور الثاني من دوري السوبر لناشئات تحت 16 سنة بمنطقة القاهرة بيتلعب على تلات جولات: '
             'الجمعة 4 ديسمبر، والأحد 6 ديسمبر، والثلاثاء 8 ديسمبر 2026. وده نتايج الجولة التالتة يوم الثلاثاء '
             '8 ديسمبر: ثماني مباريات في أربع مجموعات.</p>')
parts.append('<figure style="margin:12px 0;text-align:center">'
             '<img src="../img/%s" alt="نتائج مباريات ناشئات تحت 16 سنة بمنطقة القاهرة يوم 8 ديسمبر 2026" '
             'style="max-width:420px;width:100%%;border-radius:12px;border:1px solid #f2d9bf">'
             '<figcaption style="font-size:13px;color:#555;margin-top:6px">'
             'أحد بوستري النتائج الرسميين لمنطقة القاهرة يوم الثلاثاء 8 ديسمبر 2026</figcaption></figure>' % IMG1)

GL = groups()
allrows = {}
for g in GL:
    rows = table(g['id'])
    allrows[g['id']] = rows
    parts.append('<h2>%s</h2>' % E(g['name_ar']))
    for m in results(g['id']):
        sc = ('%d - %d' % (m['score_a'], m['score_b'])) if m['score_a'] is not None else 'لم تُلعب'
        tm = (' <small style="color:#555">(%s)</small>' % artime(m['match_time'])) if m['match_time'] else ''
        parts.append('<p style="margin:6px 0">%s <a href="m-%d.html" style="font-weight:800;color:#E8590C;'
                     'text-decoration:none">%s</a> %s%s</p>' % (E(m['a']), m['id'], sc, E(m['b']), tm))

parts.append('<h2>نتائج جولة الأحد 6 ديسمبر</h2>')
parts.append('<p>الجولة التانية في الدور الثاني اتلعبت الأحد 6 ديسمبر 2026: ثماني مباريات في نفس المجموعات الأربع. '
             'صالة مباريات اليوم ده مش معلنة، عشان كده مكتوبة «يُعلن لاحقاً».</p>')
for g in GL:
    rr = results(g['id'], '2026-12-06')
    if not rr:
        continue
    parts.append('<p style="font-weight:800;color:#1B2A41;margin:10px 0 2px">%s</p>' % E(g['name_ar']))
    for m in rr:
        sc = ('%d - %d' % (m['score_a'], m['score_b'])) if m['score_a'] is not None else 'لم تُلعب'
        parts.append('<p style="margin:6px 0">%s <a href="m-%d.html" style="font-weight:800;color:#E8590C;'
                     'text-decoration:none">%s</a> %s</p>' % (E(m['a']), m['id'], sc, E(m['b'])))

parts.append('<h2>الترتيب بعد 3 جولات</h2>')
parts.append('<p>الترتيب بيجمع نتايج التلات جولات كلها في الدور الثاني: الجمعة 4 ديسمبر، والأحد 6 ديسمبر، '
             'والنتايج الثمانية بتاعة الثلاثاء 8 ديسمبر.</p>')
RULE = ('الترتيب بالنقاط: الفوز نقطتين والخسارة نقطة واحدة، ولو اتساوى فريقين في النقاط بيفرق '
        'فارق الأهداف (له ناقص عليه).')
for g in GL:
    parts.append('<p style="font-weight:800;color:#1B2A41;margin:10px 0 2px">%s</p>' % E(g['name_ar']))
    parts.append('<p style="margin:0 0 2px;font-size:13px;color:#555">ترتيب %s بعد 3 جولات. '
                 'أول وتاني المجموعة صعدوا للدور قبل النهائي.</p>' % E(g['name_ar']))
    parts.append(standings_html(allrows[g['id']]))
parts.append('<p style="margin:8px 0 4px;font-size:13px;color:#1B2A41"><b>قاعدة الترتيب:</b> %s</p>' % RULE)

parts.append('<h2>الفرق اللي صعدت للدور قبل النهائي</h2>')
parts.append('<p>أول وتاني كل مجموعة صعدوا للدور قبل النهائي (نصف النهائي) بعد التلات جولات. '
             'والفرق الثمانية اللي فازوا بالصعود:</p>')
lead = []
for g in GL:
    rows = allrows[g['id']]
    if len(rows) >= 2:
        lead.append('<li><b>%s:</b> %s (%d نقطة) و%s (%d نقطة)</li>' % (
            E(g['name_ar']), E(rows[0][0]), rows[0][1]['w'] * 2 + rows[0][1]['l'],
            E(rows[1][0]), rows[1][1]['w'] * 2 + rows[1][1]['l']))
parts.append('<ul style="padding-inline-start:20px">%s</ul>' % ''.join(lead))
parts.append('<p>الثمانية فرق دي هي اللي كمّلت للدور قبل النهائي، ومواعيده وملاعبه هتتعلن من منطقة القاهرة.</p>')

parts.append('<figure style="margin:12px 0;text-align:center">'
             '<img src="../img/%s" alt="بوستر نتائج ناشئات تحت 16 سنة بمنطقة القاهرة 8 ديسمبر 2026" '
             'style="max-width:420px;width:100%%;border-radius:12px;border:1px solid #f2d9bf">'
             '<figcaption style="font-size:13px;color:#555;margin-top:6px">'
             'البوستر التاني لنتائج نفس اليوم</figcaption></figure>' % IMG2)

parts.append('<p><a href="c-u16-girls.html">ناشئات تحت 16 سنة منطقة القاهرة: كل المباريات والترتيب</a> · '
             '<a href="news.html">كل الأخبار</a></p>')
parts.append('<p class="src">المصدر: بوسترا نتائج رسميان من منطقة القاهرة لكرة السلة، الثلاثاء 8 ديسمبر 2026، '
             'وبوستر نتايج جولة الأحد 6 ديسمبر. النتايج والترتيب من نفس البوسترات وقاعدة بيانات الموقع.</p>')
BODY = ''.join(parts)

# ---------------- page ----------------
shell = open(ROOT + '/p/news-assem-marei-lg-sk-2026-12-07.html', encoding='utf8').read()
i = shell.find("<div class='post-body")
j = shell.find("<div class='post-bottom'")
assert i > 0 and j > i
head = shell[:i]
new_url = '%s/p/news-%s.html' % (SITE, SLUG)

head = re.sub(r'<title>.*?</title>', '<title>%s | Egy Basketball</title>' % E(AR_TITLE), head, count=1, flags=re.S)
OGURL = SITE + '/img/' + OG
_MAP = {'description': AR_DESC, 'og:description': AR_DESC, 'twitter:description': AR_DESC,
        'og:title': AR_TITLE, 'twitter:title': AR_TITLE, 'og:url': new_url,
        'og:image': OGURL, 'twitter:image': OGURL,
        'og:image:width': '1200', 'og:image:height': '630'}


def _meta(m):
    tag = m.group(0)
    key = None
    k = re.search(r'(?:name|property)=["\']([^"\']+)["\']', tag)
    if k:
        key = k.group(1)
    if key in _MAP:
        val = E(_MAP[key]).replace('"', '&quot;')
        if re.search(r'content=["\'][^"\']*["\']', tag):
            return re.sub(r'content=["\'][^"\']*["\']', 'content="%s"' % val, tag, count=1)
    return tag


head = re.sub(r'<meta[^>]*>', _meta, head)
head = re.sub(r"<link[^>]*rel=['\"]canonical['\"][^>]*>", '<link rel="canonical" href="%s">' % new_url, head)
head = re.sub(r'<script[^>]*application/ld\+json[^>]*>(?:(?!</script>).)*?</script>', '', head, flags=re.S)
# no English twin for this article: drop the shell's hreflang links
head = re.sub(r"<link[^>]*rel=['\"]alternate['\"][^>]*>", '', head)
# the shell's own title text appears in the h1, the keywords and the share strings
_old_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", head, re.S)
_old_t = html.unescape(re.sub(r'<[^>]+>', '', _old_h1.group(1))).strip() if _old_h1 else None
if _old_t:
    head = head.replace(_old_h1.group(1), E(AR_TITLE))
    head = head.replace(_old_t, AR_TITLE)
head = re.sub(r'(<meta[^>]*name=["\']keywords["\'] content=["\'])[^"\']*(["\'])',
              lambda m: m.group(1) + 'ناشئات تحت 16 سنة, منطقة القاهرة, كرة السلة, نتائج, الدور الثاني' + m.group(2), head, count=1)
jl = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle",
                 "mainEntityOfPage": {"@type": "WebPage", "@id": new_url},
                 "headline": AR_TITLE[:110], "description": AR_DESC,
                 "datePublished": PUB + 'T23:10:00+02:00', "dateModified": PUB + 'T23:10:00+02:00',
                 "inLanguage": 'ar',
                 "image": {"@type": "ImageObject", "url": SITE + '/img/' + OG, "width": 1200, "height": 630},
                 "author": {"@type": "Person", "name": "Elhossien Mohamed"},
                 "publisher": {"@type": "Organization", "name": "Egy Basketball", "url": SITE + "/"}},
                ensure_ascii=False)
crumb = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE + "/"},
    {"@type": "ListItem", "position": 2, "name": "الأخبار", "item": SITE + "/p/news.html"},
    {"@type": "ListItem", "position": 3, "name": AR_TITLE, "item": new_url}]}, ensure_ascii=False)
head = head.replace('</head>', '<script type="application/ld+json">%s</script>'
                              '<script type="application/ld+json">%s</script></head>' % (jl, crumb), 1)

# link teams/clubs to their pages (only pages that exist)
sys.path.insert(0, '/tmp/central')
import news_links as nl
try:
    body = nl.linkify(BODY, ROOT)
except Exception as e:
    print('linkify skip', e)
    body = BODY

page = head + "<div class='post-body entry-content float-container'>" + body + shell[j:]
open(ROOT + '/p/news-%s.html' % SLUG, 'w', encoding='utf8').write(page)
print('wrote p/news-%s.html (%d bytes)' % (SLUG, len(page)))

# ---------------- news index ----------------
idx = ROOT + '/p/news.html'
s = open(idx, encoding='utf8').read()
if 'news-%s.html' % SLUG in s:
    print('index already has the item')
else:
    li = ('<li><a href="news-%s.html">%s</a><br><small>8 ديسمبر 2026</small><br>%s</li>'
          % (SLUG, AR_TITLE, AR_DESC))
    m = re.search(r'<ul class="nl">', s)
    s = s[:m.end()] + li + s[m.end():]
    open(idx, 'w', encoding='utf8').write(s)
    print('index entry added')

# ---------------- sitemap ----------------
sm = ROOT + '/sitemap-news.xml'
x = open(sm, encoding='utf8').read()
if new_url in x:
    print('sitemap already has the item')
else:
    entry = ('<url><loc>%s</loc><lastmod>%s</lastmod>'
             '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
             '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>\n'
             % (new_url, PUB, new_url, new_url))
    m = re.search(r'(<urlset[^>]*>\s*\n)', x)
    x = x[:m.end()] + entry + x[m.end():]
    open(sm, 'w', encoding='utf8').write(x)
    print('sitemap entry added')

# ---------------- link from the competition page ----------------
cp = ROOT + '/p/c-u16-girls.html'
p = open(cp, encoding='utf8').read()
link_rel = 'news-%s.html' % SLUG
if link_rel in p:
    print('competition page already links the article')
else:
    note = ('<div class="tn" style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;'
            'padding:10px 14px;margin:12px 0"><b>نتائج الدور الثاني يوم الثلاثاء 8 ديسمبر 2026:</b> '
            '<a href="%s">اقرأ الخبر بكل النتايج والترتيب</a>.</div>' % link_rel)
    k = p.find('id="st%d"' % SID)
    s0 = p.rfind('<details', 0, k)
    depth = 0
    e0 = s0
    for m in re.finditer(r'<details\b|</details>', p[s0:]):
        if m.group(0) == '</details>':
            depth -= 1
            if depth == 0:
                e0 = s0 + m.end()
                break
        else:
            depth += 1
    p = p[:e0] + note + p[e0:]
    open(cp, 'w', encoding='utf8').write(p)
    print('competition page note added after the stage block')

# ---------------- print what went in, for the record ----------------
for g in GL:
    print(g['name_ar'], [(nm, s['w'] * 2 + s['l']) for nm, s in allrows[g['id']]])
