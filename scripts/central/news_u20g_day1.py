# -*- coding: utf-8 -*-
"""Day-one wrap-up for the Alexandria U20 women cluster round (stage 95), from the DB only. Idempotent (insert or replace on a fixed slug)."""
import sqlite3
c=sqlite3.connect('/tmp/central/multi_v3.db'); c.row_factory=sqlite3.Row
d1=c.execute("select min(match_date) from matches where stage_id=95").fetchone()[0]
ms=c.execute("select m.*,ta.name_ar an,tb.name_ar bn from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where stage_id=95 and match_date=? and status='finished' and score_a is not null order by m.id",(d1,)).fetchall()
tn=c.execute("select name_ar from tournaments where id=16").fetchone()[0]
sd=c.execute("select count(*) from matches where stage_id=95").fetchone()[0]
if len(ms)>=2:
    T=lambda i:ms[i]
    rows=[]
    for m in ms:
        w,l,sw,sl=(m['an'],m['bn'],m['score_a'],m['score_b']) if m['score_a']>m['score_b'] else (m['bn'],m['an'],m['score_b'],m['score_a'])
        rows.append((w,l,sw,sl,m['id']))
    names=' و'.join(r[0] for r in rows)
    title='%s يفوزان في اليوم الأول من الدورة المجمعة لتحديد بطل الإسكندرية شابات تحت 20 سنة'%names if len(rows)==2 else 'نتائج اليوم الأول من الدورة المجمعة لتحديد بطل الإسكندرية شابات تحت 20 سنة'
    st=c.execute("select t.name_ar,s.played,s.wins,s.losses,s.pts from standings s join teams t on t.id=s.team_id where s.group_id=199 order by s.rank").fetchall()
    b='<p>انطلقت الدورة المجمعة الأولى التي تحدد بطل الإسكندرية تحت 20 سنة (شابات) في %s، وشهد اليوم الأول فوزين:</p><ul>'%tn
    for w,l,sw,sl,i in rows: b+='<li>فاز %s على %s بنتيجة %d-%d (<a href="m-%d.html">صفحة المباراة</a>).</li>'%(w,l,sw,sl,i)
    b+='</ul>'
    if st:
        b+='<p>الترتيب بعد اليوم الأول:</p><ul>'+''.join('<li>%s: %d نقطة من %d مباراة.</li>'%(r[0],r[4],r[1]) for r in st)+'</ul>'
    nxt=c.execute("select m.match_date,ta.name_ar,tb.name_ar from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where stage_id=95 and status='scheduled' order by match_date,m.id").fetchall()
    if nxt: b+='<p>المباريات القادمة في الدورة: '+'، '.join('%s × %s (%s)'%(x[1],x[2],x[0]) for x in nxt)+'.</p>'
    b+='<p><a href="st-95.html">صفحة المرحلة: المباريات والترتيب والأخبار</a></p>'
    summ='فوز %s على %s %d-%d وفوز %s على %s %d-%d في اليوم الأول من الدورة المجمعة.'%(rows[0][0],rows[0][1],rows[0][2],rows[0][3],rows[1][0],rows[1][1],rows[1][2],rows[1][3]) if len(rows)==2 else title+'.'
    c.execute("insert or replace into news(slug,title_ar,summary_ar,body_html,image,published_on,source_note,status) values(?,?,?,?,null,?,?,'published')",('u20g-day1-%s'%d1,title,summ,b,d1,'نتائج وترتيب الدورة المجمعة الأولى من سجلات منطقة الإسكندرية في Egy Basketball.'))
    c.commit(); print('u20 girls day1 article',title)
