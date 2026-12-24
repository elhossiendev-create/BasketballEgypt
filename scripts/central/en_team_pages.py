# -*- coding: utf-8 -*-
"""English team pages (en/p/t-<slug>.html) for Arabic team pages p/t-<slug>.html
that have no English counterpart. Data is read from the Arabic page (real
published data: basic-data table + match cards); names come from names_en.
usage: en_team_pages.py ROOT [slug ...]   (no slugs = every missing one)"""
import os,re,sys,html,sqlite3
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell_head import clean_shell, own_ld

ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
ONLY=sys.argv[2:]
B='https://egybasketball.com'
SHELL=ROOT+'/en/p/en-premier-men.html'
db=sqlite3.connect('/tmp/central/multi_v3.db').cursor()
ar2en={}
for ar,en in db.execute("select t.name_ar,n.name_en from teams t join names_en n on n.kind='team' and n.id=t.id"):
    if ar and en: ar2en.setdefault(ar.strip(),en)
for ar,en in db.execute("select cl.name_ar,n.name_en from clubs cl join names_en n on n.kind='club' and n.id=cl.id"):
    if ar and en: ar2en.setdefault(ar.strip(),en)
for ar,en in db.execute("select name_ar,name_en from tournaments where name_en is not null and name_en<>''"):
    if ar and en: ar2en.setdefault(ar.strip(),en)
for ar,en in db.execute("select name_ar,name_en from regions where name_en is not null and name_en<>''"):
    if ar and en: ar2en.setdefault(ar.strip(),en)
MON={'يناير':'January','فبراير':'February','مارس':'March','أبريل':'April','ابريل':'April','مايو':'May','يونيو':'June',
     'يوليو':'July','أغسطس':'August','اغسطس':'August','سبتمبر':'September','أكتوبر':'October','اكتوبر':'October',
     'نوفمبر':'November','ديسمبر':'December'}
DAY={'السبت':'Saturday','الأحد':'Sunday','الاحد':'Sunday','الاثنين':'Monday','الإثنين':'Monday','الثلاثاء':'Tuesday',
     'الأربعاء':'Wednesday','الاربعاء':'Wednesday','الخميس':'Thursday','الجمعة':'Friday'}
def clean(x):
    x=re.sub(r'[\u200e\u200f\u202a-\u202e\u2066-\u2069]','',x)
    return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',x)).strip()
def date_en(s): return ' '.join(DAY.get(w) or MON.get(w) or w for w in clean(s).split())
def nm(s):
    s=clean(s); return ar2en.get(s,s)

TOK=[(r'تحت\s*14\s*سنة','U14'),(r'تحت\s*16\s*سنة','U16'),(r'تحت\s*18\s*سنة','U18'),(r'تحت\s*20\s*سنة','U20'),
 (r'ناشئات','Girls'),(r'ناشئين','Boys'),(r'سيدات','Women'),(r'آنسات','Women'),(r'رجال','Men'),
 (r'الدور التمهيدي الأول','first preliminary round'),(r'الدور التمهيدي الثاني','second preliminary round'),
 (r'الدور التمهيدي','preliminary round'),(r'نصف النهائي','semi-final'),(r'النهائي','final'),
 (r'تحديد المراكز','placement round'),(r'دوري السوبر','Super League'),(r'الدوري الممتاز','Premier League'),
 (r'الدوري','league'),(r'مباريات','matches'),(r'بطولة','championship'),(r'منطقة','zone'),(r'مرحلة','stage'),
 (r'المجموعة الأولى','group 1'),(r'المجموعة الثانية','group 2'),(r'دور الـ?16','round of 16'),(r'ربع النهائي','quarter-final')]
def tr(s):
    s=clean(s)
    for reg,en in ar2en.items():
        if reg and reg in s: s=s.replace(reg,en)
    for pat,en in TOK: s=re.sub(pat,en,s)
    s=re.sub(r'\s*[—–-]\s*',' — ',s)
    s=re.sub(r'\s+',' ',s).strip()
    if re.search(r'[\u0600-\u06FF]',s): return None
    return s

def esc(x): return html.escape(str(x),quote=True)
def table(headers,rows):
    return "<table class='sup'><thead><tr>"+''.join('<th>%s</th>'%esc(x) for x in headers)+"</tr></thead><tbody>"+\
        ''.join('<tr>'+''.join('<td>%s</td>'%esc(x) for x in r)+'</tr>' for r in rows)+"</tbody></table>"
sh=clean_shell(open(SHELL,encoding='utf-8').read())
head=sh[:sh.find('<main')]; tail=sh[sh.find('</main>')+len('</main>'):]
LBL={'اسم الفريق':'Team','النادي':'Club','المنطقة':'Zone','الفئة':'Age group','النوع':'Category','الموسم':'Season','البطولة':'Competition'}
made=[]
slugs=[]
for f in sorted(os.listdir(ROOT+'/p')):
    if not f.startswith('t-') or not f.endswith('.html'): continue
    slug=f[:-5]
    if os.path.exists(ROOT+'/en/p/'+f): continue
    if ONLY and slug not in ONLY: continue
    slugs.append(slug)
