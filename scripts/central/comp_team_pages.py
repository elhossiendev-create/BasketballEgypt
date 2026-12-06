#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-competition team pages + relinking, AR. usage: comp_team_pages.py ROOT
Auto-discovers every <details class="grp" id="d-..."> competition block in p/results.html (except d-stages, which is the youth block)
and its twin in p/standings.html. For each team with a link in the block it writes p/t-sr-<comp>-<team>.html (team standings row, group table,
all results of that team in that competition) and points the team links inside that block (results+standings) to it. Idempotent."""
import re,sys,html,glob,os
ROOT=sys.argv[1].rstrip('/'); P=ROOT+'/p/'
E=lambda s:html.escape(s,quote=False)
CS='border:1px solid #bbb;padding:4px'; HL='border:1px solid #bbb;padding:4px;background:#FFE3CC;font-weight:700'
SKIP={'d-stages'}
def rd(f): return open(f,encoding='utf-8').read()
BLK=lambda i:re.compile(r'<details class="grp" id="%s">.*?</details>'%re.escape(i),re.S)
def base_of(href,comp):
    pre='t-sr-%s-'%comp
    if href.startswith(pre): return 't-'+href[len(pre):]
    return href
def page_of(base,comp): return 't-sr-%s-%s.html'%(comp,base[2:-5])
TLA=re.compile(r'<a class="tl" href="([^"#]+)">([^<]*)</a>')
res=rd(P+'results.html'); std=rd(P+'standings.html')
comps=[(i,t) for i,t in re.findall(r'<details class="grp" id="(d-[^"]*)"><summary>([^<]*)',res) if i not in SKIP]
made=0; relinked=0; pages={}
for cid,title in comps:
    comp=cid[2:]
    rb=BLK(cid).search(res)[0]
    sm=BLK(cid).search(std); sb=sm[0] if sm else ''
    # --- results
    games=[]  # (date,roundtxt,grp,t1(base,name),t2(base,name),x,y,extra)
    for h3 in re.finditer(r'<h3>(.*?)</h3><div class="tw">(.*?)</table>',rb,re.S):
        head=re.sub('<[^>]+>','',h3[1]); dm=re.search(r'#day-(\d{4}-\d\d-\d\d)',h3[1])
        dtxt=head.split('|')[0].strip(); rnd=' | '.join(x.strip() for x in head.split('|')[2:])
        for tr in re.findall(r'<tr>(.*?)</tr>',h3[2],re.S):
            c=re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)
            if len(c)!=5: continue
            sc=re.search(r'(\d+) - (\d+)',c[3]); a=TLA.search(c[2]); b=TLA.search(c[4])
            if not sc: continue
            extra=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',re.sub(r'<span dir="ltr"[^>]*>.*?</span>','',c[3],flags=re.S))).strip()
            games.append((dm[1] if dm else '',dtxt,rnd,html.unescape(re.sub('<[^>]+>','',c[1])),
                (base_of(a[1],comp),html.unescape(a[2])) if a else (None,html.unescape(re.sub('<[^>]+>','',c[2]))),
                (base_of(b[1],comp),html.unescape(b[2])) if b else (None,html.unescape(re.sub('<[^>]+>','',c[4]))),
                int(sc[1]),int(sc[2]),extra))
    # --- standings groups
    groups=[]  # (label, header, rows[(cells,base)])
    for g in re.finditer(r'<h3[^>]*>([^<]*)</h3><div class="tw"><table[^>]*>(<thead>.*?</thead>)<tbody>(.*?)</tbody>',sb,re.S):
        rows=[]
        for tr in re.findall(r'<tr>(.*?)</tr>',g[3],re.S):
            cells=re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S); a=TLA.search(cells[1]) if len(cells)>1 else None
            rows.append((cells,base_of(a[1],comp) if a else None,html.unescape(re.sub('<[^>]+>','',cells[1])) if len(cells)>1 else ''))
        groups.append((html.unescape(g[1]),g[2],rows))
    teams={}
    for g in games:
        for t in (g[4],g[5]):
            if t[0]: teams[t[0]]=t[1]
    for gl,hd,rows in groups:
        for cells,b,n in rows:
            if b: teams.setdefault(b,n)
    for b,name in teams.items():
        shell_f=P+b
        if not os.path.exists(shell_f): continue
        s=rd(shell_f); i=s.find('<h1'); j=s.find("</div>\n<div class='post-bottom'>")
        if i<0 or j<0: continue
        club=re.search(r'النادي: <a href="([^"]+)">([^<]*)</a>',s)
        mine=[g for g in games if g[4][0]==b or g[5][0]==b]
        rows_h=[];W=L=PF=PA=0
        for d,dtxt,rnd,grp,t1,t2,x,y,ex in sorted(mine,key=lambda g:g[0]):
            if t2[0]==b: us,them,opp=x,y,t1
            else: us,them,opp=y,x,t2
            win=us>them; W+=win; L+=(not win); PF+=us; PA+=them
            oc=('<a class="tl" href="%s">%s</a>'%(page_of(opp[0],comp),E(opp[1]))) if opp[0] and os.path.exists(P+opp[0]) else E(opp[1])
            dl='<a class="dl" href="matches.html#day-%s">%s</a>'%(d,E(dtxt)) if d else E(dtxt)
            rows_h.append('<tr><td style="%s">%s<br><small>%s</small></td><td style="%s">%s</td><td style="%s"><span dir="ltr" style="unicode-bidi:isolate"><b>%d</b> - %d</span><br><small>%s%s</small></td></tr>'%(CS,dl,E(rnd or title),CS,oc,CS,us,them,'فوز' if win else 'خسارة',(' | '+E(ex)) if ex else ''))
        sec=''
        for gl,hd,rows in groups:
            if not any(r[1]==b for r in rows): continue
            tb=''
            for cells,rb_,n in rows:
                st_=HL if rb_==b else CS
                cc=list(cells)
                if rb_ and rb_!=b and os.path.exists(P+rb_):
                    cc[1]='<a class="tl" href="%s">%s</a>'%(page_of(rb_,comp),E(n))
                else: cc[1]=E(n)
                tb+='<tr>'+''.join('<td style="%s">%s</td>'%(st_,x) for x in cc)+'</tr>'
            sec+='<h2>الترتيب: %s</h2><div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px">%s<tbody>%s</tbody></table></div>'%(E(gl),hd,tb)
        body=('<h1 class="pt">%s | %s</h1><p><small>%s</small></p>'%(E(name),E(title),'<a href="%s">صفحة النادي: %s</a>'%(club[1],E(html.unescape(club[2]))) if club else '')
          +'<p><small><a href="results.html#%s">كل نتائج %s</a> · <a href="standings.html#%s">ترتيب %s</a> · <a href="%s">كل مشاركات الفريق</a></small></p>'%(cid,E(title),cid,E(title),b)
          +sec+('<h2>النتائج المسجلة لـ %s في %s</h2><p><small>الجدول أعلاه يشمل كل مباريات الفريق في الدوري، أما هنا فالمباريات التي سُجلت نتائجها تفصيلاً فقط.</small></p><div class="tw"><table dir="rtl" style="width:100%%;border-collapse:collapse;font-size:14px"><thead><tr><th style="%s;background:#eee">المباراة</th><th style="%s;background:#eee">الخصم</th><th style="%s;background:#eee">النتيجة (له - عليه)</th></tr></thead><tbody>%s</tbody></table></div>'%(E(name),E(title),CS,CS,CS,''.join(rows_h)) if rows_h else '<h2>النتائج</h2><p>لا توجد نتائج مسجلة لهذا الفريق في %s حتى الآن.</p>'%E(title)))
        new=s[:i]+body+s[j:]
        new=re.sub(r'<title>.*?</title>','<title>%s | %s | Egy Basketball</title>'%(E(name),E(title)),new,count=1,flags=re.S)
        pf=P+page_of(b,comp); old=rd(pf) if os.path.exists(pf) else None
        if old!=new: open(pf,'w',encoding='utf-8').write(new); made+=1
        pages[(comp,b)]=page_of(b,comp)
    # --- relink inside this competition's blocks
    def rl(m):
        b=base_of(m[1],comp)
        return '<a class="tl" href="%s">%s</a>'%(pages[(comp,b)],m[2]) if (comp,b) in pages else m[0]
    for nm in ('res','std'):
        txt=res if nm=='res' else std
        mm=BLK(cid).search(txt)
        if not mm: continue
        nb=TLA.sub(rl,mm[0])
        if nb!=mm[0]:
            relinked+=1
            txt=txt[:mm.start()]+nb+txt[mm.end():]
            if nm=='res': res=txt
            else: std=txt
open(P+'results.html','w',encoding='utf-8').write(res); open(P+'standings.html','w',encoding='utf-8').write(std)
print('competitions',len(comps),'team pages written',made,'total',len(pages),'blocks relinked',relinked)
