#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cairo U14 girls (ناشئات) Super placement standings page, generated from the DB at build time.
Writes p/s-cairo-u14g.html. Idempotent: the page is rebuilt from the database every run, so any
result recorded in `matches` shows up on the next build without hand edits.

Source of truth: matches of tournament 3, stage «مرحلة تحديد المراكز (السوبر)», scored with the
site's scoring_rules (win 2 / loss 1), ordered by points, then points difference, then points for.

RULE (owner, 2026-12-07): no technical spec lines in the visible text of a page (no resolution,
no file format, no player wording, no duration in captions).

Usage: cairo_u14g_standings_page.py [ROOT]
"""
import sqlite3, sys, os, html, json, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
TID = 3
SLUG = 's-cairo-u14g'
URL = SITE + '/p/' + SLUG + '.html'
E = html.escape

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
WIN, LOSS = rule['win_pts'], rule['loss_pts']

rows = [dict(r) for r in c.execute("""
    SELECT m.id, m.match_date, m.match_time, m.notes, m.score_a, m.score_b, m.status,
           m.team_a_id ta, m.team_b_id tb, ta.name_ar a, tb.name_ar b
    FROM matches m JOIN stages s ON s.id = m.stage_id
    JOIN teams ta ON ta.id = m.team_a_id JOIN teams tb ON tb.id = m.team_b_id
    WHERE s.name_ar LIKE 'مرحلة تحديد المراكز%' AND m.tournament_id = ? AND m.status != 'cancelled'
    ORDER BY m.match_date, m.match_time, m.id""", (TID,))]


def bracket(n):
    n = n or ''
    if 'الأول' in n and 'الرابع' in n:
        return '1-4'
    if 'الخامس' in n:
        return '5-8'
    return None


def played(r):
    return r['status'] == 'finished' and r['score_a'] is not None and r['score_b'] is not None


def table(bp):
    st = {}
    for r in rows:
        if bracket(r['notes']) != bp:
            continue
        for tid, name in ((r['ta'], r['a']), (r['tb'], r['b'])):
            st.setdefault(tid, {'name': name, 'p': 0, 'w': 0, 'l': 0, 'pf': 0, 'pa': 0})
        if played(r):
            A, B = r['score_a'], r['score_b']
            sa, sb = st[r['ta']], st[r['tb']]
            sa['p'] += 1; sb['p'] += 1
            sa['pf'] += A; sa['pa'] += B; sb['pf'] += B; sb['pa'] += A
            if A > B:
                sa['w'] += 1; sb['l'] += 1
            else:
                sb['w'] += 1; sa['l'] += 1
    out = []
    for v in st.values():
        v['pts'] = v['w'] * WIN + v['l'] * LOSS
        v['diff'] = v['pf'] - v['pa']
        out.append(v)
    out.sort(key=lambda v: (-v['pts'], -v['diff'], -v['pf']))
    return out


def pending(bp):
    return [r for r in rows if bracket(r['notes']) == bp and not played(r)]


LAST = max((r['match_date'] for r in rows if played(r)), default=None)
TODAY = datetime.date.today().isoformat()
NEXT = [r for r in rows if not played(r) and r['match_date'] >= TODAY]

MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو',
      8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']


def fmt_date(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)


def fmt_time(t):
    if not t:
        return ''
    h, m = t.split(':')[:2]
    h = int(h)
    suffix = 'م' if h >= 12 else 'ص'
    h12 = h - 12 if h > 12 else (12 if h == 0 else h)
    return '%d:%s %s' % (h12, m, suffix)


CHAMP = None  # team name of the champion (top of the 1-4 table)


def render_table(bp, title, second=False):
    lst = table(bp)
    if not lst:
        return ''
    div = ('<hr style="border:none;border-top:1px solid #1B2A41;opacity:.18;margin:24px 0 0">' if second else '')
    h = [div + '<h2 style="margin:%d 0 6px;color:%s">%s</h2>' % (26 if second else 18, '#E8590C' if second else '#1B2A41', E(title)),
         '<div style="overflow-x:auto"><table class="stt%s"><thead><tr>' % (' stt-b' if second else ''),
         '<th>#</th><th>الفريق</th><th>لعب</th><th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفرق</th><th>النقاط</th>'
         '</tr></thead><tbody>']
    for i, v in enumerate(lst, 1):
        badge = ''
        if bp == '1-4' and i == 1 and CHAMP:
            badge = (' <span style="font-size:15px;vertical-align:middle" title="البطل" aria-label="البطل">\U0001F3C6</span>'
                     ' <span style="display:inline-block;background:#E8590C;color:#fff;font-size:12px;'
                     'font-weight:700;padding:2px 8px;border-radius:10px;vertical-align:middle">البطل</span>')
        h.append('<tr%s><td>%d</td><td class="t">%s%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td>'
                 '<td>\u200e%+d\u200e</td><td class="pt">%d</td></tr>'
                 % (' style="background:#FFF1E4"' if badge else '', i, E(v['name']), badge,
                    v['p'], v['w'], v['l'], v['pf'], v['pa'], v['diff'], v['pts']))
    h.append('</tbody></table></div>')
    pend = pending(bp)
    if pend:
        names = '<br>'.join('%s × %s — %s' % (E(r['a']), E(r['b']), E(fmt_date(r['match_date']))) for r in pend)
        h.append('<p class="stt-note"><b>مؤقت · ناقص:</b><br>%s<br><span>الترتيب نهائي بعد ما النتايج تتسجل.</span></p>' % names)
    return ''.join(h)


def render_fixtures():
    if not NEXT:
        return ''
    by_day = {}
    for r in NEXT:
        by_day.setdefault(r['match_date'], []).append(r)
    h = ['<h2 style="margin:22px 0 8px;color:#1B2A41">ماتشات %s</h2>' % E(fmt_date(NEXT[0]['match_date']))]
    for d in sorted(by_day):
        h.append('<h3 style="margin:10px 0 6px;color:#E8590C">%s</h3>' % E(fmt_date(d)))
        h.append('<ul class="fx">')
        for r in sorted(by_day[d], key=lambda x: x['match_time'] or ''):
            h.append('<li><span class="tm">%s</span> <a href="m-%d.html">%s × %s</a> <span class="br">%s</span></li>'
                     % (E(fmt_time(r['match_time'])), r['id'], E(r['a']), E(r['b']),
                        E('تحديد 1-4' if bracket(r['notes']) == '1-4' else 'تحديد 5-8')))
        h.append('</ul>')
    return ''.join(h)


def render_results():
    done = [r for r in rows if played(r)]
    if not done:
        return ''
    h = ['<h2 style="margin:22px 0 8px;color:#1B2A41">النتائج المسجلة</h2>']
    by_day = {}
    for r in done:
        by_day.setdefault(r['match_date'], []).append(r)
    for d in sorted(by_day, reverse=True):
        h.append('<h3 style="margin:10px 0 6px;color:#E8590C">%s</h3>' % E(fmt_date(d)))
        h.append('<ul class="fx">')
        for r in sorted(by_day[d], key=lambda x: x['match_time'] or ''):
            h.append('<li><span class="tm">%s</span> <a href="m-%d.html">%s \u200e%d – %d\u200e %s</a> <span class="br">%s</span></li>'
                     % (E(fmt_time(r['match_time'])), r['id'], E(r['a']), r['score_a'], r['score_b'], E(r['b']),
                        E('تحديد 1-4' if bracket(r['notes']) == '1-4' else 'تحديد 5-8')))
        h.append('</ul>')
    return ''.join(h)


def make_og(path, g14, g58, upd):
    """1200x630 share card built from the same DB standings. Skipped if PIL is unavailable."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception as e:
        print('og skipped:', e)
        return
    NAVY = (27, 42, 65); CREAM = (255, 244, 232); ORANGE = (232, 89, 12); WHITE = (255, 255, 255)
    FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    FL_ = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    RTL = {'direction': 'rtl'}
    def FA(z): return ImageFont.truetype(FB, z)
    def FL(z): return ImageFont.truetype(FL_, z)
    im = Image.new('RGB', (1200, 630), CREAM); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 88], fill=NAVY)
    d.text((1140, 44), 'Egy Basketball', font=FL(36), fill=WHITE, anchor='rm')
    d.text((60, 44), 'egybasketball.com', font=FL(26), fill=ORANGE, anchor='lm')
    d.text((1140, 148), 'ترتيب ناشئات تحت 14 سنة · منطقة القاهرة', font=FA(46), fill=NAVY, anchor='rm', **RTL)
    d.text((1140, 210), 'نهائيات دوري السوبر · بعد نتائج %s' % upd, font=FA(30), fill=ORANGE, anchor='rm', **RTL)
    for g, title, left in ((g14, 'تحديد 1-4', 620), (g58, 'تحديد 5-8', 50)):
        if not g:
            continue
        right = left + 530
        d.rounded_rectangle([left, 248, right, 560], radius=18, fill=WHITE, outline=(240, 216, 191), width=2)
        d.rectangle([left, 248, right, 300], fill=NAVY)
        d.text((right - 22, 274), title, font=FA(28), fill=WHITE, anchor='rm', **RTL)
        d.text((left + 22, 274), 'نقاط', font=FL(22), fill=(255, 224, 200), anchor='lm', **RTL)
        y = 306
        for i, v in enumerate(g, 1):
            cy = y + 30
            d.ellipse([right - 58, cy - 19, right - 20, cy + 19], fill=ORANGE)
            d.text((right - 39, cy), str(i), font=FL(24), fill=WHITE, anchor='mm')
            d.text((right - 74, cy), v['name'], font=FA(27), fill=NAVY, anchor='rm', **RTL)
            d.text((left + 22, cy), str(v['pts']), font=FA(28), fill=ORANGE, anchor='lm')
            y += 62
    d.rectangle([0, 584, 1200, 630], fill=NAVY)
    d.text((600, 607), 'الترتيب محسوب من نتائج الماتشات المسجلة على الموقع', font=FL(24), fill=(255, 224, 200), anchor='mm', **RTL)
    im.save(path, quality=92)
    print('wrote', path, os.path.getsize(path), 'bytes')