for slug in slugs:
    h=open(ROOT+'/p/'+slug+'.html',encoding='utf-8').read()
    _h1=re.findall(r'<h1[^>]*>(.*?)</h1>',h,re.S)
    if not _h1: continue          # a page without an <h1> has no team name to build from
    h1=clean(_h1[0]); team=nm(h1)
    data={}
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',h,re.S):
        tds=[clean(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',r,re.S)]
        if len(tds)>=2 and tds[0] in LBL: data[tds[0]]=tds[1]
    tour=data.get('البطولة',''); tour_en=(tr(tour) or nm(tour)) if tour else ''
    season=data.get('الموسم','2026/2027')
    cards=re.findall(r'<div class="mc([^"]*)"[^>]*>(.*?)</div>\s*(?=<div class="mc|</div>)',h,re.S)
    res=[];ups=[]
    for cls,body in cards:
        sc=re.findall(r'<span class="sc">(.*?)</span>',body,re.S)
        tls=[clean(x) for x in re.findall(r'<a class="tl"[^>]*>(.*?)</a>',body,re.S)]
        dt=re.findall(r'<a[^>]*>(.*?)</a>',body,re.S)
        stage=(tr(dt[0]) or '') if dt else ''
        when=date_en(dt[1]) if len(dt)>1 else ''
        if sc and len(tls)>=2: res.append((when,stage,nm(tls[0]),clean(sc[0]),nm(tls[1])))
        elif len(tls)>=2: ups.append((when,stage,nm(tls[0]),nm(tls[1])))
    title='%s — %s %s: results and fixtures'%(team,tour_en or 'zone competition',season)
    if len(title)>62: title='%s — %s: results, fixtures'%(team,season)
    desc=('%s basketball team page: %s %s. Full results and upcoming matches, updated from the official league data.'%(team,tour_en or 'zone competition',season))[:152]
    hd=head
    hd=re.sub(r'<title>[^<]*</title>','<title>%s</title>'%esc(title),hd,count=1)
    hd=re.sub(r'(<meta[^>]*name=["\']description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+esc(desc)+m.group(2),hd,count=1)
    canon=B+'/en/p/'+slug+'.html'
    hd=re.sub(r'(<link[^>]*rel=["\']canonical["\'][^>]*href=["\'])[^"\']*(["\'])',lambda m:m.group(1)+canon+'"',hd,count=1)
    for code,url in (('ar',B+'/p/'+slug+'.html'),('en',canon),('x-default',B+'/p/'+slug+'.html')):
        tag='<link rel="alternate" hreflang="%s" href="%s">'%(code,url)
        pat=r'<link[^>]*hreflang=["\']%s["\'][^>]*>'%code
        hd=re.sub(pat,tag,hd,count=1) if re.search(pat,hd) else hd
    hd=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):title["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+esc(title)+m.group(2),hd)
    hd=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):description["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+esc(desc)+m.group(2),hd)
    hd=re.sub(r'(<meta[^>]*(?:property|name)=["\'](?:og|twitter):url["\'][^>]*content=["\'])[^"\']*(["\'])',lambda m:m.group(1)+canon+m.group(2),hd)
    body=["<main class='centered-bottom' id='main' role='main' tabindex='-1'>",
          "<h1 class='post-title entry-title'>%s</h1>"%esc(team),
          "<div class='post-body entry-content float-container'><div class='nw'>"]
    body.append('<p>%s</p>'%esc('%s play in %s in the %s season.'%(team,tour_en or 'a zone competition',season)))
    rows=[(LBL[k],(nm(v) if k=='النادي' else (tr(v) or '')) if k in ('النادي','المنطقة','الفئة','النوع','البطولة') else v) for k,v in data.items()]
    if rows: body.append('<h2>Team details</h2>'+table(['Item','Value'],rows))
    body.append('<h2>Previous results</h2>')
    body.append(table(['Date','Stage','Home','Score','Away'],res) if res else '<p>No results have been recorded for this team yet.</p>')
    body.append('<h2>Upcoming matches</h2>')
    body.append(table(['Date','Stage','Home','Away'],ups) if ups else '<p>No upcoming matches are scheduled.</p>')
    body.append("<p class='src'><a href='%s/p/%s.html'>النسخة العربية</a> · Arabic version of this page</p>"%(B,slug))
    body.append('</div></div></main>')
    open(ROOT+'/en/p/'+slug+'.html','w',encoding='utf-8').write(hd+'\n'.join(body)+tail)
    made.append(slug)
print('written',len(made))
