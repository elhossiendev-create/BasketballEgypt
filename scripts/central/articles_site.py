# -*- coding: utf-8 -*-
# Show campaign/awareness articles next to the news on the homepage and on match/preview pages.
# Idempotent (markers). Usage: articles_site.py ROOT
import sys,os,re,sqlite3,html
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
P=R+'/p/'
c=sqlite3.connect('/tmp/central/multi_v3.db')

def title_of(path):
    try: s=open(path,encoding='utf8').read()
    except Exception: return None
    m=re.search(r"<h1[^>]*>(.*?)</h1>",s,re.S)
    if not m: return None
    t=re.sub(r'<[^>]+>','',m.group(1))
    return ' '.join(html.unescape(t).split())

AR=[('16-days-activism.html','حملة 16 يومًا من النشاط: ملف كامل')]+[( '16days-day-%02d.html'%i,None) for i in range(1,10)]+[
 ('safety-girls-code.html',None),('safety.html',None),('safety-self-protection.html',None),('safety-youth-players.html',None)]
EN=[('en-16-days-activism.html','16 Days of Activism: full dossier')]+[('en-16days-day-%02d.html'%i,None) for i in range(1,10)]+[('safety-girls-code-en.html',None)]
def build(lst):
    out=[]
    for slug,label in lst:
        f=P+slug
        if not os.path.exists(f): continue
        out.append((slug,label or title_of(f) or slug))
    return out
ARTS_AR=build(AR); ARTS_EN=build(EN)

CSS=('<style data-artx="1">.artx{margin:26px 0 6px;border-radius:14px;padding:16px 18px;background:#FFF4E8;border:1px solid #F0D6BE}'
     '.artx.hot{background:#FFEAD6;border:2px solid #E8590C}'
     '.artx h3{margin:0 0 4px;font-size:18px;color:#1B2A41}'
     '.artx .axs{margin:0 0 10px;font-size:13px;color:#7A3A08}'
     '.artx ul{margin:0;padding:0 18px 0 0;list-style:none}'
     '.artx li{margin:0 0 8px;line-height:1.6}'
     '.artx li a{color:#1B2A41;font-weight:700;text-decoration:none}'
     '.artx li a:hover{color:#E8590C}</style>')

def block(arts,n,title,sub,hot=False,prefix='p/'):
    lis=''.join('<li><a href="%s%s">%s</a></li>'%(prefix,slug,E(t)) for slug,t in arts[:n])
    return ('<!--ARTX--><div class="artx%s"><h3>%s</h3><p class="axs">%s</p><ul>%s</ul></div><!--/ARTX-->'
            %(' hot' if hot else '',E(title),E(sub),lis))

def cards(arts,n,title,sub,prefix='p/',cta='اقرأ المقال ←',tag16='حملة 16 يومًا',tagf='ملف توعوي'):
    h='<!--ARTXC--><h2 class="sec">%s</h2><div class="news">'%(E(title),)
    for slug,t in arts[:n]:
        tag=tag16 if '16' in slug else tagf
        h+=('<div class="nw"><small>%s</small><h3><a href="%s%s">%s</a></h3><p><a href="%s%s">%s</a></p></div>'
            )%(E(tag),prefix,slug,E(t),prefix,slug,E(cta))
    return h+'</div><!--/ARTXC-->'

def insert_after_div(s,start_idx,payload):
    i=start_idx+len('<div class="news">'); depth=1
    pat=re.compile(r'<div\b|</div>')
    while depth>0:
        m=pat.search(s,i)
        if not m: return s
        depth += -1 if m.group(0).startswith('</') else 1
        i=m.end()
    return s[:i]+payload+s[i:]

def homepage(fn,arts,title,sub,prefix,cta):
    p=R+'/'+fn
    try: s=open(p,encoding='utf8').read()
    except Exception as e:
        print('skip',fn,e); return 0
    s=re.sub(r'<!--ARTXC-->.*?<!--/ARTXC-->','',s,flags=re.S)
    if 'data-artx="1"' not in s: s=s.replace('</head>',CSS+'</head>',1)
    idx=s.rfind('<div class="news">')
    if idx<0:
        print('no news grid',fn); return 0
    s=insert_after_div(s,idx,cards(arts,6,title,sub,prefix,cta))
    open(p,'w',encoding='utf8').write(s); return 1

