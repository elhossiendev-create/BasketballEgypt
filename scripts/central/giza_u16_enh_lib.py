# -*- coding: utf-8 -*-
"""Idempotent enhancement of the DB-generated Giza U16 boys matches page (called by gen_giza_u16.py after validation)."""
import re,html,glob,os
E=html.escape
def enhance(s,db,TID=30):
    team={}
    for f in glob.glob('/tmp/gm/p/t-gz-*-u16-boys*.html'):
        b=os.path.basename(f); m=re.search(r'<h1 class="pt">([^<]*)</h1>',open(f,encoding='utf8').read())
        if m: team[html.unescape(m.group(1)).strip()]=b
    i0=s.find('<details class="grp"'); i1=s.rfind('</details>')+10
    assert i0>0 and i1>i0
    def relink(m):
        nm=html.unescape(m.group(2))
        return '<a class="tl" href="%s">%s</a>'%(team[nm],m.group(2)) if nm in team else m.group(0)
    body=re.sub(r'<a class="tl" href="([^"]*)">([^<]*)</a>',relink,s[i0:i1])
    tot,post=db.execute("select count(*),sum(status='postponed') from matches where tournament_id=?",(TID,)).fetchone()
    body=re.sub(r'(<summary>[^<]*?)الدور التمهيدي \([^)]*\)',lambda m:m.group(1)+'الدور التمهيدي (%d مباراة، منها %s)'%(tot,'مباراة مؤجلة واحدة' if post==1 else ('%d مؤجلة'%post if post else 'لا مؤجلة')),body,count=1)
    yr=db.execute("select min(substr(match_date,1,4)),max(substr(match_date,1,4)) from matches where tournament_id=?",(TID,)).fetchone(); assert yr[0]==yr[1]
    body=re.sub(r'(>(?:الإثنين|الثلاثاء|الأربعاء|الخميس|الجمعة|السبت|الأحد) \d\d/\d\d)(</td>)',r'\1/%s\2'%yr[0],body)
    body=re.sub(r'<td colspan="2" style="([^"]*)">مؤجلة</td>',r'<td colspan="2" style="\1"><span style="display:inline-block;background:#FFE3CC;color:#9A3B00;border:1px solid #E8590C;border-radius:10px;padding:2px 8px;font-weight:800">⏸ مؤجلة</span><br><small>الموعد الجديد يُعلن لاحقاً</small></td>',body)
    def wo(m):
        row=m.group(0); cells=re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)
        sa=int(re.sub(r'<[^>]+>','',cells[1])); sb=int(re.sub(r'<[^>]+>','',cells[2]))
        loser=re.sub(r'<[^>]+>','',cells[0]).strip() if sa==0 else re.sub(r'<[^>]+>','',cells[3]).replace('(فوز بالانسحاب)','').strip()
        badge='<br><span style="display:inline-block;margin-top:3px;background:#E8F0FF;color:#1B2A41;border:1px solid #1B2A41;border-radius:10px;padding:2px 8px;font-weight:800;font-size:12px">فوز بالانسحاب</span><br><small>انسحب %s (النتيجة 20-0 تُسجَّل رسمياً، وللمنسحب 0 نقطة)</small>'%E(loser)
        return row.replace('<br><small>(فوز بالانسحاب)</small>',badge)
    body=re.sub(r'<tr>(?:(?!</tr>).)*<small>\(فوز بالانسحاب\)</small>(?:(?!</tr>).)*</tr>',wo,body,flags=re.S)
    s2=s[:i0]+body+s[i1:]
    s2=s2.replace('الترتيب حسب المجموعات (تقديرية)','الترتيب الاسترشادي للفرق وفق نتائج المباريات المتاحة')
    s2=re.sub(r'<(?:p|small)[^>]*>المجموعات تقديرية:[^<]*</(?:p|small)>','<p style="background:#FFF4E8;border:1px dashed #E8590C;border-radius:8px;padding:8px 10px">هذا ترتيب <b>استرشادي</b> محسوب من نتائج المباريات المتاحة فقط، وليس جدولاً رسمياً. تم تجميع الفرق التي لعبت مع بعضها في الدور التمهيدي في مجموعات استرشادية، وهذا ليس التقسيم الرسمي للمجموعات. الفوز نقطتان والخسارة نقطة، والانسحاب صفر.</p>',s2,count=1)
    s2=re.sub(r'المجموعة (\d) \(تقديرية\)',r'مجموعة استرشادية \1',s2)
    fin,wos=db.execute("select sum(status='finished'),sum(is_walkover=1) from matches where tournament_id=?",(TID,)).fetchone()
    nt=db.execute('select count(*) from tournament_teams where tournament_id=?',(TID,)).fetchone()[0]
    ng=db.execute('select count(*) from groups g join stages s on s.id=g.stage_id where s.tournament_id=?',(TID,)).fetchone()[0]
    s2=re.sub(r'<!--u16sum-->.*?<!--/u16sum-->\n?','',s2,flags=re.S)
    box=('<!--u16sum--><div id="u16sum" dir="rtl" style="display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px">'+''.join('<div style="flex:1 1 90px;background:#FFF4E8;border:2px solid #E8590C;border-radius:10px;padding:6px 8px;text-align:center"><div style="font-size:22px;font-weight:800;color:#1B2A41">%s</div><div style="font-size:12px;color:#555">%s</div></div>'%(a,b) for a,b in
      [(tot,'مباراة مجدولة'),(fin,'مباراة بنتيجة'),(post,'مؤجلة'),(wos,'فوز بالانسحاب'),(nt,'فريق'),(ng,'مجموعات استرشادية')])+'</div><!--/u16sum-->\n')
    k=s2.find('<p>مباريات منطقة الجيزة لموسم 2026/2027'); assert k>0; k=s2.find('</p>',k)+4
    return s2[:k]+box+s2[k:]
