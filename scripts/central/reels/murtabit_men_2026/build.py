import os, subprocess, json
OUT="/tmp/reel4"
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
.big{position:relative;font-size:82px;line-height:1.28;font-weight:900}
.mid{position:relative;font-size:58px;line-height:1.35;font-weight:800;margin-top:26px}
.date{position:relative;font-size:64px;font-weight:900;color:#E8590C;margin-top:26px}
.sub{position:relative;font-size:44px;font-weight:700;opacity:.92;margin-top:26px}
.row{position:relative;display:flex;justify-content:space-between;align-items:center;width:100%;
 background:rgba(255,244,232,.07);border:3px solid rgba(232,89,12,.55);border-radius:26px;padding:26px 34px;margin-bottom:22px}
.tn{font-size:44px;font-weight:800}
.tc{font-size:44px;font-weight:900;color:#FFC9A8}
.foot{position:absolute;bottom:70px;font-size:34px;opacity:.6}
.cheer{position:relative;margin-top:44px;width:100%;background:linear-gradient(135deg,#1B2A41 0%,#22364f 55%,#E8590C 190%);
 border:4px solid #E8590C;border-radius:26px;padding:30px 26px 34px}
.cheer1{display:block;font-size:54px;font-weight:900}
.cheer2{display:block;font-size:36px;font-weight:800;color:#FFC9A8;margin-top:12px}
.latin{position:relative;font-size:66px;font-weight:900;color:#E8590C;letter-spacing:1px}
"""
def card(inner, foot="Egy Basketball"):
    return ("<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'><style>%s</style></head>"
            "<body><div class='topbar'></div>%s<div class='foot'>%s</div></body></html>" % (CSS, inner, foot))

CARDS = [
 (7.5, "<div class='kicker'>دوري المرتبط رجال — النهائي</div><div class='big'>الاتحاد السكندري <bdi>×</bdi> الأهلي</div><div class='date'>موسم ٢٠٢٦</div>"),
 (8.0, "<div class='kicker'>الماتش الأول — ٢٥ نوفمبر ٢٠٢٦</div><div class='row'><span class='tn'>الاتحاد</span><span class='tc'>٦٩ – ٦٣</span><span class='tn'>الأهلي</span></div>"),
 (8.0, "<div class='kicker'>الماتش التاني — ٢٧ نوفمبر ٢٠٢٦</div><div class='row'><span class='tn'>الاتحاد</span><span class='tc'>٩٦ – ٨٤</span><span class='tn'>الأهلي</span></div>"),
 (8.5, "<div class='kicker'>الماتش التالت — ٣٠ نوفمبر ٢٠٢٦</div><div class='row'><span class='tn'>الاتحاد</span><span class='tc'>٨٠ – ٧٦</span><span class='tn'>الأهلي</span></div><div class='sub'>الماتش الحاسم</div>"),
 (8.5, "<div class='kicker'>السلسلة</div><div class='row'><span class='tn'>فوز الاتحاد</span><span class='tc'>٣</span></div><div class='row'><span class='tn'>فوز الأهلي</span><span class='tc'>٠</span></div>"),
 (8.0, "<div class='kicker'>في ثلاث مباريات</div><div class='mid'>الاتحاد كسب السلسلة<br>بثلاثة انتصارات متتالية</div>"),
 (8.5, "<div class='kicker'>دوري المرتبط رجال ٢٠٢٦</div><div class='big'>الاتحاد بطل دوري المرتبط</div><div class='cheer'><span class='cheer1'>٣ – ٠ في السلسلة</span><span class='cheer2'>٢٥ و٢٧ و٣٠ نوفمبر ٢٠٢٦</span></div><div class='latin' style='margin-top:30px'>egybasketball.com</div>"),
]
def main(only=None):
    segs=[]
    for i,(dur,inner) in enumerate(CARDS,1):
        if only and i not in only:
            segs.append(os.path.join(OUT,"seg%02d.mp4"%i)); continue
        h=os.path.join(OUT,"c%d.html"%i); open(h,"w",encoding="utf-8").write(card(inner))
        png=os.path.join(OUT,"c%d.png"%i)
        subprocess.run(["google-chrome","--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
            "--force-device-scale-factor=1","--window-size=1080,1920","--screenshot="+png,"file://"+h],
            check=True,capture_output=True)
        seg=os.path.join(OUT,"seg%02d.mp4"%i); segs.append(seg)
        subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-t",str(dur),"-i",png,"-vf",
            "scale=1080:1920,setsar=1,fps=30,fade=t=in:st=0:d=0.3:color=0x1B2A41,fade=t=out:st=%.2f:d=0.3:color=0x1B2A41"%(dur-0.3),
            "-c:v","libx264","-pix_fmt","yuv420p","-r","30",seg],check=True)
        print("card",i,"ok")
    lst=os.path.join(OUT,"list.txt"); open(lst,"w").write("".join("file '%s'\n"%s for s in segs))
    total=sum(d for d,_ in CARDS); print("total",total)
    vid=os.path.join(OUT,"video.mp4")
    subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-c","copy",vid],check=True)
    return total
if __name__=="__main__":
    import sys
    only=set(int(x) for x in sys.argv[1:]) or None
    print("TOTAL",main(only))
