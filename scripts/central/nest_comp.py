# -*- coding: utf-8 -*-
"""Nested accordion layout for competition pages (c-*.html AR + en-c-*.html EN). Idempotent: pages already nested are skipped.
stage > group > [standings | matches > date]; upcoming > date. All data kept (rows moved, not edited).
usage: nest_comp.py ROOT   |   import: flat_upcoming(html) -> html with the upcoming block back in its flat original form (for readers like fixtures_seo)."""
import re,sys,glob,html
CSS='<style id="nestcss">details.grp details.grp{margin:8px 0;border-width:1px;border-radius:10px}details.grp details.grp details.grp{margin:6px 0;background:#FFF8F1}details.grp.stg>summary{background:#1B2A41;color:#fff}details.grp.dt>summary{font-size:14px;padding:8px 12px}details.grp .gin{padding:6px}details.grp.dt .gin{padding:2px}</style>'
JS='<script id="nestjs">(function(){function o(){var h=location.hash.slice(1);if(!h)return;var e=document.getElementById(h);while(e){if(e.tagName==="DETAILS")e.open=true;e=e.parentElement}}window.addEventListener("hashchange",o);o()})()</script>'
def split_details(s):
    """yield (start,end,open,id,summary,inner) for top-level <details class="grp"...> blocks (balanced)"""
    out=[];pos=0
    while True:
        m=re.compile(r'<details class="grp"([^>]*)><summary>(.*?)</summary>',re.S).search(s,pos)
        if not m: break
        depth=1;i=m.end()
        for t in re.finditer(r'<details\b|</details>',s[i:]):
            depth+= 1 if t[0]!='</details>' else -1
            if depth==0: end=i+t.end(); inner=s[i:i+t.start()]; break
        out.append((m.start(),end,m[1],m[2],inner)); pos=end
    return out
def dates_split(tbl_html):
    """matches table -> (thead, [(datetext,[rows])]) ; rows kept verbatim"""
    th=re.search(r'<thead>.*?</thead>',tbl_html,re.S); th=th[0] if th else ''
    tag=re.search(r'<table[^>]*>',tbl_html)[0]
    body=re.search(r'<tbody>(.*?)</tbody>',tbl_html,re.S)[1]
    ds=[];cur=None
    for r in re.findall(r'<tr[^>]*>.*?</tr>',body,re.S):
        if 'colspan' in r[:60]:
            cur=[r,[]]; ds.append(cur)
        else:
            if cur is None: cur=['',[]]; ds.append(cur)
            cur[1].append(r)
    return tag,th,ds
def dtext(r): return re.sub(r'\s+',' ',re.sub('<[^>]+>','',r)).strip() or '-'
def date_blocks(tbl_html,open_first=False):
    tag,th,ds=dates_split(tbl_html); o=''
    for k,(hr,rows) in enumerate(ds):
        o+='<details class="grp dt"%s><summary>%s (%d)</summary><div class="gin"><div class="tw">%s%s<tbody>%s%s</tbody></table></div></div></details>'%(' open' if open_first and k==0 else '',html.escape(dtext(hr),quote=False),len(rows),tag,th,hr.replace('<tr>','<tr class="dr" style="display:none">',1) if hr else '',''.join(rows))
        # keep original date row content in an attribute-free comment-free way: date text is in summary
    return o,sum(len(r) for _,r in ds)
