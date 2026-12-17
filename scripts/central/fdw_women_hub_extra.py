# -*- coding: utf-8 -*-
"""Latest results and next matches for the الدرجة الأولى سيدات hub (/p/c-first-women.html).

The group standings on that page come from the official competition-committee cards
(fdw_women_2026_standings.json) and are NOT touched here. This script only adds the two
live sections the hub was missing — آخر النتائج and المباريات القادمة — built from the
database, with each match linking to its own page. Team names reuse the links already
on the page; a team without a page stays plain text. Idempotent.
Usage: fdw_women_hub_extra.py ROOT
"""
import datetime, html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID = 119
PAGE = 'p/c-first-women.html'
E = html.escape
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو', 8: 'أغسطس',
      9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
GROUP_AR = {257: 'المجموعة الأولى', 258: 'المجموعة الثانية', 259: 'المجموعة الثالثة',
            297: 'المجموعة الرابعة', 261: 'المجموعة الخامسة', 296: 'المجموعة السادسة'}


def fdate(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)


def ftime(t):
    if not t:
        return 'لم يُعلن'
    h, mm = t.split(':')[:2]
    h = int(h)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mm, 'م' if h >= 12 else 'ص')


path = os.path.join(ROOT, PAGE)
if not os.path.exists(path):
    sys.exit('missing %s' % path)
page = io.open(path, encoding='utf-8').read()

# team name -> existing team page on this page (harvested, never guessed)
LINKS = {}
for a in re.finditer(r'<a[^>]*href="((?:t-|tm-|club-)[^"]*\.html)"[^>]*>(.*?)</a>', page, flags=re.S):
    nm = html.unescape(re.sub(r'<[^>]+>', '', a.group(2))).strip()
    LINKS.setdefault(nm, a.group(1))

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
rows = [dict(r) for r in db.execute("""
    SELECT m.id, m.group_id, m.match_date, m.match_time, m.status, m.score_a, m.score_b, m.is_walkover,
           ta.name_ar a, tb.name_ar b
      FROM matches m JOIN teams ta ON ta.id = m.team_a_id JOIN teams tb ON tb.id = m.team_b_id
     WHERE m.tournament_id = ? AND m.status IN ('finished','scheduled')
     ORDER BY m.match_date, COALESCE(m.match_time,'99:99'), m.id""", (TID,))]


def team(name, score=None, other=None):
    lab = E(name)
    href = LINKS.get(name)
    if href:
        lab = '<a href="%s">%s</a>' % (href, lab)
    if score is not None and other is not None and score > other:
        return '<b style="color:#1a7f37">%s \u2713</b>' % lab
    return lab


def cell(m, with_score):
    a = team(m['a'], m['score_a'] if with_score else None, m['score_b'] if with_score else None)
    b = team(m['b'], m['score_b'] if with_score else None, m['score_a'] if with_score else None)
    out = '%s × %s' % (a, b)
    if with_score:
        out += '<br><b>%s مقابل %s</b>' % (m['score_a'], m['score_b'])
        if m['is_walkover']:
            out += ' <small>(فوز بالانسحاب)</small>'
    return out


def mlink(m):
    rel = 'm-%d.html' % m['id']
    if not os.path.exists(os.path.join(ROOT, 'p', rel)):
        return ''
    return '<a class="mlk" href="%s" style="color:#E8590C;font-weight:700">صفحة الماتش ←</a>' % rel


fin = [m for m in rows if m['status'] == 'finished' and m['score_a'] is not None]
up = [m for m in rows if m['status'] == 'scheduled']
fin = sorted(fin, key=lambda m: (m['match_date'], m['match_time'] or ''), reverse=True)

