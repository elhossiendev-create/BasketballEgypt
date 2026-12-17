# -*- coding: utf-8 -*-
"""كروت ماتشات دوري المرتبط سيدات (/p/c-premier-women.html) من الداتابيز.

الصفحة دي مش بتتبني من سكربت، فالكروت كانت واقفة عند تاريخ البناء وسابت نتايج
مسجلة في الداتابيز برة الصفحة. السكربت ده بيعيد بناء قسم الماتشات من الداتابيز:
النتايج المسجلة بس (زي تصميم الصفحة الأصلي)، الأحدث الأول، والفريق صاحب النتيجة
الأعلى هو اللي بياخد ✓. أي وقت أو ملعب مش معروف بيتشال بدل ما يتكتب بداله كلمة.
Idempotent. Usage: murtabit_women_cards.py ROOT
"""
import datetime, html, io, os, re, sqlite3, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
TID = 87
PAGE = 'p/c-premier-women.html'
E = html.escape
MO = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو', 7: 'يوليو', 8: 'أغسطس',
      9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
AR_D = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_H2 = '<h2 style="color:#1B2A41;margin:16px 0 6px">مباريات دوري المرتبط سيدات</h2>'
SAFETY = '<p style="background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:12px 0">'


def adate(d):
    if not d:
        return ''
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)


def atime(t):
    if not t:
        return ''
    h, mm = t.split(':')[:2]
    h = int(h)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mm, 'م' if h >= 12 else 'ص')


path = os.path.join(ROOT, PAGE)
s = io.open(path, encoding='utf-8').read()

# team name -> existing team page on this page (harvested, never guessed)
LINKS = {}
for a in re.finditer(r'<a[^>]*href="((?:t-|tm-|club-)[^"]*\.html)"[^>]*>(.*?)</a>', s, flags=re.S):
    nm = html.unescape(re.sub(r'<[^>]+>', '', a.group(2))).strip()
    LINKS.setdefault(nm, a.group(1))

db = sqlite3.connect(DB)
db.row_factory = sqlite3.Row
rows = [dict(r) for r in db.execute("""
    SELECT m.id, m.match_date, m.match_time, m.status, m.score_a, m.score_b, m.is_walkover,
           st.name_ar stage, ta.name_ar a, tb.name_ar b, v.name_ar venue, v.map_url
      FROM matches m
      JOIN teams ta ON ta.id = m.team_a_id JOIN teams tb ON tb.id = m.team_b_id
      LEFT JOIN stages st ON st.id = m.stage_id
      LEFT JOIN venues v ON v.id = m.venue_id
     WHERE m.tournament_id = ? AND m.status IN ('finished','scheduled')""", (TID,))]
fin_rows = [r for r in rows if r['status'] == 'finished']
up_rows = [r for r in rows if r['status'] != 'finished']
fin_rows.sort(key=lambda r: (r['match_date'] or '', r['match_time'] or ''), reverse=True)
up_rows.sort(key=lambda r: (r['match_date'] or '', r['match_time'] or ''))
rows = fin_rows + up_rows


def team(nm, score, other):
    lab = E(nm)
    href = LINKS.get(nm)
    if href:
        lab = '<a class="tl" href="%s">%s</a>' % (href, lab)
    cls = 'tb win' if score > other else 'tb'
    chk = '<i class="wchk">✓</i>' if score > other else ''
    return '<span class="%s">%s<b class="sv">%d</b>%s</span>' % (cls, lab, score, chk)


out = ['<!--MRTWCARDS-->']
for r in rows:
    mid = r['id']
    rel = 'm-%d.html' % mid
    title = ' — '.join(x for x in [r['stage'] or '', adate(r['match_date'])] if x)
    head = ('<a href="%s">%s</a>' % (rel, E(title))) if os.path.exists(os.path.join(ROOT, 'p', rel)) else E(title)
    if r['status'] != 'finished':
        meta = ['<span class="fin">قادمة</span>']
    else:
        meta = ['<span class="fin">انتهت</span>' if r['score_a'] is not None
                else '<span class="fin">انتهت — النتيجة مش متاحة</span>']
    if r['match_time']:
        meta.append(atime(r['match_time']))
    if r['venue']:
        if r['map_url']:
            meta.append('📍 %s <a class="mp" href="%s" target="_blank" rel="noopener">الموقع على الخريطة</a>'
                        % (E(r['venue']), E(r['map_url'])))
        else:
            meta.append('📍 ' + E(r['venue']))
    if r['is_walkover']:
        meta.append('فوز بالانسحاب')
    if r['score_a'] is None or r['status'] != 'finished':
        vs = '<span class="tb">%s</span> × <span class="tb">%s</span>' % (
            ('<a class="tl" href="%s">%s</a>' % (LINKS[r['a']], E(r['a']))) if r['a'] in LINKS else E(r['a']),
            ('<a class="tl" href="%s">%s</a>' % (LINKS[r['b']], E(r['b']))) if r['b'] in LINKS else E(r['b']))
    else:
        vs = '%s<span class="vsm">–</span>%s' % (team(r['a'], r['score_a'], r['score_b']),
                                                 team(r['b'], r['score_b'], r['score_a']))
    out.append('<div class="mc%s" data-mu="%s"><small>%s</small><div class="vs">%s</div>'
               '<small>%s</small></div>' % ('' if r['status'] != 'finished' else ' done', rel, head, vs, ' | '.join(meta)))
out.append('<!--/MRTWCARDS-->')
BLOCK = ''.join(out)

# replace between the matches h2 and the safety note (or the closing block)
s = re.sub(r'<!--MRTWCARDS-->.*?<!--/MRTWCARDS-->', '', s, flags=re.S)
i = s.find(AR_H2)
if i < 0:
    sys.exit('matches h2 not found in %s' % PAGE)
j = s.find(SAFETY, i)
if j < 0:
    sys.exit('safety paragraph not found in %s' % PAGE)
s = s[:i + len(AR_H2)] + BLOCK + s[j:]
io.open(path, 'w', encoding='utf-8').write(s)
print('murtabit_women_cards: %d finished cards, %d team links' % (len(rows), len(LINKS)))