def nested(s): return 'class="grp stg"' in s or 'id="nestcss"' in s
def nest(s,en=False):
    if nested(s): return s
    blocks=split_details(s)
    if not blocks: return s
    L=dict(up='Upcoming matches' if en else 'المباريات القادمة',st='Standings' if en else 'الترتيب',mt='Matches' if en else 'المباريات')
    res='';last=0;stages=[];
    for b in blocks:
        a,e,attrs,summ,inner=b
        tws=re.findall(r'<div class="tw">.*?</div>',inner,re.S)
        if summ.startswith(L['up']) or not tws:
            continue
    # rebuild pass
    out=[];i=0;pending=None
    def flush():
        pass
    new=s;repl=[]
    # group consecutive blocks by stage prefix
    seq=[]
    for b in blocks:
        a,e,attrs,summ,inner=b
        if summ.startswith(L['up']):
            tw=re.search(r'<div class="tw">.*?</div>',inner,re.S)
            if not tw: seq.append(('keep',b)); continue
            inner_n,n=date_blocks(tw[0],open_first=True)
            rest=inner.replace(tw[0],'',1)
            seq.append(('rep',b,'<details class="grp"%s><summary>%s</summary><div class="gin">%s%s</div></details>'%(attrs,summ,inner_n,rest)))
            continue
        tws=re.findall(r'<div class="tw">.*?</div>',inner,re.S)
        mt=tws[0] if tws else None
        stt=tws[1] if len(tws)>1 else None
        if mt is None or '<table' not in mt: seq.append(('keep',b)); continue
        m=re.match(r'^(.*?)\s*[:：]\s*(.*?)\s*\((\d+)\)$',re.sub('<[^>]+>','',summ).strip())
        stage,grp=(m[1],m[2]+' ('+m[3]+')') if m else (re.sub(r'\s*\(\d+\)$','',re.sub('<[^>]+>','',summ).strip()),None)
        db,n=date_blocks(mt)
        sub=''
        if stt: sub+='<details class="grp"><summary>%s</summary><div class="gin">%s</div></details>'%(L['st'],stt)
        sub+='<details class="grp"><summary>%s (%d)</summary><div class="gin">%s</div></details>'%(L['mt'],n,db)
        seq.append(('grp',b,stage,grp,sub,attrs,n))
    # emit
    out=[];pos=0;k=0
    while k<len(seq):
        it=seq[k]
        if it[0] in('keep',): k+=1; continue
        if it[0]=='rep':
            out.append((it[1][0],it[1][1],it[2])); k+=1; continue
        # grp run with same stage
        j=k; run=[]
        while j<len(seq) and seq[j][0]=='grp' and seq[j][2]==it[2] and (it[3] is not None) == (seq[j][3] is not None):
            run.append(seq[j]); j+=1
        if it[3] is None: run=[it]; j=k+1
        tot=sum(r[6] for r in run)
        if it[3] is None:
            inner=it[4]
            h='<details class="grp stg"%s><summary>%s (%d)</summary><div class="gin">%s</div></details>'%(it[5],html.escape(it[2],quote=False),tot,inner)
        else:
            gs=''.join('<details class="grp"%s><summary>%s</summary><div class="gin">%s</div></details>'%(r[5],html.escape(r[3],quote=False),r[4]) for r in run)
            h='<details class="grp stg"><summary>%s (%d)</summary><div class="gin">%s</div></details>'%(html.escape(it[2],quote=False),tot,gs)
        out.append((run[0][1][0],run[-1][1][1],h)); k=j
    # blocks between run members (whitespace) are inside range; replace range
    for a,e,h in reversed(out): s=s[:a]+h+s[e:]
    s=s.replace('</div></details></div>',  '</div></details></div>')
    # css + js once, before the first stage block
    i=s.find('<details class="grp'); s=s[:i]+CSS+s[i:]
    j=s.rfind('</details>'); s=s[:j+10]+JS+s[j+10:]
    return s
def flat_upcoming(s):
    """nested upcoming block -> original flat table (so readers of the old structure keep working)"""
    for st,en,attrs,summ,inner in split_details(s):
        if re.match(r'(?:المباريات القادمة|Upcoming matches)',summ) and 'grp dt' in inner:
            ds=re.findall(r'<details class="grp dt"[^>]*><summary>(.*?) \(\d+\)</summary><div class="gin"><div class="tw">(<table[^>]*>)(<thead>.*?</thead>)<tbody>(.*?)</tbody></table></div></div></details>',inner,re.S)
            if not ds: return s
            tb=''.join(d[3].replace('<tr class="dr" style="display:none">','<tr>',1) for d in ds)
            return s[:st]+'<details class="grp"%s><summary>%s</summary><div class="gin"><div class="tw">%s%s<tbody>%s</tbody></table></div></div></details>'%(attrs,summ,ds[0][1],ds[0][2],tb)+s[en:]
    return s

