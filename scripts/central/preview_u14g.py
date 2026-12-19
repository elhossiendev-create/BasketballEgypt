# -*- coding: utf-8 -*-
"""Preview of the new tournament-page design (status card + path bar + collapsible stages).
Builds p/preview-u14-girls.html from tournament 3 (Cairo U14 girls). Noindex, not linked.
"""
import sqlite3, io, re, html, os
from datetime import datetime
E = html.escape
DB = '/tmp/central/multi_v3.db'; R = '/tmp/gm'; TID = 3
db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
q = db.execute
AR_D = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
AR_M = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def adate(d):
    if not d: return ''
    y,m,dd = map(int, d.split('-')); dt = datetime(y,m,dd)
    return '%s %d %s %d' % (AR_D[dt.weekday()], dd, AR_M[m-1], y)

name = q("select name_ar from tournaments where id=?", (TID,)).fetchone()[0]
stages = q("""select s.id,s.name_ar,s.ordinal,(select count(*) from matches m where m.stage_id=s.id),
                     (select min(match_date) from matches m where m.stage_id=s.id),
                     (select max(match_date) from matches m where m.stage_id=s.id),
                     (select count(distinct team_id) from (select team_a_id team_id from matches where stage_id=s.id union select team_b_id from matches where stage_id=s.id))
              from stages s where s.tournament_id=? order by ((select min(match_date) from matches m2 where m2.stage_id=s.id) is null), 5""", (TID,)).fetchall()
stages = [s for s in stages if s[3] and s[0] != 275]  # 275 = standalone 'final' stage, not part of the path
teams = {r[0]: r[1] for r in q("select id,name_ar from teams")}
today = datetime.now().strftime('%Y-%m-%d')

def incomplete(sid):
    # a round-robin group is only finished when every team has faced each of the others at least once;
    # a stage whose later fixtures were never entered would otherwise look finished
    for g in q("select id from groups where stage_id=?", (sid,)):
        rows = q("select count(*) n from standings where group_id=?", (g[0],)).fetchone()['n']
        if not rows: continue
        mn = q("select min(played) m from standings where group_id=?", (g[0],)).fetchone()['m'] or 0
        if mn < rows - 1: return True
    return False


def status(s):
    a,b = s[4], s[5]
    fin = q("select count(*) c, sum(case when status='finished' then 1 else 0 end) f from matches where stage_id=?", (s[0],)).fetchone()
    if fin['c'] and fin['f'] == fin['c'] and not incomplete(s[0]): return ('انتهت', '#2e7d32')
    if a and b and b < today: return ('انتهت', '#2e7d32')
    if a and a <= today <= (b or a): return ('جارية', '#E8590C')
    return ('', '#6b7280')

def tlink(tid):
    r = q("select name_ar, slug from teams where id=?", (tid,)).fetchone()
    if not r: return '—'
    p = 't-%s.html' % (r['slug'] or '')
    if r['slug'] and os.path.exists(R+'/p/'+p):
        return '<a class="tl" href="%s">%s</a>' % (p, E(r['name_ar']))
    return E(r['name_ar'])

# leader: best record in the latest stage that has standings
leader = None
row = q("""select t.name_ar, st.wins, st.losses from standings st join teams t on t.id=st.team_id
           where st.group_id=(select id from groups where stage_id=219 and name_ar like '%١–٤%')
           order by st.pts desc, st.diff desc limit 1""").fetchone()
if row: leader = '%s (%d–%d)' % (row[0], row[1], row[2])

body = []
body.append('<div class="pv-card">')
body.append('<div class="pv-k"><span>البطولة</span><b>%s</b></div>' % E(name))
body.append('<div class="pv-k"><span>البطل</span><b>%s</b></div>' % E(leader or '—'))
body.append('<div class="pv-k"><span>آخر تحديث</span><b>%s</b></div>' % adate(today))
body.append('</div>')

