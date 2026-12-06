"""Home banner (AR index.html + EN en/index.html, class cdb, match 2900) shows the live/interim or final score. State: /tmp/central/ban2900.json {"label_ar","label_en","a","b"} (a = Ittihad Alexandria team_a, b = Al Ahly) used while matches.score_a is NULL; once the DB has a final score it shows the final result. Idempotent. Usage: ROOT"""
import sqlite3,sys,re,json,os
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
c=sqlite3.connect('/tmp/central/multi_v3.db')
sa,sb=c.execute("select score_a,score_b from matches where id=2900").fetchone()
st=json.load(open('/tmp/central/ban2900.json')) if os.path.exists('/tmp/central/ban2900.json') else None
if sa is not None:
    a,b,fin=sa,sb,True
elif st: a,b,fin=st['a'],st['b'],False
else: sys.exit()
ST='style="font-size:20px;font-weight:800;margin:4px 0;color:#fff"'
for f,ar in (('index.html',True),('en/index.html',False)):
    p=R+'/'+f; s=open(p,encoding='utf8').read()
    i=s.find('<div class="cdb" data-l="%s"'%('ar' if ar else 'en'))
    if i<0: continue
    j=s.find('<div class="bsh">',i); seg=s[i:j]; o=seg
    if ('الاتحاد السكندري' not in seg) and ('Ittihad Alexandria' not in seg): continue  # banner already swapped to another event
    seg=re.sub(r'<!--SC-->.*?<!--/SC-->','',seg,flags=re.S)
    seg=re.sub(r'<!--CH-->.*?<!--/CH-->','',seg,flags=re.S)
    if ar:
        names=('الاتحاد السكندري','الأهلي'); lab='النتيجة النهائية' if fin else st['label_ar']; note='انتهت المباراة' if fin else 'المباراة مستمرة'
        win=(names[0] if a>b else names[1]); note=('انتهت المباراة، فاز %s'%win) if fin else note
    else:
        names=('Ittihad Alexandria','Al Ahly'); lab='Final score' if fin else st['label_en']; note='Full time' if not fin else 'Full time'
        win=(names[0] if a>b else names[1]); note=('Full time: %s win'%win) if fin else 'Match in progress'
    blk='<!--SC--><p class="sc" %s>%s%s %s - %s %s</p><!--/SC-->'%(ST,'' if fin else lab+': ',names[0],a,b,names[1])
    seg=seg.replace('<div class="cdc" style="display:none">','<div class="cdc">').replace('<div class="cdc">',blk+'<div class="cdc" style="display:none">',1)
    seg=re.sub(r'<p class="nt">[^<]*</p>','<p class="nt">%s</p>'%note,seg,count=1)
    if fin:
        ch='<!--CH--><p class="chm" style="background:#E8590C;color:#fff;border-radius:10px;padding:8px 12px;font-weight:800;font-size:17px;text-align:center;margin:0 0 8px">%s</p><!--/CH-->'%('🏆 البطل - الاتحاد السكندري' if ar else '🏆 Champion - Ittihad Alexandria')
        k=seg.find('>')+1; seg=seg[:k]+ch+seg[k:]
    s=s[:i]+seg+s[j:]; open(p,'w',encoding='utf8').write(s); print(f,'ok')
