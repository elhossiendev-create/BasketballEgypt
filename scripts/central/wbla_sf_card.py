# -*- coding: utf-8 -*-
"""1080x1350 post card for the WBLA semi-final result (Ferroviario into the final).
Rendered with headless Chrome so the Arabic is shaped correctly.
Usage: python3 scripts/central/wbla_sf_card.py OUT.png
"""
import os,subprocess,sys,tempfile
out=sys.argv[1] if len(sys.argv)>1 else '/downloads/wbla-sf-ferroviario.png'
HTML='''<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8">
<style>
@font-face{font-family:K;src:url(file:///usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf)}
@font-face{font-family:KR;src:url(file:///usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:radial-gradient(120% 90% at 50% 0%,#26405f 0%,#16243a 55%,#0d1727 100%);
 font-family:KR,sans-serif;color:#FFF4E8;display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:64px 56px}
.brand{display:flex;align-items:center;gap:18px;font-family:K;font-size:34px;letter-spacing:.5px}
.brand i{display:block;width:64px;height:64px;border-radius:18px;background:#E8590C;color:#fff;font-style:normal;
 display:flex;align-items:center;justify-content:center;font-size:30px;font-family:K}
.mid{text-align:center;width:100%}
.kick{display:inline-block;background:#E8590C;color:#fff;font-family:K;font-size:30px;padding:10px 26px;border-radius:999px;margin-bottom:34px}
.h{font-family:K;font-size:70px;line-height:1.25;margin-bottom:26px}
.h b{color:#FFC79E}
.sc{display:flex;align-items:center;justify-content:center;gap:34px;background:#FFF4E8;border-radius:32px;padding:34px 30px;margin:6px 0 30px}
.sc div{font-family:K;font-size:44px;color:#1B2A41;line-height:1.35}
.sc .n{font-family:K;font-size:104px;color:#1B2A41}
.sc .n.w{color:#E8590C}
.sc .d{font-size:56px;color:#8a97a8}
.ft{font-family:K;font-size:40px;line-height:1.6;color:#FFE3CC}
.meta{display:flex;gap:14px;justify-content:center;font-size:30px;color:#c8d2e0;margin-top:26px}
.meta span{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);border-radius:14px;padding:10px 20px}
.foot{width:100%;display:flex;justify-content:space-between;align-items:center;font-size:26px;color:#9fb0c6;border-top:1px solid rgba(255,255,255,.14);padding-top:22px}
.foot b{font-family:K;color:#FFF4E8}
</style></head><body>
<div class="brand"><i>EB</i><span>إيجي باسكت بول</span></div>
<div class="mid">
 <div class="kick">قبل النهائي — بطولة إفريقيا للأندية سيدات 2026</div>
 <div class="h"><b>فيروفياريو مابوتو</b> إلى النهائي</div>
 <div class="sc"><div>فيروفياريو مابوتو<br><small style="font-size:26px;color:#6b7a8d">Ferroviario Maputo</small></div>
  <div class="n w">٩٣</div><div class="d">–</div><div class="n">٨٧</div>
  <div>ريج الرواندي<br><small style="font-size:26px;color:#6b7a8d">REG Women BBC</small></div></div>
 <div class="ft">النهائي ضد الفائز من الأهلي × فاب</div>
 <div class="meta"><span>صالة الأمير عبد الله الفيصل</span><span>السبت ١٩ ديسمبر ٢٠٢٦</span></div>
</div>
<div class="foot"><span>egybasketball.com</span><b>النتيجة من فيبا</b></div>
</body></html>'''
tmp=tempfile.mkdtemp(); hp=os.path.join(tmp,'c.html'); open(hp,'w',encoding='utf-8').write(HTML)
subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--hide-scrollbars',
 '--force-device-scale-factor=1.1262','--window-size=1080,1350','--screenshot='+out,'file://'+hp],check=True,capture_output=True)
print('wrote',out)
