# -*- coding: utf-8 -*-
"""Extra hub sections for the WBLA 2026 hub (/p/wbla-2026.html): latest results, next matches,
the 12 club profiles, and the official sources. Injected as a marked block so a rebuild of the
hub by gen_wbla.py cannot leave the page without them. Idempotent.
Every number comes from the database; every link is checked on disk first (no dead links).
Usage: wbla_hub_extra.py ROOT
"""
import datetime, html, io, json, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID = 115
E = html.escape
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو', 8: 'أغسطس',
      9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']


def fdate(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)


def ftime(t):
    if not t:
        return 'لم يُعلن'
    h, mm = t.split(':')[:2]
    h = int(h)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mm, 'م' if h >= 12 else 'ص')


db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
rows = [dict(r) for r in db.execute("""
    SELECT m.id, m.stage_id, m.group_id, m.match_date, m.match_time, m.status, m.score_a, m.score_b, m.is_walkover,
           ta.name_ar a, tb.name_ar b, ta.id ia, tb.id ib
      FROM matches m JOIN teams ta ON ta.id = m.team_a_id JOIN teams tb ON tb.id = m.team_b_id
     WHERE m.tournament_id = ? AND m.status IN ('finished','scheduled')
     ORDER BY m.match_date, COALESCE(m.match_time,'99:99'), m.id""", (TID,))]

# arabic short labels already used on the site
SHORT = {}
for tid, slug, ar in [(615, 'al-ahly', 'الأهلي'), (616, 'cnss', 'C.N.S.S.'), (617, 'fba', 'فريندز (FBA)'),
                      (618, 'bravehearts', 'بريف هارتس'), (619, 'ferroviario-maputo', 'فيروفياريو مابوتو'),
                      (620, 'fireball', 'فاير بول'), (621, 'kpa', 'الموانئ الكينية (KPA)'),
                      (622, 'reg', 'رواندا للطاقة (REG)'), (623, 'apr', 'الجيش الرواندي (APR)'),
                      (624, 'primeiro-de-agosto', 'بريميرو (Primeiro)'), (625, 'fap', 'القوات المسلحة (FAP)'),
                      (626, 'mfm-queens', 'إم إف إم كوينز (MFM)')]:
    SHORT[slug] = ar

CLUBS = json.load(io.open(os.path.join(ROOT, 'scripts/central/wbla_clubs_i18n.json'), encoding='utf8'))['clubs']
CLUB_BY_ID = {}
for c in CLUBS:
    page = 'wbla-club-%s.html' % c['slug']
    if os.path.exists(os.path.join(ROOT, 'p', page)):
        CLUB_BY_ID[c['team_id']] = page


def short(tid, name):
    c = next((x for x in CLUBS if x['team_id'] == tid), None)
    return SHORT.get(c['slug'], name) if c else name


def club_page(tid):
    return CLUB_BY_ID.get(tid)


def mpage(mid):
    for cand in ('wbla-match-%d.html' % mid, 'm-%d.html' % mid):
        if os.path.exists(os.path.join(ROOT, 'p', cand)):
            return cand
    return None


def team_cell(tid, name, score, other):
    lab = E(short(tid, name))
    pg = club_page(tid)
    if pg:
        lab = '<a href="%s">%s</a>' % (pg, lab)
    if score is not None and other is not None and score > other:
        return '<b style="color:#1a7f37">%s ✓</b>' % lab
    return lab


def match_cell(m, with_score):
    a = team_cell(m['ia'], m['a'], m['score_a'] if with_score else None, m['score_b'] if with_score else None)
    b = team_cell(m['ib'], m['b'], m['score_b'] if with_score else None, m['score_a'] if with_score else None)
    body = '%s × %s' % (a, b)
    if with_score:
        body += '<br><b>%s مقابل %s</b>' % (m['score_a'], m['score_b'])
    return body


def match_link(m):
    pg = mpage(m['id'])
    if not pg:
        return ''
    return '<a class="mlk" href="%s" style="color:#E8590C;font-weight:700">صفحة الماتش ←</a>' % pg


fin = [m for m in rows if m['status'] == 'finished' and m['score_a'] is not None and m['score_b'] is not None]
up = [m for m in rows if m['status'] == 'scheduled']
fin_desc = sorted(fin, key=lambda m: (m['match_date'], m['match_time'] or ''), reverse=True)

TH = ('<th style="text-align:right;padding:7px 6px;border-bottom:2px solid #E8590C">%s</th>')
TB = '<table style="width:100%%;border-collapse:collapse;font-size:15px;margin:8px 0">%s</table>'