VID_DATE = '2026-12-05'
VID = 'video/cairo-u14g-standings-2026-12-05.mp4'
VID_POSTER = '/img/cairo-u14g-standings-2026-12-05-poster.jpg'

def render_video():
    """Embed the standings video only when the file is in the repo, so a build never points at a
    missing file. No technical spec wording in the visible text (owner rule)."""
    if not os.path.exists(os.path.join(ROOT, VID)):
        return ''
    return ('<figure class="vidfig" style="margin:10px 0 16px;text-align:center">'
            '<video controls playsinline preload="metadata" poster="%s" '
            'style="width:100%%;max-width:380px;border-radius:14px;display:block;margin:0 auto;background:#1B2A41">'
            '<source src="/%s" type="video/mp4">متصفحك لا يدعم تشغيل الفيديو. '
            '<a href="/%s">تحميل الفيديو</a></video>'
            '<figcaption style="text-align:center;font-size:13px;color:#555;margin-top:6px">'
            'فيديو: ترتيب مرحلة تحديد المراكز لبطولة القاهرة تحت 14 سنة ناشئات، %s</figcaption></figure>'
            % (VID_POSTER, VID, VID, fmt_date(VID_DATE)))


def ld_items(lst, name):
    """schema.org ItemList for one placement group. No team-page URLs: only names and the numbers
    that are in the table, so nothing points at a page that may not exist."""
    if not lst:
        return ''
    d = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': name,
         'itemListOrder': 'https://schema.org/ItemListOrderAscending',
         'numberOfItems': len(lst),
         'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': v['name'],
                              'description': '%d نقاط، %d فوز، %d خسارة، فارق %+d' % (v['pts'], v['w'], v['l'], v['diff'])}
                             for i, v in enumerate(lst, 1)]}
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(d, ensure_ascii=False)


