#!/usr/bin/env python3
# Byline on hand-written editorial pages + contact page cleanup (no phone). Idempotent. Usage: byline_contact.py /tmp/gm
import re,sys,glob,os
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
AR='إعداد: الحسين محمود محمد'; EN='Prepared by: Elhossien Mohamed'
STYLE='margin:2px 0 10px;font-size:14px;color:#1B2A41;font-weight:700'
# auto-generated or reference pages: never get a byline
AUTO_NEWS=re.compile(r'^news-(leader|nataej|qadema)')
SKIP={'news.html','learn.html','learn-guides.html','safety.html','basketball-egypt.html','basketball-websites.html','basketball-glossary.html','basketball-champions.html','afrobasket-champions.html','basketball-olympic-champions.html','basketball-world-cup-champions.html','eurobasket-champions.html','fiba-americup-champions.html','fiba-asia-cup-champions.html','fiba-oceania-champions.html','basketball-players-number.html','basketball-research.html'}
def editorial(n):
    if n in SKIP: return False
    if n.startswith('news-'): return not AUTO_NEWS.match(n)
    return n.startswith(('basketball-','learn-','safety-','coach-month','coach-ali')) or n in ('what-is-basketball.html','court-and-positions.html','get-back-into-basketball.html')
PAT=re.compile(r"<!--BY-->.*?<!--/BY-->",re.S)
BODY=re.compile(r"(<div class='post-body entry-content[^>]*>)")
done=0
for d,pre,txt in (('p','',AR),('en/p','en-',EN)):
    for f in glob.glob(ROOT+'/'+d+'/*.html'):
        n=os.path.basename(f)
        if pre:
            if not n.startswith(pre): continue
            n=n[len(pre):]
        if not editorial(n): continue
        s=open(f,encoding='utf8').read()
        _txt=EN if n.endswith('-en.html') else txt
        ctxt='للتواصل: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a>' if _txt==AR else 'Contact: <a href="mailto:egyptbasketballhub@gmail.com" style="color:#E8590C;text-decoration:none;font-weight:700">egyptbasketballhub@gmail.com</a>'
        blk='<!--BY--><p class="by" style="%s">%s</p><p class="byc" style="margin:0 0 10px;font-size:13px;color:#6b7280">%s</p><!--/BY-->'%(STYLE,_txt,ctxt)
        if '<!--BY-->' in s: s2=PAT.sub(blk,s,1)
        else:
            m=BODY.search(s)
            if not m: continue
            s2=s[:m.end()]+blk+s[m.end():]
        if s2!=s: open(f,'w',encoding='utf8').write(s2); done+=1
print('byline pages changed',done)
# contact: no phone, title "تواصل معنا"
PH=re.compile(r'<div class="cd"><b>(?:التليفون|Phone)</b><a href="tel:[^"]*"[^>]*>[^<]*</a></div>')
c=0
for f,old,new in ((ROOT+'/p/contact.html','اتصل بنا','تواصل معنا'),(ROOT+'/en/p/en-contact.html',None,None),(ROOT+'/p/basketball-egypt.html','اتصل بنا','تواصل معنا')):
    if not os.path.exists(f): continue
    s=open(f,encoding='utf8').read(); s2=PH.sub('',s)
    s2=re.sub(r'<p style="[^"]*">📞 التليفون / واتساب: <a dir="ltr" href="tel:[^"]*">[^<]*</a><br>(&#9993;&#65039; )',r'<p style="background:#FFF4E8;border-right:4px solid #E8590C;padding:10px 14px;border-radius:8px;font-size:18px">\1',s2)
    if old and 'contact' in f: s2=s2.replace(old,new)
    if s2!=s: open(f,'w',encoding='utf8').write(s2); c+=1
print('contact pages changed',c)