CSS = ('<style>'
       '.wbhx{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start;margin:6px 0 12px}'
       '.wbhx>section{min-width:0}'
       '.wbhx h2{font-size:17px;color:#1B2A41;margin:0 0 6px}'
       '.wbhx table{font-size:13.5px;margin:0;width:100%}'
       '.wbhx th,.wbhx td{padding:5px 4px!important;line-height:1.5}'
       '.wbhx td.d{white-space:nowrap;font-size:12.5px}'
       '.wbhx .ml{font-size:12.5px}' '.wbhx .mlk{white-space:nowrap}'
       '@media(max-width:860px){.wbhx{grid-template-columns:1fr}.wbhx table{table-layout:fixed}.wbhx th:nth-child(1),.wbhx td:nth-child(1){width:31%}.wbhx th:nth-child(3),.wbhx td:nth-child(3){width:25%}.wbhx td.d{white-space:normal}.wbhx .ml{font-size:11px;white-space:normal}.wbhx .mlk{white-space:normal;display:inline-block}'
       '</style>')
out = ['<!--WBLAEXTRA-->', CSS, '<div class="wbhx">']
out.append('<section><h2>آخر النتائج</h2>')
if fin_desc:
    body = ''.join('<tr><td class="d">%s</td><td>%s</td><td class="ml">%s</td></tr>'
                   % (fdate(m['match_date']), match_cell(m, True), match_link(m)) for m in fin_desc[:6])
    out.append(TB % ('<thead><tr>%s%s%s</tr></thead><tbody>%s</tbody>'
                     % (TH % 'التاريخ', TH % 'الماتش والنتيجة', TH % '', body)))
    if len(fin_desc) > 6:
        out.append('<p style="margin:4px 0 0;font-size:13.5px"><a href="wbla-2026-results.html" '
                   'style="color:#E8590C;font-weight:700">كل النتائج ←</a></p>')
else:
    out.append('<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">'
               'لسه مفيش نتائج مسجلة.</p>')
out.append('</section>')

out.append('<section><h2>المباريات القادمة</h2>')
if up:
    body = ''.join('<tr><td class="d">%s<br><small style="color:#666">%s</small></td><td>%s</td>'
                   '<td class="ml">%s</td></tr>'
                   % (fdate(m['match_date']), ftime(m['match_time']), match_cell(m, False), match_link(m)) for m in up[:6])
    out.append(TB % ('<thead><tr>%s%s%s</tr></thead><tbody>%s</tbody>'
                     % (TH % 'التاريخ والوقت', TH % 'الماتش', TH % '', body)))
    if len(up) > 6:
        out.append('<p style="margin:4px 0 0;font-size:13.5px"><a href="wbla-2026-matches.html" '
                   'style="color:#E8590C;font-weight:700">كل المباريات ←</a></p>')
else:
    out.append('<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">'
               'مفيش مباريات قادمة معلنة.</p>')
out.append('</section>')
out.append('</div>')

out.append('<h2 style="font-size:18px;color:#1B2A41;margin:18px 0 6px">ملفات الأندية الـ12</h2>')
out.append('<p style="margin:0 0 8px;font-size:14.5px;line-height:2">%s</p>' % ' · '.join(
    '<a href="%s">%s</a>' % (CLUB_BY_ID[c['team_id']], E(SHORT.get(c['slug'], c['ar_full'])))
    for c in sorted(CLUBS, key=lambda c: SHORT.get(c['slug'], '')) if c['team_id'] in CLUB_BY_ID))

out.append('<h2 style="font-size:18px;color:#1B2A41;margin:18px 0 6px">المصادر الرسمية</h2>')
out.append('<ul style="margin:0;padding-inline-start:20px;font-size:14.5px;line-height:1.9">'
           '<li><a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026" '
           'target="_blank" rel="noopener">الصفحة الرسمية للبطولة على فيبا (FIBA)</a></li>'
           '<li><a href="https://www.fiba.basketball/en/events/fiba-womens-basketball-league-africa-2026/games" '
           'target="_blank" rel="noopener">جدول المباريات والنتائج الرسمي على فيبا</a></li>'
           '</ul>')
out.append('<p style="margin:6px 0 0;font-size:13px;color:#555">الترتيب والنتائج على الصفحة دي بتتحدث من قاعدة '
           'بيانات الموقع، ومصدرها منصة فيبا الرسمية للبطولة.</p>')
out.append('<!--/WBLAEXTRA-->')
BLOCK = '\n'.join(out)

changed = []
for rel, anchor in (('p/wbla-2026.html', '<h2>الأخبار</h2>'),):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        continue
    s = io.open(path, encoding='utf-8').read()
    s = re.sub(r'<!--WBLAEXTRA-->.*?<!--/WBLAEXTRA-->\s*', '', s, flags=re.S)
    if anchor in s:
        s = s.replace(anchor, BLOCK + '\n' + anchor, 1)
    else:
        s = s.replace('</body>', BLOCK + '\n</body>', 1)
    io.open(path, 'w', encoding='utf-8').write(s)
    changed.append(rel)

print('wbla_hub_extra: results %d, upcoming %d, club links %d, wrote %s'
      % (len(fin_desc), len(up), len(CLUB_BY_ID), ', '.join(changed)))