def ld_video():
    if not os.path.exists(os.path.join(ROOT, VID)):
        return ''
    d = {'@context': 'https://schema.org', '@type': 'VideoObject',
         'name': 'ترتيب ناشئات تحت 14 سنة بمنطقة القاهرة: المراكز 1-4 و5-8',
         'description': 'ترتيب نهائيات دوري السوبر ناشئات تحت 14 سنة بمنطقة القاهرة بعد نتائج 5 ديسمبر 2026.',
         'thumbnailUrl': SITE + VID_POSTER,
         'uploadDate': datetime.date.today().isoformat() + 'T00:00:00+02:00',
         'contentUrl': SITE + '/' + VID}
    return '<script type="application/ld+json">%s</script>\n' % json.dumps(d, ensure_ascii=False)


def main():
    global CHAMP
    _g14 = table('1-4')
    CHAMP = _g14[0]['name'] if (_g14 and not pending('1-4')) else None
    t1 = render_table('1-4', 'تحديد المراكز من 1 إلى 4')
    t2 = render_table('5-8', 'تحديد المراكز من 5 إلى 8', second=True)
    if not t1 and not t2:
        raise SystemExit('no standings rows for tournament %d' % TID)
    _upd = fmt_date(max((r['match_date'] for r in rows if played(r)), default=''))
    make_og(os.path.join(ROOT, 'img', SLUG + '-og.jpg'), table('1-4'), table('5-8'), _upd)
    lead = table('1-4')
    champ_line = ''
    if CHAMP and lead:
        _c = lead[0]
        champ_line = ('<p class="champ"><b>بطل الدورة المجمعة:</b> %s — %d نقطة من %d مباريات '
                      '(%d فوز، %d خسارة)، فارق \u200e%+d\u200e.</p>'
                      % (E(_c['name']), _c['pts'], _c['p'], _c['w'], _c['l'], _c['diff']))
    headline = ('بطل الدورة المجمعة: %s' % lead[0]['name']) if (lead and CHAMP) else (('%s في الصدارة' % lead[0]['name']) if lead else '')
    upd = fmt_date(LAST) if LAST else ''
    if NEXT and LAST and NEXT[0]['match_date'] == LAST:
        nxt = 'الترتيب بعد نتائج %s · باقي ماتشات اليوم نفسه لم تُسجل بعد' % fmt_date(LAST)
    elif NEXT:
        nxt = 'الترتيب قبل ماتشات %s' % fmt_date(NEXT[0]['match_date'])
    else:
        nxt = 'الترتيب بعد آخر النتائج المسجلة'
    TITLE = 'ترتيب ناشئات تحت 14 سنة منطقة القاهرة 2026-2027: المراكز 1-4 و5-8 | Egy Basketball'
    DESC = ('ترتيب نهائيات دوري السوبر ناشئات تحت 14 سنة بمنطقة القاهرة بعد نتائج %s: '
            'مجموعة المراكز 1-4 ومجموعة 5-8 بكل الأرقام، محسوب آليًا من نتائج الماتشات المسجلة على الموقع.' % upd)
    OG = '/img/s-cairo-u14g-og.jpg'

    css = '''
:root{--or:#E8590C;--nv:#1B2A41;--cr:#FFF4E8}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',Tahoma,Arial,sans-serif;background:#FAF6F1;color:#1B2A41;line-height:1.9;direction:rtl}
.topbar{background:var(--nv);padding:10px 18px;display:flex;justify-content:space-between;align-items:center}
.topbar a{color:#fff;text-decoration:none;font-weight:700}
.topbar .brand{color:var(--or);font-size:20px}
.hero{background:linear-gradient(135deg,var(--or) 0%,#C2410C 45%,var(--nv) 100%);color:#fff;padding:34px 18px 36px;text-align:center}
.hero .ribbon{display:inline-block;background:rgba(255,255,255,.16);border:1.5px solid rgba(255,255,255,.55);border-radius:999px;padding:4px 18px;font-size:14px;margin-bottom:12px}
.hero h1{font-size:26px;line-height:1.5;max-width:820px;margin:0 auto 8px}
.hero p{max-width:720px;margin:0 auto;font-size:16px;color:#FFE8D6}
.wrap{max-width:900px;margin:0 auto;padding:22px 16px 56px}
.champbanner{background:#FFF1E4;border:2px solid #E8590C;border-radius:14px;padding:12px 16px;margin:14px 0 10px;font-size:21px;font-weight:800;color:#1B2A41;text-align:center}
.champbanner .cup{font-size:22px;vertical-align:-2px;margin-left:6px}
.stt{width:100%;border-collapse:collapse;margin:8px 0 14px;font-size:15px;direction:rtl;table-layout:fixed}
.stt th{background:#1B2A41;color:#fff;padding:8px 6px;text-align:center;font-size:14px}
.stt-b th{background:#E8590C}
.stt td{padding:8px 6px;border-top:1px solid #f2d9bf;text-align:center;background:#fff}
.stt tr:nth-child(even) td{background:#FFF4E8}
.stt td.t{text-align:right;font-weight:700}
.stt td.pt{font-weight:800;color:var(--or)}
.stt th:nth-child(1),.stt td:nth-child(1){width:34px}
.stt th:nth-child(3),.stt td:nth-child(3),.stt th:nth-child(4),.stt td:nth-child(4),.stt th:nth-child(5),.stt td:nth-child(5){width:44px}
.stt th:nth-child(6),.stt td:nth-child(6),.stt th:nth-child(7),.stt td:nth-child(7){width:48px}
.stt th:nth-child(8),.stt td:nth-child(8){width:56px}
.stt th:nth-child(9),.stt td:nth-child(9){width:52px}
.stt-note{margin:-4px 0 16px;padding:8px 12px;background:#fff6ec;border:1px solid var(--or);border-radius:8px;color:#8a3410;font-size:14px}
.stt-note span{color:#666;font-size:13px}
.fx{list-style:none;padding:0;margin:0 0 10px}
.fx li{background:#fff;border:1px solid #f2d9bf;border-radius:12px;padding:8px 12px;margin:0 0 8px;font-size:15px}
.fx .tm{display:inline-block;min-width:66px;font-weight:800;color:var(--or)}
.fx a{color:var(--nv);text-decoration:none;font-weight:700}
.fx .br{float:left;color:#8A6A4F;font-size:13px}
.champ{background:#FFF1E4;border-right:6px solid var(--or);border-radius:10px;padding:10px 14px;margin:6px 0 14px;font-size:16px}
.note{background:var(--cr);border:2px solid var(--or);border-radius:14px;padding:12px 16px;margin:18px 0;font-size:15px}
.note a{color:var(--or);font-weight:800;text-decoration:none}
.foot{background:var(--nv);color:#FFE8D6;text-align:center;padding:18px;font-size:14px}
.foot a{color:var(--or);font-weight:700}
.crumbs{font-size:14px;color:#8A6A4F;margin-bottom:10px}
.crumbs a{color:var(--or);text-decoration:none}
.upd{font-size:14px;color:#8A6A4F;margin:0 0 14px}
@media(max-width:600px){
 .stt{font-size:12px}
 .stt th,.stt td{padding:6px 3px}
 .stt th:nth-child(6),.stt td:nth-child(6),.stt th:nth-child(7),.stt td:nth-child(7){display:none}
 .hero h1{font-size:21px}
}
'''
    nav = ('<nav dir="rtl" style="background:#1B2A41;padding:8px 10px;text-align:center;font-size:14px;font-weight:700;line-height:2"><div style="direction:rtl">'
           + ''.join('<a href="/%s" style="color:#fff;text-decoration:none;margin:0 8px;display:inline-block;padding:2px 4px">%s</a>' % (h, t)
                     for h, t in [('', 'الرئيسية'), ('p/news.html', 'الأخبار'), ('p/matches.html', 'المباريات'),
                                  ('p/results.html', 'النتائج'), ('p/standings.html', 'الترتيب'), ('p/teams.html', 'الفرق'),
                                  ('p/clubs.html', 'الأندية'), ('p/tournaments.html', 'البطولات')])
           + '</div></nav>')

    jl_page = {"@context": "https://schema.org", "@type": "WebPage", "name": TITLE, "description": DESC,
               "url": URL, "inLanguage": "ar",
               "isPartOf": {"@type": "WebSite", "name": "Egy Basketball", "url": SITE}}
    jl_crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "بطولات القاهرة", "item": SITE + "/p/competitions-2026-27.html"},
        {"@type": "ListItem", "position": 3, "name": "ترتيب ناشئات تحت 14 سنة — المراكز 1-4 و5-8"}]}

    head = ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<link rel="canonical" href="%s">\n'
            '<meta name="robots" content="index,follow,max-image-preview:large">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:type" content="article">\n<meta property="og:url" content="%s">\n'
            '<meta property="og:locale" content="ar_EG">\n'
            '<meta property="og:image" content="%s">\n'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<meta name="twitter:title" content="%s">\n<meta name="twitter:description" content="%s">\n'
            '<meta name="twitter:image" content="%s">\n'
            % (E(TITLE), html.escape(DESC), URL, html.escape(TITLE), html.escape(DESC), URL, SITE + OG,
               html.escape(TITLE), html.escape(DESC), SITE + OG)
            + ''.join('<script type="application/ld+json">%s</script>\n' % json.dumps(j, ensure_ascii=False)
                      for j in (jl_page, jl_crumb))
            + '<style>' + css + '</style>\n</head>\n<body>\n')

    body = (nav + '\n'
            + '<div class="topbar"><a class="brand" href="%s">إيجي باسكتبول</a>'
              '<a href="/p/competitions-2026-27.html">بطولات القاهرة</a></div>\n' % SITE
            + '<div class="hero"><div class="ribbon">ناشئات تحت 14 سنة · منطقة القاهرة · 2026-2027</div>'
              '<h1>ترتيب نهائيات دوري السوبر ناشئات تحت 14 سنة: المراكز 1-4 والمراكز 5-8</h1>'
              '<p>%s — %s</p></div>\n' % (E(headline), E(nxt))
            + '<div class="wrap">'
            + '<nav class="crumbs" aria-label="مسار التنقل"><a href="%s/">الرئيسية</a> ← '
              '<a href="competitions-2026-27.html">بطولات القاهرة</a> ← '
              '<a href="c-u14-girls.html">ناشئات تحت 14 سنة</a> ← <span>الترتيب</span></nav>' % SITE
            + '<p class="upd">آخر تحديث للترتيب: %s · محسوب من نتائج الماتشات المسجلة في قاعدة بيانات الموقع (فوز 2 نقطة، خسارة 1، والترتيب بالنقاط ثم الفارق ثم النقاط المسجلة).</p>' % E(upd)
            + render_video()
            + (('<div class="champbanner"><span class="cup">\U0001F3C6</span> %s البطل</div>' % E(CHAMP)) if CHAMP else '')
            + champ_line + t1 + t2
            + '<div class="note">صفحة البطولة بكل المراحل والمجموعات: '
              '<a href="c-u14-girls.html#st-final">مرحلة تحديد المراكز (السوبر) — ناشئات تحت 14 سنة</a></div>'
            + render_fixtures()
            + render_results()
            + '</div>\n'
            + '<div class="foot">ترتيب على <a href="%s">Egy Basketball</a> · كل أخبار كرة السلة المصرية</div>\n</body>\n</html>\n' % SITE)

    extra = ld_items(table('1-4'), 'تحديد المراكز من 1 إلى 4') + ld_items(table('5-8'), 'تحديد المراكز من 5 إلى 8') + ld_video()
    head = head.replace('</head>', extra + '</head>')
    page = head + body
    # owner: the club name is written with a hamza in visible text (2026-12-17)
    page = page.replace('الاهلي', 'الأهلي')
    # owner rule: no technical spec wording in the VISIBLE text. Tags, attributes and JSON-LD are
    # not visible text, so strip them before checking (type="video/mp4" must not trip the guard).
    import re as _re
    vis = _re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', page, flags=_re.S | _re.I)
    vis = _re.sub(r'<[^>]+>', ' ', vis)
    bad = [w for w in ('بجودة', 'صيغة', 'المشغل', 'mp4', '1080×', '1920×') if w in vis]
    if bad:
        raise SystemExit('refusing to write: technical spec wording: %s' % ', '.join(bad))
    out = os.path.join(ROOT, 'p', SLUG + '.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page)
    print('wrote', out, len(page), 'bytes')


main()
