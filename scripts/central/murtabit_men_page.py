# -*- coding: utf-8 -*-
"""Rebuild the men's Murtabit page p/c-premier-men.html from the database, round by round.

Owner decisions 20 Dec 2026:
  * drop the «دوري أليانز الممتاز رجال» blocks pasted into this page («مش بتاعتها»);
  * no group tables and no standings until the official group list arrives («شيل جداول المجموعات الغلط»);
  * every match under its round: الدور التمهيدي / دور الـ8 / قبل النهائي / الدور النهائي / تحديد المراكز.
Every number and every round comes from the matches + stages tables; empty rounds are skipped.
Usage: murtabit_men_page.py [ROOT]
"""
import datetime, html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID = 53
E = lambda s: html.escape(str(s or ''), quote=False)
AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
ORDER = ['الدور التمهيدي', 'مباريات الأفضلية', 'دور الثمانية', 'قبل النهائي', 'الدور النهائي', 'الفاصلة', 'تحديد المراكز']

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
teams = {r['id']: dict(r) for r in db.execute("select id, name_ar, slug from teams")}


def slug(tid):
    t = teams.get(tid) or {}
    return t.get('slug') or ('tm-%05d' % tid)


def tlink(tid):
    return '<a class="tl" href="t-%s.html">%s</a>' % (slug(tid), E((teams.get(tid) or {}).get('name_ar', '?')))


def fdate(d):
    y, m, dd = map(int, d.split('-'))
    return '%s %d %s %d' % (AR_D[datetime.date(y, m, dd).weekday()], dd, AR_M[m - 1], y)


def ttime(t):
    if not t:
        return ''
    h, mi = t[:5].split(':')
    h = int(h)
    return '%d:%s %s' % (h % 12 or 12, mi, 'ص' if h < 12 else 'م')


rows = [dict(r) for r in db.execute("""select id, match_date, match_time, stage_id, team_a_id, team_b_id,
        score_a, score_b, status, is_walkover from matches where tournament_id=?""", (TID,))]
stages = {r['id']: dict(r) for r in db.execute("select id, name_ar, ordinal from stages where tournament_id=?", (TID,))}
by_stage = {}
for r in rows:
    by_stage.setdefault(r['stage_id'], []).append(r)
for lst in by_stage.values():
    lst.sort(key=lambda r: (r['match_date'], r['match_time'] or '99:99', r['id']))

finished = [r for r in rows if r['status'] == 'finished' and r['score_a'] is not None]
last = max((r['match_date'] for r in finished), default='')

out = []
out.append('<h2 style="color:#1B2A41;margin:16px 0 6px">مراحل دوري المرتبط رجال</h2>')
out.append('<p>دوري المرتبط رجال 2026/2027 بيتلعب بـ16 فريق في أربع مجموعات، كل مجموعة أربع فرق، '
           'الدور التمهيدي ذهاب وإياب جوه المجموعة. بعده مباريات الأفضلية (تاني كل مجموعة مع تالت مجموعة '
           'تانية، ذهاب وإياب)، ثم دور الثمانية في مجموعتين من أربع فرق، وقبل النهائي، والنهائي ذهاب وإياب '
           'ومعاه مباراة فاصلة لو احتاجت. كل ماتش تحت مرحلته، والنتايج من منصة الاتحاد الرسمية.</p>')
out.append('<p style="font-size:14px;color:#3a3a3a">مجموعات الدور التمهيدي: '
           '<b>مجموعة الأهلي</b>: الأهلي، أصحاب الجياد، بتروجيت، القناة · '
           '<b>مجموعة سموحة</b>: سموحة، المصرية للاتصالات، هليوبوليس، الزهور · '
           '<b>مجموعة الزمالك</b>: الزمالك، الجزيرة، الأوليمبي، ألعاب دمنهور · '
           '<b>مجموعة الاتحاد</b>: الاتحاد السكندري، سبورتنج، الجيش، الصيد.</p>')

def stage_key(name):
    return ORDER.index(name) if name in ORDER else 99

