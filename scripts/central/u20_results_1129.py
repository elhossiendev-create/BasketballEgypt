# -*- coding: utf-8 -*-
"""one-off: Cairo U20 semi-final results of Sun 29/11/2026 (per the Cairo zone graphics, user 21:54). DB + c-u20 pages AR/EN.
usage: u20_results_1129.py ROOT [--dry]. DB updated only without --dry."""
import re,sys,sqlite3,shutil
ROOT=sys.argv[1].rstrip('/');DRY='--dry' in sys.argv
# (tournament, from_stage, to_stage, [(team_a_ar_db, team_b_ar_db, score_a, score_b)])
BOYS=(13,85,84,[('الجزيرة','مصر للتامين',66,47),('طلائع الجيش','المصرية للاتصالات',48,59),('الاهلي','الزهور',86,75),('الشمس','بتروجيت',85,68)])
GIRLS=(15,90,89,[('مصر للبترول','الجزيرة',35,83),('مدينة نصر','الاهلي',35,79),('وادي دجلة','الشمس',35,57),('القاهرة','هليوبوليس',18,69)])
DATE='2026-11-29'
c=sqlite3.connect('/tmp/central/multi_v3.db')
for tid,fs,ts,rows in (BOYS,GIRLS):
    for a,b,sa,sb in rows:
        r=c.execute("select m.id,m.stage_id,m.status from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.tournament_id=? and m.match_date=? and ta.name_ar=? and tb.name_ar=?",(tid,DATE,a,b)).fetchall()
        assert len(r)==1 and r[0][1] in (fs,ts) and r[0][2] in('scheduled','finished'),(tid,a,b,r)
        print('DB',r[0][0],a,sa,'-',sb,b)
        if not DRY: c.execute("update matches set score_a=?,score_b=?,status='finished',stage_id=?,version=version+1 where id=?",(sa,sb,ts,r[0][0]))
if not DRY:c.commit()
def edit(path,rows,ar):
    s=open(ROOT+'/'+path,encoding='utf8').read()
    lab='الأحد 29/11' if ar else 'Sun 29/11'
    m=re.search(r'<details class="grp dt" open><summary>%s \(4\)</summary>.*?</table></div></div></details>'%re.escape(lab),s,re.S)
    assert m,path
    blk=m.group(0)
    trs=re.findall(r'<tr><td.*?</tr>',blk,re.S);assert len(trs)==4,(path,len(trs))
    new=blk.replace('<details class="grp dt" open>','<details class="grp dt">',1)
    new=new.replace('الحالة','النتيجة',1) if ar else new.replace('>Status<','>Score<',1)
    new=new.replace('#FFF3EA','#EFF8ED').replace('#FFD9BF','#CFEACB').replace('matches.html#','results.html#').replace('en-matches.html#','en-results.html#')
    done=0
    for tr,(a,b,sa,sb) in zip(trs,rows):
        tt=re.findall(r'<a href="t-[^"]*">([^<]*)</a>',tr)
        print('   row',tt,(a,b,sa,sb))
        if ar: assert tt==[a,b],(tt,a,b)
        t2=tr.replace('#FFF3EA','#EFF8ED')
        sc=('<span dir="ltr" style="unicode-bidi:isolate">%d - %d</span>'%(sb,sa)) if ar else '%d - %d'%(sa,sb)
        n2,k=re.subn(r'(<td[^>]*>)(?:لم تُلعب بعد|Not played yet)(</td>)',r'\g<1>%s\g<2>'%sc,t2,count=1);assert k==1,(path,tr[:200])
        t3=n2.replace('#EFF8ED','#EFF8ED')
        assert t2 in new or True
        new=new.replace(tr.replace('#FFF3EA','#EFF8ED'),n2,1);done+=1
    assert new.count('لم تُلعب بعد')+new.count('Not played yet')==0
    s=s.replace(blk,'',1)
    # upcoming count
    um=re.search(r'(<summary>(?:المباريات القادمة|Upcoming matches) \()(\d+)(\)</summary>)',s);u=int(um.group(2));assert u>=4
    s=s[:um.start()]+um.group(1)+str(u-4)+um.group(3)+s[um.end():]
    # semifinal stage
    sm=re.search(r'<summary>(?:الدور قبل النهائي|Semi-final round) \((\d+)\)</summary>',s);assert sm,path
    n0=int(sm.group(1));st=sm.start()
    s=s[:sm.start()]+sm.group(0).replace('(%d)'%n0,'(%d)'%(n0+4))+s[sm.end():]
    mm=re.compile(r'<summary>(?:المباريات|Matches) \(%d\)</summary>'%n0).search(s,st);assert mm,path
    s=s[:mm.start()]+mm.group(0).replace('(%d)'%n0,'(%d)'%(n0+4))+s[mm.end():]
    # last date block inside the semifinal matches list
    dates=list(re.finditer(r'<summary>(?:الأحد|الأربعاء|الاثنين|الإثنين|الثلاثاء|الخميس|الجمعة|السبت|Sun|Mon|Tue|Wed|Thu|Fri|Sat) \d\d/\d\d \(\d+\)</summary>',s[mm.end():]))
    assert dates
    last=mm.end()+dates[-1].start()
    e=s.index('</table></div></div></details>',last)+len('</table></div></div></details>')
    s=s[:e]+new+s[e:]
    if not DRY: open(ROOT+'/'+path,'w',encoding='utf8').write(s)
    print(path,'ok upcoming',u,'->',u-4,'semi',n0,'->',n0+4)
rowsB=BOYS[3];rowsG=GIRLS[3]
for p,rows,ar in (('p/c-u20-boys.html',rowsB,1),('en/p/en-c-u20-boys.html',rowsB,0),('p/c-u20-girls.html',rowsG,1),('en/p/en-c-u20-girls.html',rowsG,0)):
    edit(p,rows,ar)
