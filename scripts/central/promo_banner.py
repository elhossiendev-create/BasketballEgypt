# -*- coding: utf-8 -*-
"""Internal promo card (academy + return-to-basket) before </main> on Arabic pages. Idempotent (marker). Usage: promo_banner.py ROOT [relative files...]  (no files = all Arabic pages)"""
import re,sys,os
ROOT=sys.argv[1].rstrip('/'); ONLY=sys.argv[2:]
SKIP=('/.git','en-academy-back-to-basket','en-return-to-basket','academy-back-to-basket','return-to-basket','register-venue','/p/contact.html','/p/about.html')
CSS="<style>.pm{max-width:760px;margin:22px auto;padding:0 10px;font-family:inherit}.pm *{box-sizing:border-box}.pm .pb{display:flex;gap:12px}.pm a.pc{flex:1;display:block;text-decoration:none;border-radius:14px;padding:14px 14px 12px;border:2px solid #E8590C;background:#FFF4E8;color:#1B2A41!important;position:relative}.pm a.pc.dk{background:#1B2A41;border-color:#1B2A41;color:#fff!important}.pm .tg{display:inline-block;background:#E8590C;color:#fff;border-radius:20px;padding:1px 9px;font-size:11px;font-weight:800;margin-bottom:6px}.pm b{display:block;font-size:17px;line-height:1.4}.pm span.d{display:block;font-size:13px;opacity:.9;margin:4px 0 8px;line-height:1.6}.pm span.go{display:inline-block;background:#E8590C;color:#fff;border-radius:10px;padding:6px 14px;font-weight:800;font-size:13px}.pm a.pc.dk span.go{background:#E8590C}@media(max-width:600px){.pm .pb{flex-direction:column}}</style>"
def block(pre):
    return ("<!--PROMO-->"+CSS+"<div class='pm' dir='rtl'><div class='pb'>"
     "<a class='pc dk' href='%sacademy-back-to-basket.html'><b>العودة للسلة</b><span class='d'>أكاديمية كرة سلة خاصة في القاهرة: تدريب فردي أو لمجموعة، في المكان اللي يناسبك.</span><span class='go'>اعرف أكتر</span></a>"
     "<a class='pc' href='%sreturn-to-basket.html'><span class='tg'>سجّل مجاناً</span><b>ارجع للباسكت</b><span class='d'>نفسك تلعب كرة سلة تاني؟ اختار منطقتك ونكوّن مجموعة قريبة منك.</span><span class='go'>سجّل دلوقتي</span></a>"
     "</div></div><!--/PROMO-->")%(pre,pre)
def block_en(pre):
    return ("<!--PROMO-->"+CSS.replace("font-family:inherit","font-family:inherit;direction:ltr;text-align:left")+"<div class='pm' dir='ltr'><div class='pb'>"
     "<a class='pc dk' href='%sen-academy-back-to-basket.html'><b>Back to Basket</b><span class='d'>A private basketball academy in Cairo: individual or group training, at a place that suits you.</span><span class='go'>Learn more</span></a>"
     "<a class='pc' href='%sen-return-to-basket.html'><span class='tg'>Free sign-up</span><b>Return to Basket</b><span class='d'>Want to play basketball again? Pick your area and we form a group near you.</span><span class='go'>Sign up</span></a>"
     "</div></div><!--/PROMO-->")%(pre,pre)
n=0
files=[]
if ONLY: files=[os.path.join(ROOT,f) for f in ONLY]
else:
    for dp,_,fs in os.walk(ROOT):
        for f in fs:
            if f.endswith('.html'): files.append(os.path.join(dp,f))
for p in files:
    rel='/'+os.path.relpath(p,ROOT)
    if any(k in rel for k in SKIP): continue
    s=open(p,encoding='utf-8',errors='surrogateescape').read()
    en=("lang='en'" in s[:600] or 'lang="en"' in s[:600])
    if not en and "lang='ar'" not in s and 'lang="ar"' not in s: continue
    if en and not rel.startswith('/en/'): continue
    if rel.startswith('/en/') and not en: continue
    if '</main>' not in s: continue
    d=os.path.dirname(os.path.relpath(p,ROOT))
    pre='p/' if d=='' else ('' if d=='p' else '../p/')
    if en: pre='p/' if d=='en' else ''
    s2=re.sub(r'<!--PROMO-->.*?<!--/PROMO-->','',s,flags=re.S)
    s2=s2.replace('</main>',(block_en(pre) if en else block(pre))+'</main>',1)
    if s2!=s: open(p,'w',encoding='utf-8',errors='surrogateescape').write(s2); n+=1
print('promo pages',n)