def homepage2(fn,arts,title,sub,prefix,cta,t16,tf):
    p=R+'/'+fn
    try: s=open(p,encoding='utf8').read()
    except Exception as e:
        print('skip',fn,e); return 0
    s=re.sub(r'<!--ARTXC-->.*?<!--/ARTXC-->','',s,flags=re.S)
    if 'data-artx="1"' not in s: s=s.replace('</head>',CSS+'</head>',1)
    idx=s.rfind('<div class="news">')
    if idx<0: print('no news grid',fn); return 0
    s=insert_after_div(s,idx,cards(arts,6,title,sub,prefix,cta,t16,tf))
    open(p,'w',encoding='utf8').write(s); return 1
nh=homepage2('index.html',ARTS_AR,'مقالات وملفات من الموقع','حملة 16 يومًا من النشاط، وملفات التوعية وحماية اللاعبات.','p/','اقرأ المقال ←','حملة 16 يومًا','ملف توعوي')
ne=homepage2('en/index.html',ARTS_EN,'Articles and dossiers','The 16 Days of Activism dossier and player-protection files.','p/','Read the article →','16 Days','Safety file')

rows={}
for mid,rid,mx,tn,ta,tb in c.execute("""select m.id,t.region_id,ag.max_age,t.name_ar,ta.name_ar,tb.name_ar
 from matches m join tournaments t on t.id=m.tournament_id join age_groups ag on ag.id=t.age_group_id
 join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id"""):
    rows[mid]=(rid or 0,mx or 99,(tn or '')+' '+(ta or '')+' '+(tb or ''))

n1=n2=n3=0
for fn in os.listdir(P):
    m=re.match(r'm-(\d+)\.html$',fn)
    if not m: continue
    mid=int(m.group(1)); rid,mx,txt=rows.get(mid,(0,99,''))
    girls=('ناشئات' in txt) or ('بنات' in txt)
    young=(rid==2 and (mx<=13 or girls))
    if young and girls:
        blk=block(ARTS_AR,10,'مقالات مهمة لمباريات البنات (براعم القاهرة)','حملة 16 يومًا وملفات التوعية وحماية اللاعبات.',True,''); n3+=1
    elif young:
        blk=block(ARTS_AR,8,'مقالات مهمة لبراعم القاهرة','حملة 16 يومًا وملفات التوعية وحماية اللاعبات.',True,''); n2+=1
    else:
        blk=block(ARTS_AR,4,'مقالات ذات صلة','حملة 16 يومًا من النشاط وملفات التوعية على الموقع.',False,''); n1+=1
    p=P+fn; s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--ARTX-->.*?<!--/ARTX-->','',s,flags=re.S)
    if 'data-artx="1"' not in s: s=s.replace('</head>',CSS+'</head>',1)
    i=s.find('</main>')
    if i<0: continue
    open(p,'w',encoding='utf8').write(s[:i]+blk+s[i:])

np_=0
for fn in os.listdir(P):
    if not re.match(r'news-preview-\d+\.html$',fn): continue
    p=P+fn; s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--ARTX-->.*?<!--/ARTX-->','',s,flags=re.S)
    if 'data-artx="1"' not in s: s=s.replace('</head>',CSS+'</head>',1)
    mid=int(re.search(r'news-preview-(\d+)\.html$',fn).group(1))
    rid,mx,txt=rows.get(mid,(0,99,''))
    hot=(rid==2 and (mx<=13 or ('ناشئات' in txt or 'بنات' in txt)))
    blk=block(ARTS_AR,8 if hot else 4,'مقالات مهمة للبراعم والبنات' if hot else 'مقالات ذات صلة','حملة 16 يومًا وملفات التوعية وحماية اللاعبات.',hot,'')
    i=s.find('<section class="related">')
    if i<0: continue
    open(p,'w',encoding='utf8').write(s[:i]+blk+s[i:]); np_+=1
print('home',nh,ne,'match',n1,n2,n3,'preview',np_)
