#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standalone standings page for the Cairo U14 girls elite final (tournament 3, stage 274).

Built from the database only: the four teams, the results recorded for stage 274 and the
table computed with the site's scoring (win 2 / loss 1, then points difference, then points for).
Reuses the shell of p/s-cairo-u14g.html so the page looks like the other standings pages.
Idempotent: rewrites the same file from the DB every run.

Usage: cairo_u14g_elite_standings.py [ROOT]
"""
import html, io, re, sqlite3, sys, datetime

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
SLUG = 's-cairo-u14g-elite'
TID, SID = 3, 274
E = html.escape

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
WIN, LOSS = rule['win_pts'], rule['loss_pts']

ms = [dict(r) for r in c.execute("""
    SELECT m.id, m.match_date, m.match_time, m.score_a, m.score_b, m.status,
           ta.id ta, tb.id tb, ta.name_ar a, tb.name_ar b, ta.name_en ea, tb.name_en eb
    FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
    WHERE m.tournament_id=? AND m.stage_id=? AND m.status!='cancelled'
    ORDER BY m.match_date, m.match_time, m.id""", (TID, SID))]

st = {}
for r in ms:
    for tid, nm, en in ((r['ta'], r['a'], r['ea']), (r['tb'], r['b'], r['eb'])):
        st.setdefault(tid, dict(name=nm, en=en, p=0, w=0, l=0, pf=0, pa=0))
    if r['status'] == 'finished' and r['score_a'] is not None:
        A, B = r['score_a'], r['score_b']
        sa, sb = st[r['ta']], st[r['tb']]
        sa['p'] += 1; sb['p'] += 1
        sa['pf'] += A; sa['pa'] += B; sb['pf'] += B; sb['pa'] += A
        if A > B: sa['w'] += 1; sb['l'] += 1
        else: sb['w'] += 1; sa['l'] += 1
rows = []
for v in st.values():
    v['pts'] = v['w'] * WIN + v['l'] * LOSS
    v['diff'] = v['pf'] - v['pa']
    rows.append(v)
rows.sort(key=lambda v: (-v['pts'], -v['diff'], -v['pf']))

MO = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
AR_D = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def fdate(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)
def ftime(t):
    if not t: return ''
    h, m = t.split(':')[:2]; h = int(h)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), m, 'م' if h >= 12 else 'ص')

played = [r for r in ms if r['status'] == 'finished' and r['score_a'] is not None]
last = max((r['match_date'] for r in played), default=None)

h = ['<div class="wrap"><nav class="crumbs" aria-label="مسار التنقل">'
     '<a href="https://egybasketball.com/">الرئيسية</a> ← '
     '<a href="competitions-2026-27.html">بطولات القاهرة</a> ← '
     '<a href="c-u14-girls.html">ناشئات تحت 14 سنة</a> ← <span>نهائي النخبة — الترتيب</span></nav>']
h.append('<p class="upd">الترتيب محسوب من نتائج الماتشات المسجلة في قاعدة بيانات الموقع '
         '(فوز %d نقطة، خسارة %d، والترتيب بالنقاط ثم الفارق ثم النقاط المسجلة).'
         '%s</p>' % (WIN, LOSS, (' آخر نتيجة مسجلة: %s.' % E(fdate(last))) if last else ''))
h.append('<h2 style="margin:18px 0 6px;color:#1B2A41">ترتيب نهائي بطولة النخبة — ناشئات تحت 14 منطقة القاهرة</h2>')
h.append('<div style="overflow-x:auto"><table class="stt"><thead><tr><th>#</th><th>الفريق</th><th>لعب</th>'
         '<th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفرق</th><th>النقاط</th></tr></thead><tbody>')
for i, v in enumerate(rows, 1):
    badge = ''
    if i == 1 and v['p'] and all(x['p'] == v['p'] for x in rows):
        badge = (' <span style="display:inline-block;background:#E8590C;color:#fff;font-size:12px;font-weight:700;'
                 'padding:2px 8px;border-radius:10px;vertical-align:middle">الأول</span>')
    h.append('<tr%s><td>%d</td><td class="t">%s%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td>'
             '<td>\u200e%+d\u200e</td><td class="pt">%d</td></tr>'
             % (' style="background:#FFF1E4"' if badge else '', i, E(v['name']), badge,
                v['p'], v['w'], v['l'], v['pf'], v['pa'], v['diff'], v['pts']))
h.append('</tbody></table></div>')
h.append('<h3 style="margin:22px 0 6px;color:#E8590C">نتائج الماتشات</h3><ul class="fx">')
for r in played:
    h.append('<li><span class="tm">%s</span> <a href="m-%d.html">%s \u200e%d – %d\u200e %s</a> '
             '<span class="br">%s</span></li>'
             % (E(ftime(r['match_time'])), r['id'], E(r['a']), r['score_a'], r['score_b'], E(r['b']), E(fdate(r['match_date']))))
h.append('</ul>')
h.append('<p style="margin:16px 0"><a href="st-274.html">صفحة المرحلة وكل ماتشاتها</a> · '
         '<a href="c-u14-girls.html">صفحة البطولة</a> · <a href="s-cairo-u14g.html">ترتيب نهائيات السوبر</a></p></div>')
BODY = ''.join(h)

shell = io.open(ROOT + '/p/s-cairo-u14g.html', encoding='utf-8').read()
start = shell.find('<div class="wrap">')
end = shell.find('<div class="foot">')
assert start > 0 and end > start, 'shell markers not found'
head_block = ('<div class="hero"><div class="ribbon">ناشئات تحت 14 سنة · منطقة القاهرة · 2026-2027</div>'
              '<h1>ترتيب نهائي بطولة النخبة ناشئات تحت 14 سنة — منطقة القاهرة 2026-2027</h1>'
              '<p>الغابة · ريباوند · بتروجت · بلاتينيوم — الترتيب بعد نتائج %s</p></div>'
              % (E(fdate(last)) if last else ''))
shell = re.sub(r'<div class="hero">.*?(?=<div class="wrap">)', head_block, shell, count=1, flags=re.S)
start = shell.find('<div class="wrap">')
end = shell.find('<div class="foot">')
assert start > 0 and end > start, 'shell markers lost after hero rewrite'
out = shell[:start] + BODY + '\n' + shell[end:]
out = re.sub(r'<title>.*?</title>', '<title>ترتيب نهائي بطولة النخبة ناشئات تحت 14 منطقة القاهرة 2026-2027 | Egy Basketball</title>', out, count=1, flags=re.S)
out = re.sub(r'(<meta name="description" content=").*?(")', r'\1ترتيب نهائي بطولة النخبة ناشئات تحت 14 سنة بمنطقة القاهرة 2026-2027: الغابة وريباوند وبتروجت وبلاتينيوم، بالفوز والخسارة والنقاط والفارق، محسوب من نتائج الماتشات المسجلة على الموقع.\2', out, count=1, flags=re.S)
out = re.sub(r'(<link rel="canonical" href=").*?(")', r'\1' + SITE + '/p/' + SLUG + '.html' + r'\2', out, count=1)
out = re.sub(r'(<meta property="og:url" content=").*?(")', r'\1' + SITE + '/p/' + SLUG + '.html' + r'\2', out, count=1)
out = re.sub(r'(<meta property="og:title" content=").*?(")', r'\1ترتيب نهائي بطولة النخبة ناشئات تحت 14 منطقة القاهرة | Egy Basketball\2', out, count=1)
io.open(ROOT + '/p/' + SLUG + '.html', 'w', encoding='utf-8').write(out)
print('wrote p/%s.html — %d teams, %d results' % (SLUG, len(rows), len(played)))
for v in rows:
    print('  %s p%d w%d l%d pf%d pa%d %+d pts%d' % (v['name'], v['p'], v['w'], v['l'], v['pf'], v['pa'], v['diff'], v['pts']))

# English renderings the site already uses for these clubs (en pages)
EN_TEAM = {'الغابة': 'El Ghaba', 'ريباوند': 'Rebound', 'بتروجت': 'Petrojet', 'بتروجيت': 'Petrojet', 'بلاتينيوم': 'Platinum'}

# ---------------------------------------------------------------- English twin
EN_SLUG = 'en-s-cairo-u14g-elite'
EN_SHELL = '/en/p/en-s-alexandria-u14.html'
h = ["<h1 class='post-title entry-title'>Cairo U14 girls: elite final standings</h1>",
     '<p>Standings for the Cairo region U14 girls elite final (four teams: El Ghaba, Rebound, Petrojet, '
     'Platinum), computed from the results recorded on the site (win %d point, loss %d, then points '
     'difference, then points scored).%s</p>' % (WIN, LOSS, (' Last recorded result: %s.' % E(fdate(last))) if last else ''),
     '<div style="overflow-x:auto"><table class="stt"><thead><tr><th>#</th><th>Team</th><th>P</th><th>W</th>'
     '<th>L</th><th>PF</th><th>PA</th><th>+/-</th><th>Pts</th></tr></thead><tbody>']
for i, v in enumerate(rows, 1):
    h.append('<tr><td>%d</td><td class="t">%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td>'
             '<td>\u200e%+d\u200e</td><td class="pt">%d</td></tr>'
             % (i, E(v['en'] or EN_TEAM.get(v['name'], v['name'])), v['p'], v['w'], v['l'], v['pf'], v['pa'], v['diff'], v['pts']))
h.append('</tbody></table></div><h3>Results</h3><ul class="fx">')
for r in played:
    h.append('<li><span class="tm">%s</span> <a href="../p/m-%d.html">%s \u200e%d - %d\u200e %s</a> '
             '<span class="br">%s</span></li>'
             % (E(ftime(r['match_time'])), r['id'], E(r['a']), r['score_a'], r['score_b'], E(r['b']), E(fdate(r['match_date']))))
h.append('</ul><p><a href="../p/st-274.html">The stage and all its matches</a> \u00b7 '
         '<a href="en-c-u14-girls.html">The competition</a> \u00b7 '
         '<a href="s-cairo-u14g-elite.html">Arabic version</a></p>')
EN_BODY = ''.join(h)
shell_en = io.open(ROOT + EN_SHELL, encoding='utf-8').read()
a = shell_en.find("<article class='post-outer-container'>")
b = shell_en.find('</article>') + len('</article>')
assert a > 0 and b > a, 'EN shell markers not found'
out_en = shell_en[:a] + "<article class='post-outer-container'>\n<div class='post-outer'><div class='post'>" + EN_BODY + '</div></div></article>' + shell_en[b:]
out_en = re.sub(r'<title>.*?</title>', '<title>Cairo U14 girls elite final standings 2026-2027 | Egy Basketball</title>', out_en, count=1, flags=re.S)
out_en = re.sub(r'(<link rel="canonical" href=").*?(")', r'\1' + SITE + '/en/p/' + EN_SLUG + '.html' + r'\2', out_en, count=1)
io.open(ROOT + '/en/p/' + EN_SLUG + '.html', 'w', encoding='utf-8').write(out_en)
print('wrote en/p/%s.html' % EN_SLUG)
