# -*- coding: utf-8 -*-
"""دوري المرتبط سيدات hub (/p/c-premier-women.html): تعريف البطولة والنظام والمصادر.

البيانات كلها من قاعدة بيانات الموقع (tournament 87). مفيش أي قسم بيتطبع من غير بيانات،
ومفيش أي تغيير في اللينكات الموجودة. Idempotent.
Usage: murtabit_women_hub_extra.py ROOT
"""
import html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID = 87
PAGE = 'p/c-premier-women.html'
STANDINGS = 'standings-murtabit-women.html'
E = html.escape

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute("""
    SELECT m.id, m.match_date, m.group_id, m.stage_id, m.status, s.name_ar stage, g.name_ar grp
      FROM matches m LEFT JOIN stages s ON s.id = m.stage_id LEFT JOIN groups g ON g.id = m.group_id
     WHERE m.tournament_id = ? ORDER BY m.group_id, m.stage_id""", (TID,))]
teams = {r['team_a'] for r in c.execute(
    "SELECT ta.name_ar team_a FROM matches m JOIN teams ta ON ta.id=m.team_a_id WHERE m.tournament_id=?", (TID,))}
teams |= {r['team_b'] for r in c.execute(
    "SELECT tb.name_ar team_b FROM matches m JOIN teams tb ON tb.id=m.team_b_id WHERE m.tournament_id=?", (TID,))}
groups = [r['grp'] for r in rows if r['grp']]
groups = list(dict.fromkeys(groups))
stages = list(dict.fromkeys(r['stage'] for r in sorted(rows, key=lambda x: (x['stage_id'] or 0)) if r['stage']))
fin = sum(1 for r in rows if r['status'] == 'finished')
sch = sum(1 for r in rows if r['status'] == 'scheduled')

H2 = '<h2 style="font-size:19px;color:#1B2A41;margin:22px 0 6px">%s</h2>'
P = '<p style="margin:0 0 8px;font-size:15px;line-height:1.95">%s</p>'
out = ['<!--MRTWHUB-->']
if teams and groups:
    out.append(H2 % 'تعريف البطولة')
    out.append(P % ('دوري المرتبط سيدات 2026/2027 (دور الـ8) — %d فريق في %d مجموعات: %s.'
                    % (len(teams), len(groups), E('، '.join(groups)))))
    out.append(H2 % 'النظام')
    ko = [x.replace(' (ذهاب وإياب)', '').replace('(ذهاب وإياب)', '').strip()
          for x in stages if 'مجموعات' not in x]
    sys_txt = 'الدور الثاني بيتلعب %d مجموعات ذهاب وإياب.' % len(groups)
    if ko:
        sys_txt += ' وبعده أدوار تحديد المراكز بنفس النظام (ذهاب وإياب): %s.' % E('، '.join(ko))
    sys_txt += ' الترتيب بالنقاط زي باقي دوريات الاتحاد.'
    out.append(P % sys_txt)
    out.append(P % ('المسجل عندنا %d ماتش في البطولة، انتهى منها %d و%s لسه معلنة.'
                    % (len(rows), fin, sch if sch else 'مفيش')))
if os.path.exists(os.path.join(ROOT, 'p', STANDINGS)):
    out.append('<p style="margin:0 0 8px;font-size:15px;line-height:1.95">ترتيب البطولة على '
               '<a href="%s">صفحة ترتيب دوري المرتبط سيدات</a>.</p>' % STANDINGS)
out.append(H2 % 'المصادر')
out.append('<p style="margin:0 0 8px;font-size:14.5px;line-height:1.95">الجهة المنظمة: الاتحاد المصري لكرة السلة — '
           '<a href="https://egypt.basketball/" target="_blank" rel="noopener">الموقع الرسمي</a>. '
           'الجداول والنتائج بتتحدث من قاعدة بيانات الموقع، وكل ماتش ليه صفحة خاصة فيه.</p>')
out.append('<!--/MRTWHUB-->')
BLOCK = '\n'.join(out)

path = os.path.join(ROOT, PAGE)
s = io.open(path, encoding='utf-8').read()
s = re.sub(r'<!--MRTWHUB-->.*?<!--/MRTWHUB-->\s*', '', s, flags=re.S)
anchor = '<h2 style="color:#1B2A41;margin:16px 0 6px">مباريات دوري المرتبط سيدات</h2>'
if anchor not in s:
    sys.exit('anchor not found in %s' % PAGE)
s = s.replace(anchor, BLOCK + '\n' + anchor, 1)
# لينك الترتيب في روابط سريعة (لينك لصفحة موجودة، من غير أي تغيير في اللينكات القديمة)
q = '<h2>روابط سريعة</h2><p><a href="standings.html">كل الترتيب</a>'
qnew = ('<h2>روابط سريعة</h2><p><a href="%s">ترتيب المرتبط سيدات</a> · '
        '<a href="standings.html">كل الترتيب</a>' % STANDINGS)
if os.path.exists(os.path.join(ROOT, 'p', STANDINGS)) and q in s:
    s = s.replace(q, qnew, 1)
io.open(path, 'w', encoding='utf-8').write(s)
print('murtabit_women_hub_extra: teams %d, groups %d, matches %d, finished %d, scheduled %d'
      % (len(teams), len(groups), len(rows), fin, sch))
