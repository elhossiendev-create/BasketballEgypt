# -*- coding: utf-8 -*-
"""Alexandria first-division women hub: definition, system, latest results and sources.
Data comes from the DB only; sections with no data are not emitted (owner rule: no empty blocks).
Usage: alex_first_women_hub_extra.py ROOT
"""
import datetime, html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID = 111
PAGE = 'p/s-alexandria-first-women.html'
E = html.escape
MO = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
AR_D = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def fd(d):
    if not d: return ''
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute("""SELECT m.id,m.match_date,m.match_time,m.score_a,m.score_b,m.status,
        ta.name_ar a, tb.name_ar b FROM matches m
        JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
        WHERE m.tournament_id=? ORDER BY m.match_date, m.match_time, m.id""", (TID,))]
teams = sorted({r['a'] for r in rows} | {r['b'] for r in rows})
scored = [r for r in rows if r['score_a'] is not None]

out = ['<!--ALEXFW-->']
out.append('<h2 style="font-size:19px;color:#1B2A41;margin:22px 0 6px">تعريف البطولة</h2>')
out.append('<p style="margin:0 0 8px;font-size:15px;line-height:1.95">بطولة الإسكندرية للدرجة الأولى سيدات 2026/2027 — '
           'دوري منطقة الإسكندرية في الدرجة الأولى للسيدات، بيشارك فيه ستة فرق: %s.</p>'
           % E('، '.join(teams)))
out.append('<h2 style="font-size:19px;color:#1B2A41;margin:22px 0 6px">النظام</h2>')
out.append('<p style="margin:0 0 8px;font-size:15px;line-height:1.95">الدور التمهيدي الأول في مجموعة واحدة: '
           'كل فريق بيلعب مع باقي الفرق مرة واحدة (١٥ ماتش بين ستة فرق). '
           'الترتيب بالنقاط (فوز ٢ وخسارة ١) زي باقي دوريات الاتحاد.</p>')
if scored:
    out.append('<h2 style="font-size:19px;color:#1B2A41;margin:22px 0 6px">آخر النتائج</h2>')
    out.append('<div style="overflow-x:auto"><table class="stt"><thead><tr><th>التاريخ</th><th>الماتش</th><th>النتيجة</th></tr></thead><tbody>')
    for r in sorted(scored, key=lambda x: (x['match_date'] or '', x['match_time'] or ''), reverse=True)[:6]:
        out.append('<tr><td>%s</td><td><a href="m-%d.html">%s × %s</a></td><td><b>%d - %d</b></td></tr>'
                   % (E(fd(r['match_date'])), r['id'], E(r['a']), E(r['b']), r['score_a'], r['score_b']))
    out.append('</tbody></table></div>')
    out.append('<p style="margin:6px 0 0;font-size:13.5px;color:#555">النتائج المسجلة عندنا %d ماتش من %d.</p>'
               % (len(scored), len(rows)))
out.append('<h2 style="font-size:19px;color:#1B2A41;margin:22px 0 6px">المصادر</h2>')
out.append('<p style="margin:0 0 8px;font-size:14.5px;line-height:1.95">الجهة المنظمة: الاتحاد المصري لكرة السلة — '
           '<a href="https://egypt.basketball/" target="_blank" rel="noopener">الموقع الرسمي</a>. '
           'الجداول والنتائج بتتحدث من قاعدة بيانات الموقع، وكل ماتش ليه صفحة خاصة.</p>')
out.append('<!--/ALEXFW-->')
BLOCK = '\n'.join(out)

path = os.path.join(ROOT, PAGE)
s = io.open(path, encoding='utf-8').read()
s = re.sub(r'<!--ALEXFW-->.*?<!--/ALEXFW-->\s*', '', s, flags=re.S)
anchor = '<h3 style="color:#1B2A41;margin:14px 0 6px">الدور التمهيدي الأول — المجموعة الأولى</h3>'
assert anchor in s, 'anchor not found'
s = s.replace(anchor, BLOCK + '\n' + anchor, 1)
io.open(path, 'w', encoding='utf-8').write(s)
print('alex hub extra: teams %d, matches %d, scored %d' % (len(teams), len(rows), len(scored)))
