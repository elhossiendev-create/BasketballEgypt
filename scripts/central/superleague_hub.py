# -*- coding: utf-8 -*-
"""Hub page for the men's Super League 2026/27: one main page for the competition.

It aggregates, it does not merge: a summary of the system, a compact table for each group,
the latest results and the next matches of each group, and a clear link to each group's full
schedule page (the group pages stay the reference for the round-by-round tables).

The hub is the existing competition page p/egyptian-basketball-superleague-men-2026-2027.html —
it is already indexed and linked, so the data block is injected into it instead of creating a
second competing page. Data comes from the DB only. Idempotent.
Usage: superleague_hub.py [ROOT]
"""
import datetime, html, io, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import own_ld

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'
SITE = 'https://egybasketball.com'
PAGE = 'egyptian-basketball-superleague-men-2026-2027'
CANON = '%s/p/%s.html' % (SITE, PAGE)
G1 = 'super-league-men-group1-2026-2027'
G2 = 'super-league-men-placement-2026-2027'
NEWS = 'news-super-league-2026-27-start'
TID = 132
E = html.escape

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rule = dict(c.execute('SELECT * FROM scoring_rules LIMIT 1').fetchone())
WIN, LOSS = rule['win_pts'], rule['loss_pts']

MO = {1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
AR_D = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def fd(d):
    dt = datetime.date.fromisoformat(d)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dt.day, MO[dt.month], dt.year)
def ft(t):
    if not t: return ''
    h, mm = t.split(':')[:2]; h = int(h)
    return '%d:%s %s' % (h - 12 if h > 12 else (12 if h == 0 else h), mm, 'م' if h >= 12 else 'ص')

def group(stage):
    ms = [dict(r) for r in c.execute("""SELECT m.id,m.match_date,m.match_time,m.round_no,m.status,m.score_a,m.score_b,
            ta.id ta,tb.id tb,ta.name_ar a,ta.slug sa,tb.name_ar b,tb.slug sb
        FROM matches m JOIN teams ta ON ta.id=m.team_a_id JOIN teams tb ON tb.id=m.team_b_id
        WHERE m.tournament_id=? AND m.stage_id=? AND m.status!='cancelled'
        ORDER BY COALESCE(m.round_no,999), m.match_date, m.match_time, m.id""", (TID, stage))]
    rec = {}
    for r in ms:
        for tid, nm, sl in ((r['ta'], r['a'], r['sa']), (r['tb'], r['b'], r['sb'])):
            rec.setdefault(tid, dict(name=nm, slug=sl, p=0, w=0, l=0, pts=0, pf=0, pa=0))
        if r['status'] == 'finished' and r['score_a'] is not None:
            A, B = rec[r['ta']], rec[r['tb']]
            A['p'] += 1; B['p'] += 1; A['pf'] += r['score_a']; A['pa'] += r['score_b']
            B['pf'] += r['score_b']; B['pa'] += r['score_a']
            if r['score_a'] > r['score_b']: A['w'] += 1; B['l'] += 1
            else: B['w'] += 1; A['l'] += 1
    for v in rec.values():
        v['pts'] = v['w'] * WIN + v['l'] * LOSS
        v['diff'] = v['pf'] - v['pa']
    order = sorted(rec.values(), key=lambda v: (-v['pts'], -v['diff'], -v['pf'], v['name']))
    played = [r for r in ms if r['status'] == 'finished' and r['score_a'] is not None]
    nxt = [r for r in ms if r['status'] == 'scheduled'][:5]
    return ms, order, played, nxt

def tlink(slug, name):
    return '<a href="t-%s.html">%s</a>' % (E(slug), E(name))