PATH = [('الدور التمهيدي','st13','47 فريقًا · 8 مجموعات · 115 مباراة','يتأهل أول كل مجموعة (٨) لدوري السوبر، والثواني لفاصلة'),
        ('فاصلة الثواني','st15','8 فرق · 4 مباريات','الفائزون الأربعة يكملون دوري السوبر'),
        ('دوري السوبر','st16','12 فريقًا · مجموعتان × 6 · 30 مباراة','أول 4 من كل مجموعة إلى الدور قبل النهائي'),
        ('الدور قبل النهائي','st18','8 فرق · دوري من دور واحد · 28 مباراة','دوري واحد بين الـ8 بيحدد ترتيبهم وتقسيمهم'),
        ('الدور النهائي','st219','مجموعتان: المراكز ١–٤ والمراكز ٥–٨ · دورتان مجمعتان','البطل من مجموعة المراكز ١–٤'),
        ('النخبة: الدور التمهيدي','st17','35 فريقًا · 8 مجموعات · 60 مباراة','أول وثاني كل مجموعة إلى ربع النهائي (١٦ فريقًا)'),
        ('النخبة: ربع النهائي','st14','16 فريقًا · 8 مباريات','الفائزون إلى قبل النهائي'),
        ('النخبة: قبل النهائي','st287','8 فرق','الفائزون إلى النهائي'),
        ('النخبة: النهائي','st274','4 فرق','البطل')]
byst = {s[0]: s for s in stages}
body.append('<div class="pv-path">')
for lbl, sid, sub, adv in PATH:
    s = byst.get(int(sid[2:])) if sid else None
    col = status(s)[1] if s else '#6b7280'
    state = status(s)[0] if s else ''
    body.append('<a class="pv-step"%s style="border-color:%s"><b>%s</b><small>%s</small><i style="color:%s">%s</i><em style="font-style:normal;font-size:11px;color:#4b5563;margin-top:4px">%s</em></a>' % (' href="#%s"' % sid if sid else '', col, E(lbl), E(sub), col, state, E(adv)))
body.append('</div>')

for s in stages:
    lbl, col = status(s)
    adv = next((x[3] for x in PATH if x[1] == 'st%d' % s[0]), '')
    body.append('<details class="pv-stg"%s id="st%d"><summary><span>%s</span><small style="color:%s">%s · %d فريق · %d مباراة</small></summary>' % (' open' if s is stages[0] else '', s[0], E(s[1]), col, lbl, s[6], s[3]))
    if adv: body.append('<p class="pv-rule">%s</p>' % E(adv))
    # standings for this stage's groups
    for g in q("select id,name_ar from groups where stage_id=? order by ordinal", (s[0],)):
        rows = q("""select st.rank,t.name_ar,st.played,st.wins,st.losses,st.pf,st.pa,st.diff,st.pts
                    from standings st join teams t on t.id=st.team_id where st.group_id=? order by st.rank""", (g[0],)).fetchall()
        if not rows: continue
        body.append('<div class="pv-g"><h4>%s</h4><div class="tw"><table dir="rtl"><thead><tr><th>#</th><th>الفريق</th><th>لعب</th><th>فوز</th><th>خسارة</th><th>له</th><th>عليه</th><th>الفارق</th><th>نقاط</th></tr></thead><tbody>' % E(g[1]))
        for r in rows:
            cls = ' class="q"' if r['rank'] <= 4 else ''
            body.append('<tr%s><td>%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%+d</td><td><b>%d</b></td></tr>'
                        % (cls, r['rank'], E(r['name_ar']), r['played'], r['wins'], r['losses'], r['pf'], r['pa'], r['diff'], r['pts']))
        body.append('</tbody></table></div></div>')
    ms = q("""select id,match_date,match_time,score_a,score_b,status,team_a_id,team_b_id from matches
              where stage_id=? order by coalesce(match_date,'9999'),coalesce(match_time,'99:99')""", (s[0],)).fetchall()
    body.append('<div class="pv-ms">')
    for i,m in enumerate(ms):
        hide = ' style="display:none"' if i >= 6 else ''
        sc = ('<b>%d – %d</b>' % (m['score_a'], m['score_b'])) if m['score_a'] is not None else '<span class="vs">×</span>'
        body.append('<div class="pv-m"%s><small>%s%s</small><div>%s %s %s</div></div>' % (hide, adate(m['match_date']), (' · '+E(m['match_time'])) if m['match_time'] else '', tlink(m['team_a_id']), sc, tlink(m['team_b_id'])))
    body.append('</div>')
    if len(ms) > 6:
        body.append('<button class="pv-more" type="button">اعرض كل المباريات (%d)</button>' % len(ms))
    body.append('</details>')