from html.parser import HTMLParser
AGECSS='<style id="agecss">.agesel{display:flex;flex-direction:column;gap:10px;margin:14px 0;padding:12px;border:2px solid #E8590C;border-radius:14px;background:#FFF4E8}.agesel label{display:block;font-weight:800;color:#1B2A41;font-size:14px}.agesel select{display:block;width:100%;margin-top:4px;padding:11px 12px;font:inherit;font-weight:700;color:#1B2A41;background:#fff;border:2px solid #E8590C;border-radius:12px}</style>'
class _P(HTMLParser):
    def __init__(s): super().__init__(); s.st=[]; s.out=[]; s.cap=None; s.href=None; s.atxt=''
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='details': s.st.append(None)
        if t=='summary': s.cap='sum'
        if t=='a': s.href=a.get('href'); s.atxt=''
    def handle_data(s,d):
        if s.href is not None: s.atxt+=d
    def handle_endtag(s,t):
        if t=='a' and s.href is not None:
            s.out.append((tuple(x for x in s.st if x),s.atxt.strip(),s.href))
            if s.cap=='sum' and s.st: s.st[-1]=s.atxt.strip(); s.cap=None
            s.href=None
        if t=='details' and s.st: s.st.pop()
def region_map(s):
    """menu tree -> {region:{boys|girls:{age:url}}}; read from the page's own menu so new regions/ages appear automatically"""
    i=s.find("<div class='navbox'")
    if i<0: return {}
    p=_P(); p.feed(s[i:i+80000]); R={}
    for path,txt,href in p.out:
        if len(path)>=3 and path[0] in('المناطق','Regions'):
            m=re.search(r'(\d+)',path[2]); g='girls' if txt in('ناشئات','شابات','Girls') else ('boys' if txt in('ناشئين','شباب','Boys') else None)
            if m and g and not href.startswith('http'): R.setdefault(path[1],{}).setdefault(g,{})[int(m[1])]=href
    for path,txt,href in p.out:   # Cairo small ages live in the matches menu
        m=re.match(r'^matches-u(\d+)-(boys|girls)\.html$',href)
        if m: R.setdefault('القاهرة',{}).setdefault(m[2],{}).setdefault(int(m[1]),href)
    return R
def agesel(s,page):
    if 'class="agesel"' in s: return s
    m=re.search(r'<p>((?:<a class="chip" href="[^"]*">[^<]*</a>)+)</p>',s)
    if not m: return s
    R=region_map(s)
    if not R: return s
    import json,os
    for fn in glob.glob(os.path.dirname(page)+'/matches-u*-*.html'):
        mm=re.match(r'matches-u(\d+)-(boys|girls)\.html$',os.path.basename(fn))
        if mm and 'القاهرة' in R: R['القاهرة'].setdefault(mm[2],{}).setdefault(int(mm[1]),os.path.basename(fn))
    cur=page.split('/')[-1]; reg=gen=age=''
    for r,d in R.items():
        for g,a in d.items():
            for n,u in a.items():
                if u.split('#')[0]==cur: reg,gen,age=r,g,str(n)
    data=json.dumps(R,ensure_ascii=False)
    html_='<div class="agesel" dir="rtl"><label>المنطقة<select id="as-r"></select></label><label>الفئة: ناشئين / ناشئات<select id="as-g"></select></label><label>السن<select id="as-a"></select></label></div>'
    js=('<script id="agejs">(function(){var D=%s,C=%s;var r=document.getElementById("as-r"),g=document.getElementById("as-g"),a=document.getElementById("as-a");'
        'var GL={boys:"ناشئين / شباب (أولاد)",girls:"ناشئات / شابات (بنات)"};'
        'function f(sel,items,cur,ph){sel.innerHTML="";var o=document.createElement("option");o.value="";o.textContent=ph;sel.appendChild(o);items.forEach(function(x){var e=document.createElement("option");e.value=x[0];e.textContent=x[1];if(x[0]===cur)e.selected=true;sel.appendChild(e)})}'
        'function fg(){var d=D[r.value]||{};f(g,Object.keys(d).map(function(k){return[k,GL[k]]}),C.g,"اختر النوع");fa()}'
        'function fa(){var d=(D[r.value]||{})[g.value]||{};f(a,Object.keys(d).map(Number).sort(function(x,y){return x-y}).map(function(n){return[String(n),"تحت "+n+" سنة"]}),C.a,"اختر السن")}'
        'f(r,Object.keys(D).map(function(k){return[k,k]}),C.r,"اختر المنطقة");fg();'
        'r.onchange=function(){C.g="";C.a="";fg()};g.onchange=function(){C.a="";fa()};a.onchange=function(){var u=(((D[r.value]||{})[g.value])||{})[a.value];if(u)location.href=u}})()</script>')%(data,json.dumps({'r':reg,'g':gen,'a':age},ensure_ascii=False))
    new=html_+'<noscript><p>'+m[1]+'</p></noscript>'
    s=s[:m.start()]+AGECSS+new+js+s[m.end():]
    return s


