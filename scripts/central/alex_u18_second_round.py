# -*- coding: utf-8 -*-
"""Alexandria U18 boys: second combined round (stage 269, group 295 'المراكز من الأول للرابع')
on s-alexandria-u18.html — standings table computed from the DB (first round carried over via
group_carry_over) plus the stage's match cards. Marker block, idempotent. Usage: alex_u18_second_round.py ROOT"""
import sqlite3, sys, re, html
sys.path.insert(0,'/tmp/central')
ROOT = sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E = html.escape
import match_card as MC; MC.load_coaches(); MC.load_stages()
import team_link as TL
db = sqlite3.connect('/tmp/central/multi_v3.db'); db.row_factory = sqlite3.Row
STAGE, GROUP, TID = 269, 295, 10
TH = 'border:1px solid #bbb;padding:4px;background:#eee'; TD = 'border:1px solid #bbb;padding:4px'
rows = db.execute("""select st.rank,tm.name_ar,st.played,st.wins,st.losses,st.pts from standings st
                     join teams tm on tm.id=st.team_id where st.group_id=? order by st.rank""",(GROUP,)).fetchall()
gname = db.execute("select name_ar from groups where id=?",(GROUP,)).fetchone()[0]
out = ['<!--A18S2--><div class="nw"><h2 style="color:#1B2A41;margin:14px 0 6px">تحت 18 ناشئين: الدورة المجمعة الثانية</h2>',
       '<p style="color:#666;font-size:13px">%s. الترتيب محسوب من نتائج الدورين (النتائج من ملف لجنة المسابقات)، بقاعدة الفوز بنقطتين والخسارة بنقطة.</p>' % E(gname)]
out.append('<div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr>'
           + ''.join('<th style="%s">%s</th>' % (TH,h) for h in ('#','الفريق','لعب','فوز','خسارة','النقاط'))
           + '</tr></thead><tbody>')
for r in rows:
    out.append('<tr>' + ''.join('<td style="%s">%s</td>' % (TD, E(str(v))) for v in (r['rank'],r['name_ar'],r['played'],r['wins'],r['losses'],r['pts'])) + '</tr>')
out.append('</tbody></table></div>')
slug = {r[0]:r[1] for r in db.execute("select id,slug from teams")}
ms = db.execute("""select m.id,m.match_date,m.match_time,m.team_a_id,ta.name_ar,m.team_b_id,tb.name_ar,v.name_ar,s.name_ar sname,m.score_a,m.score_b
                   from matches m join stages s on s.id=m.stage_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
                   left join venues v on v.id=m.venue_id where m.stage_id=? order by m.match_date,m.match_time""",(STAGE,)).fetchall()
out.append('<h3 style="color:#1B2A41;margin:12px 0 6px">مباريات الدورة المجمعة الثانية</h3>')
for m in ms:
    out.append(MC.card(m['sname'], m['match_date'], m['match_time'], m[4], TL.get(ROOT,TID,m['team_a_id'],slug.get(m['team_a_id'])),
                       m[6], TL.get(ROOT,TID,m['team_b_id'],slug.get(m['team_b_id'])), m[7], None, False, pref='',
                       score=None if m['score_a'] is None else (m['score_a'],m['score_b'],False), mid=m['id'], tids=(m['team_a_id'],m['team_b_id'])))
out.append('</div><!--/A18S2-->')
BLOCK = ''.join(out)
p = ROOT + '/p/s-alexandria-u18.html'
s = open(p, encoding='utf8').read()
if '<!--A18S2-->' in s:
    s = re.sub(r'<!--A18S2-->.*?<!--/A18S2-->', lambda m: BLOCK, s, flags=re.S); state='updated'
elif '<!--A18F-->' in s:
    s = s.replace('<!--A18F-->', BLOCK + '<!--A18F-->', 1); state='inserted'
else:
    raise SystemExit('no anchor')
open(p,'w',encoding='utf8').write(s)
print('s-alexandria-u18.html', state, 'standings rows', len(rows), 'matches', len(ms))
