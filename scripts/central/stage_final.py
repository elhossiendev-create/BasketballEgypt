# -*- coding: utf-8 -*-
"""Adds the "مرحلة تحديد المراكز (السوبر)" stage (places 1-4 and 5-8) to the Cairo U14 boys page from the DB. Idempotent (marker block). Usage: stage_final.py ROOT"""
import sqlite3,sys,re,os,html,datetime,importlib.util
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
def ld(n):
    s=importlib.util.spec_from_file_location(n,'/tmp/central/%s.py'%n);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
MC=ld('match_card');MC.load_coaches();MC.load_stages()
E=html.escape
c=sqlite3.connect('/tmp/central/multi_v3.db');c.row_factory=sqlite3.Row
VPL=dict(c.execute('select venue_id,place_id from venue_alias where venue_id is not null and place_id is not null').fetchall())
PAGE=ROOT+'/p/'+(sys.argv[2] if len(sys.argv)>2 else 'c-u14-boys.html')
TID=int(sys.argv[3]) if len(sys.argv)>3 else 1
s=open(PAGE,encoding='utf-8').read()
rows=c.execute("""select m.id,m.match_date,m.match_time,m.notes,m.score_a,m.score_b,m.is_walkover,ta.name_ar a,tb.name_ar b,v.name_ar vn,m.venue_id,v.map_url,s.name_ar sn from matches m join stages s on s.id=m.stage_id join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id left join venues v on v.id=m.venue_id where s.name_ar like 'مرحلة تحديد المراكز%' and m.tournament_id="""+str(TID)+""" and m.status!='cancelled' order by m.match_date,m.match_time""").fetchall()
if not rows: sys.exit()
def part(r):
    n=r['notes'] or ''
    return '1' if ('الأول' in n and 'الرابع' in n) else ('5' if 'الخامس' in n else '?')
def block(group):
    out=''
    for r in rows:
        if part(r)!=group: continue
        pv='news-preview-%d.html'%r['id']; pv=pv if os.path.exists(ROOT+'/p/'+pv) else None
        vp='v-%d.html'%VPL.get(r['venue_id'],0)
        sc=(r['score_a'],r['score_b'],bool(r['is_walkover'])) if r['score_a'] is not None else None
        card=MC.card(r['sn'],r['match_date'],r['match_time'],r['a'],None,r['b'],None,r['vn'],r['map_url'],False,'',score=sc,mid=r['id'] if os.path.exists(ROOT+'/p/m-%d.html'%r['id']) else None)
        link=('<p style="margin:0 0 8px"><a href="%s">معاينة المباراة</a>%s</p>'%(pv,(' | <a href="%s">صفحة الملعب</a>'%vp) if os.path.exists(ROOT+'/p/'+vp) else '')) if pv else ''
        out+=card+link
    return out
n1=sum(1 for r in rows if part(r)=='1');n5=sum(1 for r in rows if part(r)=='5')
LNKS='<p style="margin:0 0 8px"><a href="s-cairo-u14g.html">ترتيب المراكز من 1 إلى 4 ومن 5 إلى 8 بالأرقام</a></p>' if PAGE.endswith('c-u14-girls.html') else ''
blk=('<!--FINALSTAGE--><details class="grp stg" id="st-final"><summary>مرحلة تحديد المراكز (السوبر) (%d)</summary><div class="gin">'
 '<p style="margin:6px 8px">هذه مباريات تحديد المراكز وليست مباريات على اللقب مباشرة. المصدر: جداول نهائيات منطقة القاهرة. نتيجة مباراة تحديد المركز الثالث والرابع من صفحة Cairo Basketball الرسمية على فيسبوك (7 ديسمبر 2026).</p>'+LNKS+
 '<details class="grp" id="st-final-14"><summary>تحديد المراكز من 1 إلى 4 (%d)</summary><div class="gin">%s</div></details>'
 '<hr style="border:none;border-top:1px solid #1B2A41;opacity:.18;margin:20px 10px">'
 '<details class="grp" id="st-final-58" style="margin-top:18px"><summary style="color:#E8590C">تحديد المراكز من 5 إلى 8 (%d)</summary><div class="gin">%s</div></details>'
 '</div></details><!--/FINALSTAGE-->')%(len(rows),n1,block('1'),n5,block('5'))
s=re.sub(r'<!--FINALSTAGE-->.*?<!--/FINALSTAGE-->','',s,flags=re.S)
# insert after the last top-level stage block (balanced <details>)
starts=[m.start() for m in re.finditer(r'<details class="grp stg"',s)]
if not starts: print('no stage blocks');sys.exit()
pos=starts[-1];depth=0
for m in re.finditer(r'<details\b|</details>',s[pos:]):
    depth+=1 if m.group(0).startswith('<details') else -1
    if depth==0: end=pos+m.end();break
s=s[:end]+blk+s[end:]
open(PAGE,'w',encoding='utf-8').write(s)
print('final stage block added',len(rows),'matches')