for sid in sorted(by_stage, key=lambda s: (stage_key(stages.get(s, {}).get('name_ar', '')), stages.get(s, {}).get('ordinal') or 0)):
    st = stages.get(sid, {})
    lst = by_stage[sid]
    out.append('<h3 style="color:#1B2A41;margin:18px 0 6px">%s <span style="font-weight:400;font-size:14px;color:#5A6A80">(%d ماتش)</span></h3>'
               % (E(st.get('name_ar', '')), len(lst)))
    for r in lst:
        a, b, sa, sb = r['team_a_id'], r['team_b_id'], r['score_a'], r['score_b']
        win_a = r['status'] == 'finished' and sa is not None and sa > sb
        win_b = r['status'] == 'finished' and sa is not None and sb > sa
        meta = ['<span class="fin">انتهت</span>'] if r['status'] == 'finished' else []
        if r['match_time']:
            meta.append(ttime(r['match_time']))
        out.append(
            '<div class="mc done" data-mu="m-%d.html"><small><a href="m-%d.html">%s | %s</a></small>'
            '<div class="vs"><span class="tb%s"><a class="tl" href="t-%s.html">%s</a><b class="sv">%s</b>%s</span>'
            '<span class="vsm">–</span>'
            '<span class="tb%s"><a class="tl" href="t-%s.html">%s</a><b class="sv">%s</b>%s</span></div>'
            '<small>%s</small></div>'
            % (r['id'], r['id'], E(st.get('name_ar', '')), fdate(r['match_date']),
               ' win' if win_a else '', slug(a), E((teams.get(a) or {}).get('name_ar', '')), '' if sa is None else sa,
               '<i class="wchk">✓</i>' if win_a else '',
               ' win' if win_b else '', slug(b), E((teams.get(b) or {}).get('name_ar', '')), '' if sb is None else sb,
               '<i class="wchk">✓</i>' if win_b else '',
               ' | '.join(meta)))

out.append('<p style="margin:14px 0"><a href="results.html">كل النتائج</a> · '
           '<a href="standings.html">كل الترتيب</a> · <a href="tournaments.html">كل البطولات</a></p>')
if last:
    y, m, dd = map(int, last.split('-'))
    out.append('<p class="dt" style="margin:14px 0;font-size:13px;color:#6b7280">آخر تحديث للبيانات: '
               '%s %d %s %d — %d نتيجة مسجلة على الصفحة.</p>'
               % (AR_D[datetime.date(y, m, dd).weekday()], dd, AR_M[m - 1], y, len(finished)))
block = '\n'.join(out)

p = os.path.join(ROOT, 'p/c-premier-men.html')
s = io.open(p, encoding='utf-8').read()
i = s.find('مجموعات دوري أليانز الممتاز رجال')
if i < 0:
    i = s.find('مراحل دوري المرتبط رجال')
if i < 0:
    i = s.find('مجموعات دوري المرتبط رجال')
start = s.rfind('<h2', 0, i)
end = s.find('<h2>روابط سريعة</h2>')
assert start > 0 and end > start, 'section bounds not found (%s, %s)' % (start, end)
s = s[:start] + block + '\n' + s[end:]

# meta description: the page no longer carries a table
s = re.sub(r'(<meta data-seo="1" name="description" content=")[^"]*(")',
           r'\1نتائج مباريات دوري المرتبط رجال موسم 2026/2027 في كرة السلة المصرية، مرحلة مرحلة: الدور التمهيدي والأدوار الإقصائية، مع مواعيد ونتايج كل ماتش.\2', s)
s = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',
           r'\1نتائج مباريات دوري المرتبط رجال موسم 2026/2027 في كرة السلة المصرية، مرحلة مرحلة: الدور التمهيدي والأدوار الإقصائية، مع مواعيد ونتايج كل ماتش.\2', s)
s = re.sub(r'(<meta property="og:description" data-seo="1" content=")[^"]*(")',
           r'\1نتائج مباريات دوري المرتبط رجال موسم 2026/2027 في كرة السلة المصرية، مرحلة مرحلة: الدور التمهيدي والأدوار الإقصائية، مع مواعيد ونتايج كل ماتش.\2', s)

# JSON-LD item list: every match of the tournament
items = ','.join('{"@type": "ListItem", "position": %d, "url": "https://egybasketball.com/p/m-%d.html"}'
                 % (n, r['id']) for n, r in enumerate(sorted(rows, key=lambda r: (r['match_date'], r['id'])), 1))
s = re.sub(r'\{"@context": "https://schema.org", "@type": "ItemList", "name": "مباريات دوري المرتبط رجال".*?\}\]\}',
           '{"@context": "https://schema.org", "@type": "ItemList", "name": "مباريات دوري المرتبط رجال", '
           '"itemListElement": [%s]}' % items, s, flags=re.S)
io.open(p, 'w', encoding='utf-8').write(s)
print('murtabit_men_page: matches=%d stages=%s wrote p/c-premier-men.html'
      % (len(rows), {stages.get(k, {}).get('name_ar'): len(v) for k, v in by_stage.items()}))
