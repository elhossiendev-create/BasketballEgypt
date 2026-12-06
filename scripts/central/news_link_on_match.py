import os,re,sys,sqlite3,html
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
db=sqlite3.connect('/tmp/central/multi_v3.db')
# published news items linked to a match: preview-<mid>, match-<mid>
items={}  # mid -> {'match':title,'preview':title}
for slug,title,status in db.execute("select slug,title_ar,status from news where status='published'"):
    m=re.match(r'^(preview|match)-(\d+)$',slug or '')
    if not m or not title: continue
    kind,mid=m.group(1),m.group(2)
    if not os.path.exists(os.path.join(ROOT,'p','news-%s.html'%slug)): continue
    items.setdefault(mid,{})[kind]=title
MARK_S='<!--NEWSLINK-->'; MARK_E='<!--/NEWSLINK-->'
mark_re=re.compile(re.escape(MARK_S)+r'.*?'+re.escape(MARK_E),re.S)
changed=0
for mid,kinds in items.items():
    fp=os.path.join(ROOT,'p','m-%s.html'%mid)
    if not os.path.exists(fp): continue
    s=open(fp,encoding='utf-8').read()
    s2=mark_re.sub('',s)  # strip previous injected block
    # build links: result first, then preview
    links=[]
    if 'match' in kinds:
        links.append('<p>%s<a href="news-match-%s.html">اقرأ الخبر: %s</a></p>'%('',mid,html.escape(kinds['match'])))
    if 'preview' in kinds:
        links.append('<p><a href="news-preview-%s.html">اقرأ خبر المعاينة: %s</a></p>'%(mid,html.escape(kinds['preview'])))
    # skip if the page already links the same news (e.g. seo_pages injected them)
    body_has=any(('href="news-%s-%s.html"'%(k,mid)) in s2 for k in kinds)
    if links and not body_has:
        i=s2.find('id="mcard"')
        if i<0:
            open(fp,'w',encoding='utf-8').write(s2); changed+=1; continue
        j=s2.find('<p>',i)
        if j<0: j=s2.find('<p ',i)
        if j>=0:
            s2=s2[:j]+MARK_S+''.join(links)+MARK_E+s2[j:]
    if s2!=s:
        open(fp,'w',encoding='utf-8').write(s2); changed+=1
print('news_link_on_match: %d pages updated, %d matches with news'%(changed,len(items)))
