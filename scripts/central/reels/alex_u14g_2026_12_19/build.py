# -*- coding: utf-8 -*-
"""Reel: Alexandria U14 girls finals, Sat 19 Dec 2026 (two games + MVPs).
Figures come from the FIBA box sheets (player rows, verified against the sheets' own totals).
Usage: python3 build.py   ->  /tmp/reel5/video.mp4 (1080x1920, 30fps)"""
import os,subprocess
OUT="/tmp/reel5"; os.makedirs(OUT,exist_ok=True)
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{background:#1B2A41;font-family:'Noto Kufi Arabic',sans-serif;color:#FFF4E8;direction:rtl;padding:0 80px;
 display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;position:relative}
body:before{content:'';position:absolute;inset:0;background:
 radial-gradient(circle at 50% 16%, rgba(232,89,12,.22), transparent 55%),
 repeating-linear-gradient(0deg, rgba(255,244,232,.04) 0 2px, transparent 2px 90px);}
.topbar{position:absolute;top:0;left:0;right:0;height:14px;background:#E8590C}
.kicker{position:relative;font-size:36px;color:#E8590C;font-weight:700;margin-bottom:34px}
.big{position:relative;font-size:80px;line-height:1.28;font-weight:900}
.mid{position:relative;font-size:56px;line-height:1.4;font-weight:800;margin-top:26px}
.date{position:relative;font-size:60px;font-weight:900;color:#E8590C;margin-top:26px}
.sub{position:relative;font-size:40px;font-weight:700;opacity:.92;margin-top:22px}
.row{position:relative;display:flex;justify-content:space-between;align-items:center;width:100%;
 background:rgba(255,244,232,.07);border:3px solid rgba(232,89,12,.55);border-radius:26px;padding:26px 34px;margin-bottom:20px}
.tn{font-size:42px;font-weight:800}
.tc{font-size:44px;font-weight:900;color:#FFC9A8}
.foot{position:absolute;bottom:70px;font-size:34px;opacity:.6}
.cheer{position:relative;margin-top:40px;width:100%;background:linear-gradient(135deg,#1B2A41 0%,#22364f 55%,#E8590C 190%);
 border:4px solid #E8590C;border-radius:26px;padding:30px 26px 34px}
.cheer1{display:block;font-size:54px;font-weight:900}
.cheer2{display:block;font-size:34px;font-weight:800;color:#FFC9A8;margin-top:14px}
.latin{position:relative;font-size:62px;font-weight:900;color:#E8590C;letter-spacing:1px}
.num{color:#FFC9A8;font-weight:900}
"""
def card(inner,foot="Egy Basketball"):
    return ("<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'><style>%s</style></head>"
            "<body><div class='topbar'></div>%s<div class='foot'>%s</div></body></html>"%(CSS,inner,foot))
CARDS=[
 (6.0,"<div class='kicker'>نهائيات منطقة الإسكندرية — ناشئات تحت ١٤</div><div class='big'>الجيش <bdi>×</bdi> الاتحاد<br>سموحة <bdi>×</bdi> سبورتنج</div><div class='date'>السبت ١٩ ديسمبر ٢٠٢٦</div>"),
 (7.0,"<div class='kicker'>الماتش الأول — صالة جامعة العاصمة</div><div class='row'><span class='tn'>الجيش</span><span class='tc'>٦٧ – ٦٠</span><span class='tn'>الاتحاد</span></div><div class='sub'>بعد وقت إضافي</div>"),
 (7.5,"<div class='kicker'>نجمة الماتش</div><div class='big'>ريماس أحمد</div><div class='mid'><span class='num'>٣٠</span> نقطة — <span class='num'>٧</span> متابعة — <span class='num'>٦</span> استلاب</div><div class='sub'>تقييم EF ١٨ في ٣٥ دقيقة</div>"),
 (6.5,"<div class='kicker'>هدافو الجيش</div><div class='row'><span class='tn'>ريماس أحمد</span><span class='tc'>٣٠</span></div><div class='row'><span class='tn'>مريم السيد</span><span class='tc'>٨</span></div><div class='row'><span class='tn'>يارا حسن</span><span class='tc'>٨</span></div><div class='sub'>الاتحاد: هانزادا محمد ١٤ — ريتال محمود ١٢ — أيسل هيثم ٩</div>"),
 (7.0,"<div class='kicker'>الماتش التاني — صالة سموحة</div><div class='row'><span class='tn'>سموحة</span><span class='tc'>٧٢ – ٤٩</span><span class='tn'>سبورتنج</span></div>"),
 (7.5,"<div class='kicker'>نجمة الماتش</div><div class='big'>هالة أحمد</div><div class='mid'><span class='num'>١٧</span> نقطة — <span class='num'>٢٠</span> متابعة — <span class='num'>٣</span> بلوك</div><div class='sub'>تقييم EF ١٨</div>"),
 (6.5,"<div class='kicker'>هدافو سموحة</div><div class='row'><span class='tn'>هالة أحمد</span><span class='tc'>١٧</span></div><div class='row'><span class='tn'>كينزي أسامة</span><span class='tc'>١٠</span></div><div class='row'><span class='tn'>صبا مهاب</span><span class='tc'>٩</span></div><div class='sub'>سبورتنج: لينا شريف ١٤ — فريدة السيد ١٢ — كرمة مصطفى ١١</div>"),
 (7.0,"<div class='kicker'>نهائيات الإسكندرية — ناشئات تحت ١٤</div><div class='big'>الجيش وسموحة<br>في قمة الجولة</div><div class='cheer'><span class='cheer1'>٦٧–٦٠ و ٧٢–٤٩</span><span class='cheer2'>١٩ ديسمبر ٢٠٢٦</span></div><div class='latin' style='margin-top:28px'>egybasketball.com</div>"),
]
segs=[]
for i,(dur,inner) in enumerate(CARDS,1):
    h=os.path.join(OUT,"c%d.html"%i); open(h,"w",encoding="utf-8").write(card(inner))
    png=os.path.join(OUT,"c%d.png"%i)
    subprocess.run(["google-chrome","--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
        "--force-device-scale-factor=1","--window-size=1080,1920","--screenshot="+png,"file://"+h],check=True,capture_output=True)
    seg=os.path.join(OUT,"seg%02d.mp4"%i); segs.append(seg)
    subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-t",str(dur),"-i",png,"-vf",
        "scale=1080:1920,setsar=1,fps=30,fade=t=in:st=0:d=0.3:color=0x1B2A41,fade=t=out:st=%.2f:d=0.3:color=0x1B2A41"%(dur-0.3),
        "-c:v","libx264","-pix_fmt","yuv420p","-r","30",seg],check=True)
    print("card",i,"ok")
lst=os.path.join(OUT,"list.txt"); open(lst,"w").write("".join("file '%s'\n"%s for s in segs))
total=sum(d for d,_ in CARDS); print("total",total)
vid=os.path.join(OUT,"video.mp4")
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-c","copy",vid],check=True)
print("video",vid)
