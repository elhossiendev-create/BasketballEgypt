# -*- coding: utf-8 -*-
"""Coach profile: كابتن عبدالله عز — مدير فني فريق مصر للبترول ناشئات تحت ١٨ (٢٠٢٦/٢٧).

Owner via Main (26 Dec 2026): register the coach, link him to team 17 (مصر للبترول) for the
2026/27 season, and give him a page like the other coaches. The المصرية للاتصالات side is
deliberately NOT recorded: the owner is not sure about that team's record yet.

Writes: coaches row, coach_assignments row, p/coach-abdullah-ezz.html (cloned from the coach shell).
Usage: coach_abdullah_ezz.py [ROOT]
"""
import datetime, io, re, sqlite3, sys

ROOT = next((a for a in sys.argv[1:] if a.startswith('/')), '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SLUG = 'coach-abdullah-ezz.html'
NAME = 'عبدالله عز'
HON = 'كابتن'
TEAM_ID = 17          # مصر للبترول
TOURNAMENT_ID = 11    # منطقة القاهرة ناشئات تحت 18 سنة
SEASON_ID = 1         # 2026/2027
ROLE = 'مدير فني'
TODAY = datetime.date.today().isoformat()
SITE = 'https://egybasketball.com'
E = lambda s: (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

db = sqlite3.connect(DB)
cur = db.cursor()

row = cur.execute("select id from coaches where name=? and profile_slug=?", (NAME, SLUG)).fetchone()
if row:
    cid = row[0]
    cur.execute("update coaches set honorific=?, profile_slug=?, source_kind='owner', fetched_at=? where id=?",
                (HON, SLUG, TODAY, cid))
else:
    cur.execute("""insert into coaches (name, honorific, profile_slug, source_url, source_kind, fetched_at, note)
                   values (?,?,?,?,'owner',?,?)""",
                (NAME, HON, SLUG, SITE + '/p/' + SLUG, TODAY, 'المالك عبر Main — ٢٦ ديسمبر ٢٠٢٦'))
    cid = cur.lastrowid
print('coach id', cid)

hit = cur.execute("""select id from coach_assignments where coach_id=? and team_id=? and tournament_id=?
                     and role=?""", (cid, TEAM_ID, TOURNAMENT_ID, ROLE)).fetchone()
if not hit:
    cur.execute("""insert into coach_assignments (coach_id, team_id, role, season_id, is_current, source_url,
                                                 source_kind, fetched_at, note, tournament_id)
                   values (?,?,?,?,1,?,'owner',?,?,?)""",
                (cid, TEAM_ID, ROLE, SEASON_ID, SITE + '/p/' + SLUG, TODAY,
                 'المالك عبر Main — ٢٦ ديسمبر ٢٠٢٦', TOURNAMENT_ID))
    print('assignment added')
else:
    print('assignment already there')
db.commit()

# ---- page ---------------------------------------------------------------------------------
rows = cur.execute("""select m.id, m.match_date, m.score_a, m.score_b, ta.name_ar, tb.name_ar, s.name_ar, v.name_ar
                      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                      left join stages s on s.id=m.stage_id left join venues v on v.id=m.venue_id
                      where m.tournament_id=? and (m.team_a_id=? or m.team_b_id=?)
                        and s.name_ar in ('الدورة المجمعة الأولى','الدورة المجمعة الثانية',
                                          'النهائي وتحديد المركز الثالث')
                      order by m.match_date, m.id""", (TOURNAMENT_ID, TEAM_ID, TEAM_ID)).fetchall()
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو',
      8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
trs = []
for mid, d, sa, sb, na, nb, stage, ven in rows:
    dt = datetime.date.fromisoformat(d)
    home = na == 'مصر للبترول'
    mine, theirs = (sa, sb) if home else (sb, sa)
    opp = nb if home else na
    res = '' if mine is None else ('فوز' if mine > theirs else 'خسارة')
    trs.append('<tr><td>%d %s</td><td>%s</td><td><a href="m-%d.html">%s %s–%s %s</a></td><td>%s</td><td>%s</td></tr>'
               % (dt.day, MO[dt.month], E(stage or ''), mid, E(opp), mine, theirs, 'مصر للبترول',
                  res, E(ven or '')))

body = (
    '<style data-ng="1">.cb{width:100%;border-collapse:collapse;font-size:14px}.cb th,.cb td{border:1px solid #e5d5c2;padding:6px;text-align:center}'
    '.cb th{background:#FFF3EA}.kb{background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:12px 14px;margin:12px 0}</style>'
    '<div class="kb"><b>مدير فني</b> — مصر للبترول، ناشئات تحت ١٨ (منطقة القاهرة) موسم ٢٠٢٦/٢٠٢٧.</div>'
    '<h2>الفريق</h2>'
    '<p><a href="t-tm-00017.html">مصر للبترول</a> — <a href="st-321.html">النهائي وتحديد المركز الثالث</a> '
    'في <a href="t-tm-00011.html">بطولة منطقة القاهرة ناشئات تحت ١٨</a>.</p>'
    '<h2>المركز الثالث (برونزية) — نهائيات منطقة القاهرة</h2>'
    '<p>فوز على هليوبوليس ٦٧–٥٩ في ٢٥ ديسمبر ٢٠٢٦ على صالة ٤ باستاد القاهرة الدولي — '
    '<a href="m-5805.html">صفحة المباراة</a>.</p>'
    '<h2>مباريات الفريق في الدورتين المجمعتين</h2>'
    '<div style="overflow-x:auto"><table class="cb"><thead><tr><th>التاريخ</th><th>المرحلة</th><th>النتيجة</th><th></th><th>الملعب</th></tr></thead><tbody>'
    + ''.join(trs) + '</tbody></table></div>'
    '<p style="font-size:13px;color:#777">النتائج من قاعدة بيانات الموقع (كشوف لجنة الإحصاء الرسمية).</p>'
    '<p><a href="coaches.html">كل المدربين</a> | <a href="../index.html">الرئيسية</a></p>'
)

shell = io.open(ROOT + '/p/coach-ali-samir.html', encoding='utf8').read()
i = shell.find("<div class='post-body entry-content float-container'")
j = shell.find("<div class='post-bottom'", i)
m_by = re.search(r'<!--BY-->.*?<!--/BY-->', shell[i:j], re.S)
by = m_by.group(0) if m_by else ''
page = shell[:i] + "<div class='post-body entry-content float-container'>" + by + body + shell[j:]

title = 'كابتن عبدالله عز: مدير فني مصر للبترول ناشئات تحت ١٨ | Egy Basketball'
desc = 'كابتن عبدالله عز، مدير فني فريق مصر للبترول ناشئات تحت ١٨ في منطقة القاهرة موسم ٢٠٢٦/٢٠٢٧، والمركز الثالث (برونزية) في النهائيات.'
page = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, page, count=1, flags=re.S)
page = re.sub(r'(name="description" content=")[^"]*', lambda m: m.group(1) + desc, page, count=1)
page = re.sub(r'(property="og:title" content=")[^"]*', lambda m: m.group(1) + title.replace('"', '&quot;'), page, count=1)
page = re.sub(r'(property="og:description" content=")[^"]*', lambda m: m.group(1) + desc.replace('"', '&quot;'), page, count=1)
page = re.sub(r'(name="twitter:title" content=")[^"]*', lambda m: m.group(1) + title.replace('"', '&quot;'), page, count=1)
page = re.sub(r'(name="twitter:description" content=")[^"]*', lambda m: m.group(1) + desc.replace('"', '&quot;'), page, count=1)
page = re.sub(r'<link rel="canonical" href="[^"]*"', '<link rel="canonical" href="%s/p/%s"' % (SITE, SLUG), page, count=1)
page = re.sub(r'(property="og:url" content=")[^"]*', lambda m: m.group(1) + '%s/p/%s' % (SITE, SLUG), page, count=1)
page = page.replace('og-coach-ali-samir.jpg', 'og-default-ar.jpg')
page = re.sub(r"(<h1 class='post-title entry-title'>).*?(</h1>)",
              lambda m: m.group(1) + 'كابتن عبدالله عز: مدير فني' + m.group(2), page, count=1, flags=re.S)

io.open(ROOT + '/p/' + SLUG, 'w', encoding='utf8').write(page)
print('page written', SLUG, len(page), '| matches listed', len(trs))
