import os, subprocess, json
OUT="/tmp/reel2"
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


# ---- الموعد من الداتا، مش مكتوب بالإيد (قاعدة المستخدم 14 ديسمبر 2026)
import sqlite3 as _sq
def _match_row(mid=2907):
    c=_sq.connect('/tmp/central/multi_v3.db'); c.row_factory=_sq.Row
    return c.execute("""select m.match_date,m.match_time,ta.name_ar a,tb.name_ar b,t.name_ar tn
                   from matches m left join teams ta on ta.id=m.team_a_id
                   left join teams tb on tb.id=m.team_b_id
                   join tournaments t on t.id=m.tournament_id where m.id=?""",(mid,)).fetchone()
_AR_D='٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(_AR_D[int(ch)] if ch.isdigit() else ch for ch in str(n))
_MONTHS=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
_DAYS=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def date_ar(iso):
    import datetime as _dt
    d=_dt.date.fromisoformat(iso)
    return '%s<br>%s %s %s'%(_DAYS[d.weekday()],ar(d.day),_MONTHS[d.month-1],ar(d.year))
def time_ar(t):
    if not t: return 'الموعد لم يُعلن'
    h,m=t.split(':')[:2]; h=int(h); mm=int(m)
    part='صباحًا' if h<12 else 'مساءً'
    return 'الساعة %s:%s %s'%(ar(h%12 or 12),ar('%02d'%mm),part)
_M=_match_row()
DB_TIME_CARD = (5.0, "<div class='kicker'>الموعد</div><div class='big'>%s</div><div class='sub'>%s</div>"%(date_ar(_M['match_date']), time_ar(_M['match_time'])))
CARDS = [
 (5.0, "<div class='kicker'>كأس السوبر المصري لكرة السلة — رجال</div><div class='big'>الأهلي <bdi>×</bdi> الزمالك</div><div class='date'>موسم ٢٠٢٥ – ٢٠٢٦</div>"),
 DB_TIME_CARD,
 (4.6, "<div class='kicker'>الملعب</div><div class='mid'>الصالة الرئيسية<br>مجمع صالات الدكتور حسن مصطفى</div>"),
 (3.8, "<div class='kicker'>سجل المواجهات</div><div class='big'>٤ مواجهات موثقة<br>في ٢٠٢٦</div>"),
 (5.2, "<div class='kicker'>٢٦ يناير ٢٠٢٦ — دوري السوبر</div><div class='row'><span class='tn'>الأهلي</span><span class='tc'>٨٩ – ٨٨</span><span class='tn'>الزمالك</span></div><div class='sub'>الجولة ١١ — الدور الترتيبي</div>"),
 (5.2, "<div class='kicker'>١٧ أبريل ٢٠٢٦ — كأس مصر</div><div class='row'><span class='tn'>الأهلي</span><span class='tc'>٦٠ – ٧١</span><span class='tn'>الزمالك</span></div><div class='sub'>نصف النهائي</div>"),
 (5.2, "<div class='kicker'>٢٦ أكتوبر ٢٠٢٦ — دوري المرتبط</div><div class='row'><span class='tn'>الأهلي</span><span class='tc'>٨٩ – ٧٧</span><span class='tn'>الزمالك</span></div><div class='sub'>ربع النهائي — ذهاب</div>"),
 (5.2, "<div class='kicker'>٦ نوفمبر ٢٠٢٦ — دوري المرتبط</div><div class='row'><span class='tn'>الأهلي</span><span class='tc'>٧٨ – ٦١</span><span class='tn'>الزمالك</span></div><div class='sub'>ربع النهائي — إياب</div>"),
 (4.6, "<div class='kicker'>حصيلة ٢٠٢٦</div><div class='row'><span class='tn'>فوز الأهلي</span><span class='tc'>٣</span></div><div class='row'><span class='tn'>فوز الزمالك</span><span class='tc'>١</span></div>"),
 (4.6, "<div class='kicker'>قرار الاتحاد</div><div class='mid'>السماح بمشاركة اللاعب المحترف<br>بدءًا من مباراة السوبر</div>"),
 (4.6, "<div class='kicker'>بعد السوبر</div><div class='mid'>دوري الممتاز رجال ٢٠٢٦ – ٢٠٢٧<br>ينطلق ١٨ ديسمبر ٢٠٢٦</div>"),
 (5.2, "<div class='kicker'>الأهلي × الزمالك</div><div class='big'>١٤ ديسمبر</div><div class='cheer'><span class='cheer1'>كأس السوبر المصري</span><span class='cheer2'>الصالة الرئيسية — مجمع د. حسن مصطفى</span></div><div class='latin' style='margin-top:34px'>egybasketball.com</div>"),
]
# ---- توقيتات الكروت من ملف بيانات (قاعدة المستخدم: مفيش أرقام ثابتة في سكربت التوليد)
_TM=os.environ.get('REEL_TIMING')
if _TM and os.path.exists(_TM):
    _d=json.load(open(_TM,encoding='utf8'))
    assert len(_d)==len(CARDS), 'عدد التوقيتات لازم يساوي عدد الكروت'
    CARDS=[(float(x),c[1]) for x,c in zip(_d,CARDS)]
    print('timing override',_d,'total',sum(_d))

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
