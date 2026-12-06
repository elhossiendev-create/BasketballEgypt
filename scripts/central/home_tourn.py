# Homepage tournaments row: add "coming soon" entries after Murtabit (owner instruction 2026-11-30):
# Egyptian Super Cup men, Premier League men, Premier League women. No links (no data/pages yet).
# Idempotent marked block <!--TNS-->. AR + EN. Usage: home_tourn.py ROOT
import sys,re
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
def row(name,soon):
    return ('<div class="tl2"><span class="tn" style="border-bottom:1px dotted #E8590C">%s</span>'
            '<span><small style="color:#E8590C;font-weight:700">%s</small></span></div>')%(name,soon)
def lrow(name,href):
    return '<div class="tl2"><a class="tn" href="%s">%s</a></div>'%(href,name)
def crow(name,res,st):
    return ('<div class="tl2"><a class="tn" href="%s" style="color:inherit!important;text-decoration:none;border-bottom:1px dotted #E8590C">%s</a>'
            '<span><a href="%s">النتائج</a><a href="%s">الترتيب</a></span></div>')%(res,name,res,st)
CSS='<style>.hm .r1 .tl2{padding:6px 8px;margin-bottom:5px;font-size:14px;gap:4px}.hm .r1 .tl2 span a{font-size:12px;padding:2px 8px}</style>'
# audited against DB 2026-12-01: t52 (Premier B women) and t87 (Murtabit women) have data; Premier men / Premier women have no tournament -> hidden
BLOCKS={
 'ar':'<!--TNS-->'+CSS+lrow('السوبر المصري رجال','p/super-men.html')+crow('الدوري الممتاز ب سيدات','p/results.html#d-premier-b-women','p/standings.html#d-premier-b-women')+crow('دوري المرتبط سيدات','p/results.html#d-murtabit-women','p/z-ebf-murtabit-r8.html')+'<!--/TNS-->',
 'en':'<!--TNS-->'+CSS+lrow('Egyptian Super Cup, men','../p/super-men.html')+'<!--/TNS-->'}
ANCH={'ar':'<div class="tl2"><a class="tn" href="p/results.html#d-murtabit-men"','en':'<div class="tl2"><a class="tn" href="p/en-results.html#d-murtabit-men"'}
for f,lang in (('index.html','ar'),('en/index.html','en')):
    p=R+'/'+f
    try: s=open(p,encoding='utf8').read()
    except Exception as e: print('skip',f,e); continue
    if '<!--TNS-->' in s:
        s=re.sub(r'<!--TNS-->.*<!--/TNS-->',lambda m:BLOCKS[lang],s,count=1,flags=re.S)
    else:
        i=s.find(ANCH[lang])
        if i<0: print(f,'anchor missing'); continue
        d=0;k=i
        while True:
            a=s.find('<div',k); b=s.find('</div>',k)
            if a>=0 and a<b: d+=1;k=a+4
            else: d-=1;k=b+6
            if d==0: break
        s=s[:k]+BLOCKS[lang]+s[k:]
    open(p,'w',encoding='utf8').write(s)
    print(f,'tournaments row expanded')