def block(title, stage, slug, other_label):
    ms, order, played, nxt = group(stage)
    h = ['<h2 style="font-size:20px;color:#1B2A41;margin:26px 0 8px">%s</h2>' % E(title)]
    h.append('<p style="margin:0 0 8px;font-size:15px;line-height:1.9">%d ماتش في 14 جولة بين 8 فرق — '
             '<a href="%s.html"><b>الجدول الكامل %s</b></a> (ترتيب، جولات، نتائج، مواعيد).</p>'
             % (len(ms), slug, E(other_label)))
    h.append('<p style="margin:0 0 8px;font-size:14.5px;line-height:2">أندية المجموعة: '
             + ' · '.join(tlink(v['slug'], v['name']) for v in sorted(order, key=lambda x: x['name'])) + '</p>')
    h.append('<div style="overflow-x:auto"><table class="stt"><thead><tr><th>#</th><th>الفريق</th><th>لعب</th>'
             '<th>فاز</th><th>خسر</th><th>له</th><th>عليه</th><th>الفارق</th><th>النقاط</th></tr></thead><tbody>')
    for i, v in enumerate(order, 1):
        h.append('<tr><td>%d</td><td class="t">%s</td><td>%d</td><td>%d</td><td>%d</td>'
                 '<td>%d</td><td>%d</td><td>\u200e%+d\u200e</td><td class="pt">%d</td></tr>'
                 % (i, tlink(v['slug'], v['name']), v['p'], v['w'], v['l'], v['pf'], v['pa'], v['diff'], v['pts']))
    h.append('</tbody></table></div>')
    h.append('<h3 style="font-size:16px;color:#E8590C;margin:16px 0 4px">آخر النتائج</h3>')
    if played:
        h.append('<ul class="fx">')
        for r in sorted(played, key=lambda r: (r['match_date'], r['match_time'] or ''), reverse=True)[:5]:
            ts = '<span class="tm">%s</span> ' % E(ft(r['match_time'])) if r['match_time'] else ''
            h.append('<li>%s<a href="m-%d.html">%s \u200e%d – %d\u200e %s</a></li>'
                     % (ts, r['id'], E(r['a']), r['score_a'], r['score_b'], E(r['b'])))
        h.append('</ul>')
    else:
        h.append('<p style="margin:0 0 8px;font-size:14.5px;color:#B54708">لسه مفيش نتائج مسجلة في المجموعة — '
                 'أول ماتش %s.</p>' % E(fd(ms[0]['match_date']) if ms else ''))
    h.append('<h3 style="font-size:16px;color:#E8590C;margin:16px 0 4px">المباريات القادمة</h3><ul class="fx">')
    for r in nxt:
        ts = '<span class="tm">%s</span> ' % E(ft(r['match_time'])) if r['match_time'] else ''
        h.append('<li>%s<a href="m-%d.html">%s × %s</a> <span class="br">%s</span></li>'
                 % (ts, r['id'], E(r['a']), E(r['b']), E(fd(r['match_date']))))
    h.append('</ul>')
    return ''.join(h), ms, played

DATA = ['<!--HUBDATA-->']
DATA.append('<h2 style="font-size:20px;color:#1B2A41;margin:24px 0 8px">دوري السوبر في أرقام</h2>')
DATA.append('<ul style="line-height:2;font-size:15px"><li>16 فريقًا في مجموعتين، 8 فرق في كل مجموعة.</li>'
            '<li>14 جولة لكل مجموعة و56 ماتش في كل مجموعة — 112 ماتش في البطولة.</li>'
            '<li>من 18 ديسمبر 2026 إلى 1 فبراير 2027.</li>'
            '<li>فوز بنقطتين وخسارة بنقطة واحدة، والترتيب بالنقاط ثم الفارق.</li></ul>')
b1, ms1, played1 = block('المجموعة الأولى — الترتيب وأحدث النتائج', 279, G1, 'للمجموعة الأولى')
b2, ms2, played2 = block('المجموعة الثانية — الترتيب وأحدث النتائج', 278, G2, 'للمجموعة الثانية')
DATA.append(b1); DATA.append(b2)
DATA.append('<h2 style="font-size:20px;color:#1B2A41;margin:26px 0 8px">بعد المرحلة الترتيبية: نظام دور الثمانية</h2>')
DATA.append('<p style="margin:0 0 8px;font-size:15px;line-height:1.9">وفقًا لما ورد في <b>بيان الاتحاد المصري لكرة السلة '
            'المنشور بتاريخ 8 أكتوبر 2026</b> عن نظام موسم 2026–2027: تُقام مواجهات <b>دور الثمانية</b> بنظام الأفضل من '
            '٣ مباريات (Best of 3)، ويستضيف الفريق الأعلى ترتيبًا المباراة الأولى والثالثة إذا احتاجت المواجهة إليهما. '
            'الفائزون يتأهلون إلى نصف النهائي للمنافسة على اللقب والمراكز الأربعة الأولى، والخاسرون يتنافسون على المراكز '
            'من التاسع إلى السادس عشر حتى تحديد مركز الهبوط. <b>مواعيد وصالات أدوار خروج المغلوب  بعد</b> '
            '— الصفحة هتتحدث أول ما تُنشر.</p>')