CSS = """<style>
.pv-card{display:flex;gap:12px;flex-wrap:wrap;background:linear-gradient(90deg,#16233a,#22334f);color:#FFF4E8;border-radius:14px;padding:14px 16px;margin:10px 0 16px}
.pv-k{flex:1;min-width:140px}.pv-k span{display:block;font-size:12px;opacity:.75}.pv-k b{font-size:15px}
.pv-path{display:flex;gap:8px;overflow-x:auto;padding:4px 0 12px;scrollbar-width:thin}
.pv-step{flex:0 0 auto;display:flex;flex-direction:column;gap:2px;min-width:150px;border:2px solid #ccc;border-radius:12px;padding:8px 10px;text-decoration:none;color:#1B2A41;background:#fff}
.pv-step b{font-size:14px}.pv-step small{font-size:11px;color:#6b7280}.pv-step i{font-style:normal;font-size:11px;font-weight:700}
.pv-stg{border:1px solid #e5d5c2;border-radius:12px;margin:10px 0;background:#fff}
.pv-stg>summary{display:flex;justify-content:space-between;gap:10px;cursor:pointer;padding:12px 14px;font-weight:700}
.pv-stg>summary small{font-weight:400;font-size:12px}
.pv-g{padding:0 12px}
.pv-rule{margin:0 14px 10px;padding:8px 12px;border-radius:10px;background:#F4F7FB;color:#1B2A41;font-size:13px;font-weight:600}.pv-g h4{margin:10px 0 6px;font-size:14px;color:#1B2A41}
.pv-g table{width:100%;border-collapse:collapse;font-size:13px}.pv-g th,.pv-g td{border:1px solid #ddd;padding:4px 6px;text-align:center}
.pv-g tr.q{background:#eaf6ea}
.pv-ms{padding:6px 12px 12px}.pv-m{display:flex;justify-content:space-between;gap:8px;border-bottom:1px dashed #eee;padding:6px 0;font-size:13px}
.pv-m small{color:#6b7280;font-size:11px}.pv-more{margin:0 12px 14px;border:1.5px solid #E8590C;background:#fff;color:#E8590C;border-radius:999px;padding:8px 16px;font:inherit;font-weight:700;cursor:pointer}
@media(max-width:760px){.pv-path{flex-wrap:nowrap}.pv-step{min-width:130px}.pv-g .tw{display:block;overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch}.pv-g table{font-size:12px;min-width:0;width:100%}.pv-g th:nth-child(6),.pv-g td:nth-child(6),.pv-g th:nth-child(7),.pv-g td:nth-child(7),.pv-g th:nth-child(8),.pv-g td:nth-child(8){display:none}.pv-g th,.pv-g td{padding:3px 4px}.pv-ms .pv-m{flex-direction:column;gap:2px}}
</style>
<script>document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.pv-more');if(!b)return;var box=b.parentElement.querySelector('.pv-ms');box.querySelectorAll('.pv-m').forEach(function(m){m.style.display='flex'});b.remove();});</script>"""

src = io.open(R+'/p/c-u14-girls.html', encoding='utf-8').read()
i0 = src.find('<span id="results"></span>'); i1 = src.find('<!--SHR-->')
assert i0 > 0 and i1 > i0
out = src[:i0] + '<span id="results"></span>' + CSS + ''.join(body) + src[i1:]
out = re.sub(r'<title>.*?</title>', '<title>معاينة: %s | Egy Basketball</title>' % E(name), out, count=1, flags=re.S)
out = out.replace('</head>', '<meta name="robots" content="noindex,nofollow">\n<link rel="canonical" href="https://egybasketball.com/p/preview-u14-girls.html">\n</head>', 1)
io.open(R+'/p/preview-u14-girls.html','w',encoding='utf-8').write(out)
print('written p/preview-u14-girls.html', len(out), 'stages', len(stages))