TH = '<th style="text-align:right;padding:7px 6px;border-bottom:2px solid #E8590C">%s</th>'
TB = '<table style="width:100%%;border-collapse:collapse;font-size:15px;margin:8px 0">%s</table>'
CSS = ('<style>'
       '.fdhx{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start;margin:6px 0 12px}'
       '.fdhx>section{min-width:0}'
       '.fdhx h2{font-size:17px;color:#1B2A41;margin:0 0 6px}'
       '.fdhx table{font-size:13.5px;margin:0;width:100%}'
       '.fdhx th,.fdhx td{padding:5px 4px!important;line-height:1.5}'
       '.fdhx td.d{white-space:nowrap;font-size:12.5px}'
       '.fdhx .ml{font-size:12.5px}' '.fdhx .mlk{white-space:nowrap}'
       '@media(max-width:860px){.fdhx{grid-template-columns:1fr}.fdhx table{table-layout:fixed}.fdhx th:nth-child(1),.fdhx td:nth-child(1){width:31%}.fdhx th:nth-child(3),.fdhx td:nth-child(3){width:25%}.fdhx td.d{white-space:normal}.fdhx .ml{font-size:11px;white-space:normal}.fdhx .mlk{white-space:normal;display:inline-block}'
       '</style>')
SRC = ('<h2 style="font-size:19px;color:#1B2A41;margin:22px 0 6px">المصادر</h2>'
       '<p style="margin:0 0 8px;font-size:14.5px;line-height:1.95">الجهة المنظمة: الاتحاد المصري لكرة السلة — '
       '<a href="https://egypt.basketball/" target="_blank" rel="noopener">الموقع الرسمي</a>. '
       'جداول المجموعات الستة على الصفحة دي منشورة من لجنة المسابقات، والنتائج والمباريات بتتحدث من قاعدة بيانات الموقع، '
       'وكل ماتش ليه صفحة خاصة فيه.</p>')
out = ['<!--FDWHUB-->', CSS, '<div class="fdhx">']
out.append('<section><h2>آخر النتائج</h2>')
if fin:
    body = ''.join('<tr><td class="d">%s<br><small style="color:#666">%s</small></td><td>%s</td><td class="ml">%s</td></tr>'
                   % (fdate(m['match_date']), E(GROUP_AR.get(m['group_id'], '')), cell(m, True), mlink(m))
                   for m in fin[:10])
    out.append(TB % ('<thead><tr>%s%s%s</tr></thead><tbody>%s</tbody>'
                     % (TH % 'التاريخ', TH % 'الماتش والنتيجة', TH % '', body)))
else:
    out.append('<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">'
               'لسه مفيش نتائج مسجلة.</p>')
out.append('</section>')

out.append('<section><h2>المباريات القادمة</h2>')
if up:
    body = ''.join('<tr><td class="d">%s<br><small style="color:#666">%s</small></td><td>%s</td><td class="ml">%s</td></tr>'
                   % (fdate(m['match_date']), ftime(m['match_time']), cell(m, False), mlink(m))
                   for m in up[:10])
    out.append(TB % ('<thead><tr>%s%s%s</tr></thead><tbody>%s</tbody>'
                     % (TH % 'التاريخ والوقت', TH % 'الماتش', TH % '', body)))
    out.append('<p style="margin:4px 0 0;font-size:13px;color:#555">%d مباراة قادمة مسجلة في قاعدة بيانات الموقع.</p>'
               % len(up))
else:
    out.append('<p style="background:#FFF4E8;border:1px solid #f2d9bf;border-radius:10px;padding:10px 12px">'
               'مفيش مباريات قادمة معلنة.</p>')
out.append('</section>')
out.append('</div>')

out.append('<p style="margin:10px 0 0;font-size:13px;color:#555">الترتيب فوق من كروت لجنة المسابقات الرسمية، '
           'والنتائج والمباريات القادمة هنا من قاعدة بيانات الموقع.</p>')
out.append('<!--/FDWHUB-->')
out.append(SRC)
BLOCK = '\n'.join(out)

s = re.sub(r'<!--FDWHUB-->.*?<!--/FDWHUB-->\s*', '', page, flags=re.S)
m = re.search(r'<h2[^>]*>\s*المباريات والنتائج\s*</h2>', s)
if m:
    s = s[:m.start()] + BLOCK + '\n' + s[m.start():]
else:
    s = s.replace('</body>', BLOCK + '\n</body>', 1)
io.open(path, 'w', encoding='utf-8').write(s)
print('fdw_women_hub_extra: results %d, upcoming %d, team links %d, anchor %s'
      % (len(fin), len(up), len(LINKS), 'found' if m else 'body-end'))