DATA.append('<p style="margin:18px 0;font-size:15px;line-height:1.9;background:#FFF7F1;border:2px solid #E8590C;'
            'border-radius:12px;padding:12px 14px">📊 الجدول الكامل لكل مجموعة على صفحاتها: '
            '<a href="%s.html"><b>جدول مباريات المجموعة الأولى</b></a> · '
            '<a href="%s.html"><b>جدول مباريات المجموعة الثانية</b></a>.<br>'
            'وتغطية الخبر الافتتاحي: <a href="%s.html">دوري السوبر المصري لكرة السلة ينطلق الجمعة.. 112 مباراة '
            'تشعل صراع الكبار</a>.</p>' % (G1, G2, NEWS))
DATA.append('<!--/HUBDATA-->')
BLOCK_HTML = ''.join(DATA)

path = '%s/p/%s.html' % (ROOT, PAGE)
s = io.open(path, encoding='utf-8').read()
s = re.sub(r'<!--HUBDATA-->.*?<!--/HUBDATA-->', '', s, flags=re.S)
anchor = '<h2 style="font-size:20px;color:#1B2A41;margin:20px 0 6px">إزاي تتابع</h2>'
assert anchor in s, 'hub anchor not found'
s = s.replace(anchor, BLOCK_HTML + anchor, 1)

TITLE = 'دوري أليانز — الدوري الممتاز رجال 2026–2027: المجموعات والنتائج والترتيب'
DESC = ('دوري أليانز — الدوري الممتاز رجال 2026–2027: 16 فريقًا في مجموعتين، ترتيب كل مجموعة، آخر النتائج، '
        'المباريات القادمة، ولينك جدول المباريات الكامل لكل مجموعة. البطولة دي هي نفسها اللي بتتسمى '
        'الدوري الممتاز لكرة السلة ودوري اليانز لكرة السلة والدوري التمهيدي.')
ALIAS_LINE = '<p class="also" style="margin:6px 0 10px;font-size:14px;color:#555">يُعرف أيضاً بـ: الدوري الممتاز لكرة السلة، دوري السوبر لكرة السلة، دوري اليانز لكرة السلة.</p>'
ALT_JSON = '["الدوري الممتاز لكرة السلة", "دوري السوبر لكرة السلة", "دوري اليانز لكرة السلة", "الدوري التمهيدي لكرة السلة", "دوري السوبر المصري"]'
s = re.sub(r"(<h1[^>]*>)(.*?)(</h1>)",
           lambda m: m.group(1) + '\n' + E(TITLE) + '\n' + m.group(3) + ALIAS_LINE, s, count=1, flags=re.S)
# keep a single alias paragraph even after many re-runs
s = re.sub(r'(<p class="also"[^>]*>.*?</p>)(?:\s*<p class="also"[^>]*>.*?</p>)+', r'\1', s, flags=re.S)
s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s | Egy Basketball</title>' % E(TITLE), s, count=1, flags=re.S)
s = re.sub(r'<meta[^>]*name="description"[^>]*>', lambda m: '<meta name="description" content="%s">' % E(DESC), s, count=1)
s = re.sub(r'<link rel="canonical"[^>]*>', lambda m: '<link rel="canonical" href="%s">' % CANON, s, count=1)
s = re.sub(r'<meta[^>]*property="og:url"[^>]*>', lambda m: '<meta property="og:url" content="%s">' % CANON, s, count=1)
s = re.sub(r'<meta[^>]*property="og:title"[^>]*>', lambda m: '<meta property="og:title" content="%s">' % E(TITLE), s, count=1)
s = re.sub(r'<meta[^>]*property="og:description"[^>]*>', lambda m: '<meta property="og:description" content="%s">' % E(DESC), s, count=1)
s = re.sub(r'<meta[^>]*name="twitter:title"[^>]*>', lambda m: '<meta name="twitter:title" content="%s">' % E(TITLE), s, count=1)
s = re.sub(r'<meta[^>]*name="twitter:description"[^>]*>', lambda m: '<meta name="twitter:description" content="%s">' % E(DESC), s, count=1)
if 'rel="canonical"' not in s:
    s = s.replace('</head>', '<link rel="canonical" href="%s">' % CANON, 1)
LD = own_ld(CANON, TITLE, DESC, [('الرئيسية', SITE + '/'), ('البطولات', SITE + '/p/tournaments.html'), (TITLE, CANON)], lang='ar')
LD = LD.replace('"@type": "WebPage",', '"@type": "WebPage", "alternateName": ' + ALT_JSON + ',', 1)
s = s.replace('</head>', LD + '</head>', 1)
io.open(path, 'w', encoding='utf-8').write(s)
print('hub updated: p/%s.html — group2 %d matches, group1 %d matches' % (PAGE, len(ms2), len(ms1)))