STJS=r"""<script id="stjs">(function(){var AR="مباراة قادمة",EN="Upcoming match",NA="النتيجة غير مسجلة",NE="Result not recorded";function p2(n){return n<10?"0"+n:""+n}
var f=new Intl.DateTimeFormat("en-GB",{timeZone:"Africa/Cairo",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).formatToParts(new Date()),o={};f.forEach(function(x){o[x.type]=x.value});
var now=Date.UTC(+o.year,+o.month-1,+o.day,+o.hour,+o.minute);
function tm(t){var m=t.match(/(\d{1,2}):(\d{2})\s*(\u0645|\u0635|PM|AM)?/i);if(!m)return null;var h=+m[1],pm=m[3]&&(m[3]=="\u0645"||/pm/i.test(m[3])),am=m[3]&&(m[3]=="\u0635"||/am/i.test(m[3]));if(pm&&h<12)h+=12;if(am&&h==12)h=0;return[h,+m[2]]}
function dt(tr){var r=tr.previousElementSibling;while(r){var c=r.children[0];if(c&&c.getAttribute("colspan")){var a=c.querySelector("a.dl"),m;if(a&&(m=(a.getAttribute("href")||"").match(/day-(\d{4})-(\d{2})-(\d{2})/)))return[+m[1],+m[2],+m[3]];if(m=c.textContent.match(/(\d{1,2})\/(\d{1,2})/)){var mo=+m[2];return[mo>=8?2026:2027,mo,+m[1]]}return null}r=r.previousElementSibling}return null}
document.querySelectorAll("td").forEach(function(td){var t=td.textContent.trim();if(t!=AR&&t!=EN)return;var tr=td.parentNode,d=dt(tr),c=tr.children[tr.children.length-1],h=c&&tm(c.textContent);if(!d||!h)return;if(now>=Date.UTC(d[0],d[1]-1,d[2],h[0],h[1]))td.textContent=(t==AR?NA:NE)})})()</script>"""
def statusjs(s):
    if 'id="stjs"' in s or ('لم تُلعب بعد' not in s and 'Not played yet' not in s): return s
    return s.replace('</body>',STJS+'</body>',1) if '</body>' in s else s

if __name__=='__main__':
    ROOT=sys.argv[1].rstrip('/'); n=0; AGE='--agesel' in sys.argv
    for f,en in [(x,False) for x in sorted(glob.glob(ROOT+'/p/c-u*.html'))]+[(x,True) for x in sorted(glob.glob(ROOT+'/en/p/en-c-u*.html'))]:
        s=open(f,encoding='utf-8').read(); t=nest(s,en)
        if AGE and not en: t=agesel(t,f)
        if '--status' in sys.argv: t=statusjs(t)
        if t!=s: open(f,'w',encoding='utf-8').write(t); n+=1
    print('nested pages',n)
