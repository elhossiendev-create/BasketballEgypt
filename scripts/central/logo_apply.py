import re,sys,os,glob
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
B='https://egybasketball.com/'
ICONS=("<link data-logo-icons='1' href='%sfavicon.ico' rel='icon' sizes='any'/><link href='%sfavicon.svg' rel='icon' type='image/svg+xml'/>"
 "<link href='%sfavicon-32.png' rel='icon' type='image/png' sizes='32x32'/><link href='%sapple-touch-icon.png' rel='apple-touch-icon' sizes='180x180'/>")%(B,B,B,B)
ICON_RE=re.compile(r"<link[^>]*rel=['\"](?:shortcut )?(?:icon|apple-touch-icon)['\"][^>]*/?>",re.I)
IMG='<img data-logo="1" src="%simg/logo-b-64.png" width="38" height="38" alt="" style="width:38px;height:38px;vertical-align:middle;margin-inline-end:10px;border-radius:10px;background:#FFF4E8;padding:3px;box-sizing:border-box;border:2px solid #E8590C">'%B
HDR_RE=re.compile(r'(<div class="h1x"><a href=\'[^\']*\'>)(Egy Basketball)(</a></div>)')
IMG_OLD=re.compile(r'<img data-logo="1"[^>]*>')
BALLS=re.compile(r"\.hdr:before\{content:'\\1F3C0  \\1F3C6  \\1F3C0';[^}]*\}")
n=0;h=0;nb=0
for p in glob.glob(ROOT+'/**/*.html',recursive=True):
    s=open(p,encoding='utf8').read();o=s
    if 'data-logo-icons' not in s and '</head>' in s:
        s=ICON_RE.sub('',s)
        s=s.replace('</head>',ICONS+'</head>',1)
    s2=IMG_OLD.sub(lambda m:IMG,s)
    s=s2
    if BALLS.search(s):
        s=BALLS.sub('',s);nb+=1
    if 'data-logo="1"' not in s:
        s2=HDR_RE.sub(lambda m:m.group(1)+IMG+m.group(2)+m.group(3),s,1)
        if s2!=s: h+=1; s=s2
    if s!=o: open(p,'w',encoding='utf8').write(s);n+=1
print('logo_apply files',n,'headers',h,'balls_removed',nb)
