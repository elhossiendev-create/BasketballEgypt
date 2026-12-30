# DRAFT English names for the EN matches page. Built from Arabic names by rule (base-name dictionary + colour/letter suffixes).
# STATUS: draft for the owner's review. Real names in the DB (teams.name_en / team_page_link lang=en / tournaments.name_en) always win.
import re
def N(s):
    s=re.sub(r'[\u064B-\u065F]','',s or '')
    s=s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ة','ه').replace('ى','ي').replace('ئ','ي')
    s=re.sub(r'[.]',' ',s); s=re.sub(r'\( ',"(",s); s=re.sub(r' \)',')',s); return re.sub(r'\s+',' ',s).strip()
_B={
'15 مايو':'15 May','6 اكتوبر':'6th of October','ابو الهول':'Abu El Hol','ابو كبير':'Abu Kebir','اكتوبر':'October',
'اتحاد الشرطه':'Ittihad El Shorta','اكاديميه GMG':'GMG Academy','الانفوشي':'El Anfoushi','الاهلي':'Al Ahly','الاوليمبي':'Olympi',
'الاعلاميين':'El Eilameyeen','الانتاج الحربي':'El Entag El Harby','الابراهيميه':'El Ibrahimia','الاتحاد السكندري':'Ittihad Alexandria',
'البطل الاولمبي':'El Batal El Olympi','البنك الاهلي':'National Bank of Egypt','التجمع هايتس':'Tagamoa Heights','الترام':'El Tram',
'الترسانه':'El Tersana','التوفيقيه':'El Tawfiqia','الجزيره':'Gezira','الجهاد':'El Gehad','الجياد':'El Giyad','الجيش':'El Gaish',
'الخمايل':'El Khamayel','فايز الملحق':'Play-in Winner','الداخليه':'El Dakhleya','الرواد':'El Rowad','الزمالك':'Zamalek','الزهور':'Zohour','السكه الحديد':'El Sekka El Hadid',
'الشبان المسلمين':'El Shobban El Muslimeen','الشبان المسيحيه':'YMCA','الشرقيه للدخان':'El Sharqia Lel Dokhan','الشرقيه':'Sharqia','الشمس':'El Shams',
'الشيخ زايد':'Sheikh Zayed','الصفوه':'El Safwa','الصيد':'El Seid','الصيد القطاميه':'Seid Katameya','الطيران':'El Tayaran','الظاهر':'El Zaher',
'العبور':'El Obour','الغابه':'El Ghaba','الفتح':'El Fath','القاهره':'Cairo','القاهره الجديده':'New Cairo','الكهرباء':'El Kahraba',
'المسلمين':'El Muslimeen','المسيحيه':'El Maseehiya','المشروع القومي للبطل الاولمبي':'El Mashrou El Qawmi lel Batal El Olympi',
'المصريه الاتصالات':'Telecom Egypt','المصريه للاتصالات':'Telecom Egypt','المعادي':'El Maadi','المقاولون العرب':'Arab Contractors',
'المقطم':'El Mokattam','المنتصر':'El Montasser','الموهوبين':'El Mawhoubeen','النصر':'El Nasr','النوبي العام':'El Nubi El Aam','النيل':'El Nil',
'اليخت':'El Yakhet','ايروسبورت':'Aerosport','بالم هيلز':'Palm Hills','بتروجيت':'Petrojet','بتروسبورت':'Petrosport','بلاتينيوم':'Platinum',
'بلبيس':'Belbeis','بلديه المحله':'Baladeyet El Mahalla','بيجاسوس':'Pegasus','تاجان':'Tajan','تربيه رياضيه':'Tarbeya Riadeya',
'توماس النوبي':'Thomas El Nubi','جرين هيلز':'Green Hills','جولف سيتي':'Golf City','حدائق الاهرام':'Hadayek El Ahram','حلوان':'Helwan',
'دجله المعادي':'Degla Maadi','دجله النخيل':'Degla Palms','رايه':'Raya','رويال':'Royal','ريباوند':'Rebound','ريمو':'Remo','ريو':'Rio',
'زايد يونايتد':'Zayed United','زد':'Zed','سان مارك':'Saint Mark','سبورتنج':'Sporting','سكر الحوامديه':'Sokkar El Hawamdeya','سموحه':'Smouha',
'سوديك':'SODIC','سيتي كلوب':'City Club','سيتي كلوب الشروق':'City Club Shorouk','سيتي كلوب بنها':'City Club Benha',
'سيتي كلوب بني سويف':'City Club Beni Suef','صيد اكتوبر':'Seid October','صيد الدقي':'Seid Dokki','صيد القطاميه':'Seid Katameya',
'طلائع الجيش':'Talaea El Gaish','طنطا':'Tanta','طوخ':'Toukh','ع بجامعه الزقازيق':'Zagazig University','غار حراء':'Ghar Hira','كود':'Code',
'ماتريكس':'Matrix','مدينه نصر':'Nasr City','مدينتي':'Madinaty','مصر للبترول':'Misr Lel Betrol','مصر للتأمين':'Misr Lel Tameen',
'مصر للتأمين اكتوبر':'Misr Lel Tameen October','التامين اكتوبر':'Misr Lel Tameen October','مينا سبورتنج':'Mina Sporting','نادي النادي':'Nady El Nady',
'نجوم النصر':'Nogoum El Nasr','نيو جيزه':'New Giza','هليوبوليس':'Heliopolis','هليوبوليس الشروق':'Heliopolis Shorouk','هليوليدو':'Heliolido',
'وادي دجله':'Wadi Degla','وادي دجله الوتس':'Wadi Degla Lotus','وادي دجله للوتس':'Wadi Degla Lotus','وادي دجله لوتس':'Wadi Degla Lotus',
'وادي دجله المعادي':'Wadi Degla Maadi','وادي دجله النخيل':'Wadi Degla Palms','وادي دجله شيراتون':'Wadi Degla Sheraton',
'وادي دجله (الجيزه)':'Wadi Degla (Giza)','الزهور التجمع':'Zohour (Tagamoa)','زهور (التجمع)':'Zohour (Tagamoa)','الزهور (التجمع)':'Zohour (Tagamoa)',
'زهور':'Zohour','كلوب وان':'Club One','ريباوند (كلوب وان)':'Rebound (Club One)','دار ضباط الوقود':'Dar Dobbat El Woqoud',
'دار ضباط الوقود (راماج)':'Dar Dobbat El Woqoud (Ramaj)','مجمع الصالات المغطاه بمدينه نصر':'Covered Halls Complex, Nasr City',
'الصاله الرئيسيه بمجمع صالات الدكتور حسن مصطفي':'El Sala El Raiseya, Dr. Hassan Mostafa Halls Complex','بتروجيت (بانوراما اكتوبر)':'Panorama October',
'بتروجيت بانوراما اكتوبر':'Panorama October','الاوليمبي':'Olympi','التجمع الاول':'First Settlement','بحري':'Bahari','فاقوس':'Faqous','ناصر':'Nasser','الشمارقه':'El Shamarka','منشيه التحرير':'Manshiet El Tahrir','الحرمين':'El Haramein','الشلالات':'El Shalalat','المعموره':'El Maamoura','صقر قريش':'Saqr Quraish','الخمايل':'El Khamayel',
}
_B['فايز الملحق']='Play-in Winner'
_B={N(k):v for k,v in _B.items()}

_S={'ا':'A','ب':'B','ج':'C','ابيض':'White','ازرق':'Blue','اخضر':'Green','اصفر':'Yellow','احمر':'Red','اسود':'Black','1':'1','2':'2'}
_C={'ابيض':'White','ازرق':'Blue','اخضر':'Green','اصفر':'Yellow','احمر':'Red','اسود':'Black','ا':'A','ب':'B','ج':'C'}
def base(n):
    n=N(n)
    if n in _B: return _B[n]
    m=re.match(r'^م ش (ت )?(.+)$',n)
    if m:
        b=base(m.group(2)) if m.group(2) else None
        if b is None and m.group(2) in _B: b=_B[m.group(2)]
        return (b+(' Youth Development Center' if m.group(1) else ' Youth Center')) if b else None
    m=re.match(r'^(.+?) تحت 12 بنات$',n)
    if m and base(m.group(1)): return base(m.group(1))+' U12 Girls'
    return None
def team(ar):
    n=N(ar); 
    b=base(n)
    if b: return b
    m=re.match(r'^(.+?)\s*\(([^)]+)\)\s*(\d)?$',n)
    if m:
        bb=base(m.group(1)); s=_C.get(m.group(2).strip())
        if bb and s: return '%s (%s)'%(bb,s)
        if bb and m.group(2).strip() in _B: return '%s (%s)'%(bb,_B[m.group(2).strip()])
        if bb and m.group(2).strip()=='التجمع': return bb+' (Tagamoa)'
    m=re.match(r'^(.+?)\s+(ا|ب|ج|ابيض)$',n)
    if m:
        bb=base(m.group(1)); s=_C.get(m.group(2))
        if bb and s: return '%s (%s)'%(bb,s)
    m=re.match(r'^(.+?) \(الجيزه\) (\d)$',n)
    if m and base(m.group(1)): return '%s (Giza) %s'%(base(m.group(1)),m.group(2))
    m=re.match(r'^(.+?)\s*\((الشرقيه)\)$',n) or re.match(r'^(.+?) (ا|ب) \(الشرقيه\)$',n)
    m2=re.match(r'^(الصفوه)(?: (ا|ب))? \(الشرقيه\)$',n)
    if m2: return 'El Safwa'+(' (%s)'%_C[m2.group(2)] if m2.group(2) else '')+' (Sharqia)'
    return None
def venue(ar):
    n=N(ar)
    if n in ('يعلن لاحقا',): return 'TBA'
    m=re.match(r'^(.+?) - ملعب (\d)$',n)
    if m:
        b=team(m.group(1)) or base(m.group(1)); return ('%s - Court %s'%(b,m.group(2))) if b else None
    return team(n)
_REG={'القاهره':'Cairo','الاسكندريه':'Alexandria','الجيزه':'Giza','الشرقيه':'Sharqia','الغربيه':'Gharbia','البحيره':'Beheira','بورسعيد':'Port Said'}
_TM={'اولمبياد الجامعات المصريه 54 - دوري كره السله طالبات المستوي الاول (A)':'Egyptian Universities Olympiad 54 - Women Basketball League Level 1 (A)','الدرجه الاولي ب رجال':'First Division B (Men)','بطوله الاسكندريه الدرجه الاولي سيدات':'Alexandria First Division Championship (Women)','بطوله الدقهليه ودمياط تحت 14 (بنات)':'Dakahlia & Damietta Championship U14 Girls','بطوله الدقهليه ودمياط تحت 14 (بنين)':'Dakahlia & Damietta Championship U14 Boys','بطوله الدقهليه ودمياط تحت 16 (بنات)':'Dakahlia & Damietta Championship U16 Girls','بطوله الدقهليه ودمياط تحت 16 (بنين)':'Dakahlia & Damietta Championship U16 Boys','بطوله الدقهليه ودمياط تحت 18 (بنات)':'Dakahlia & Damietta Championship U18 Girls','بطوله الدقهليه ودمياط تحت 18 (بنين)':'Dakahlia & Damietta Championship U18 Boys','بطوله الدقهليه ودمياط تحت 20 (اناث)':'Dakahlia & Damietta Championship U20 Women','بطوله الدقهليه ودمياط تحت 20 (بنين)':'Dakahlia & Damietta Championship U20 Boys','دوري المرتبط - سيدات':'Murtabit League (Women)','دوري المرتبط - ناشيات تحت 16 سنه':'Murtabit League U16 Girls','دوري منطقه السويس والاسماعيليه تحت 14 سنه ناشيات':'Suez & Ismailia Region League U14 Girls','دوري منطقه السويس والاسماعيليه تحت 14 سنه ناشيين':'Suez & Ismailia Region League U14 Boys','دوري منطقه السويس والاسماعيليه تحت 16 سنه ناشيات':'Suez & Ismailia Region League U16 Girls','دوري منطقه السويس والاسماعيليه تحت 16 سنه ناشيين':'Suez & Ismailia Region League U16 Boys','دوري منطقه السويس والاسماعيليه تحت 18 سنه ناشيات':'Suez & Ismailia Region League U18 Girls','دوري منطقه السويس والاسماعيليه تحت 18 سنه ناشيين':'Suez & Ismailia Region League U18 Boys','كاس مصر ناشيين تحت 14 سنه':'Egypt Cup U14 Boys','مباريات الدقهليه ودمياط تحت 13 (اولاد)':'Dakahlia & Damietta U13 Boys Matches','مباريات الدقهليه ودمياط تحت 13 (بنات)':'Dakahlia & Damietta U13 Girls Matches','منطقه اسيوط ناشيات تحت 14 سنه':'Assiut Region U14 Girls','منطقه اسيوط ناشيات تحت 16 سنه':'Assiut Region U16 Girls','منطقه اسيوط ناشيين تحت 14 سنه':'Assiut Region U14 Boys','منطقه اسيوط ناشيين تحت 16 سنه':'Assiut Region U16 Boys','منطقه اسيوط ناشيين تحت 18 سنه':'Assiut Region U18 Boys','منطقه قنا والاقصر والبحر الاحمر ناشيات تحت 16 سنه':'Qena, Luxor & Red Sea Region U16 Girls','منطقه قنا والاقصر والبحر الاحمر ناشيين تحت 16 سنه':'Qena, Luxor & Red Sea Region U16 Boys','منطقه قنا والاقصر والبحر الاحمر ناشيين تحت 18 سنه':'Qena, Luxor & Red Sea Region U18 Boys'}

_TM.update({'منطقه كفرالشيخ ناشيات تحت 18 سنه':'Kafr El Sheikh Region U18 Girls','منطقه كفرالشيخ شباب تحت 20 سنه':'Kafr El Sheikh Region U20 Young Men','منطقه كفرالشيخ ناشيين تحت 14 سنه':'Kafr El Sheikh Region U14 Boys','منطقه كفرالشيخ ناشيات تحت 16 سنه':'Kafr El Sheikh Region U16 Girls','منطقه كفرالشيخ ناشيين تحت 16 سنه':'Kafr El Sheikh Region U16 Boys','منطقه كفرالشيخ ناشيات تحت 14 سنه':'Kafr El Sheikh Region U14 Girls','الدرجه الاولي ب رجال - الدور التمهيدي - المجموعه الثالثه':'First Division B (Men) - Preliminary Round - Group 3','الدرجه الاولي ب رجال - الدور التمهيدي - المجموعه الثانيه':'First Division B (Men) - Preliminary Round - Group 2','كاس مصر ناشيات تحت 14 سنه':'Egypt Cup U14 Girls','كاس مصر ناشيات تحت 18 سنه':'Egypt Cup U18 Girls','كاس مصر انسات تحت 20 سنه':'Egypt Cup U20 Young Women','كاس مصر شباب تحت 20 سنه':'Egypt Cup U20 Young Men','دوري المرتبط - سيدات - دور الـ8':'Murtabit League (Women) - Round of 8','دوري المرتبط - ناشيات تحت 16 سنه - دور الـ8':'Murtabit League U16 Girls - Round of 8','مباريات الدقهليه ودمياط تحت 13 (اولاد) - مباريات فقط':'Dakahlia & Damietta U13 Boys - Matches Only','مباريات الدقهليه ودمياط تحت 13 (بنات) - مباريات فقط':'Dakahlia & Damietta U13 Girls - Matches Only','دوري الدرجه الاولي للرجال - الدقهليه ودمياط':'First Division League (Men) - Dakahlia & Damietta','دوري منطقه السويس والاسماعيليه تحت 20 سنه رجال':'Suez & Ismailia Region League U20 Men','بطوله الاسكندريه الدرجه الاولي رجال':'Alexandria First Division Championship (Men)'})

def tournament(ar):
    n=N(ar)
    if n in _TM: return _TM[n]

    m=re.match(r'^(منطقه|بطوله) (\S+) (ناشيين|ناشيات|شباب|شابات) تحت (\d+) سنه$',n)
    if m and m.group(2) in _REG:
        cat={'ناشيين':'Boys','ناشيات':'Girls','شباب':'Young Men','شابات':'Young Women'}[m.group(3)]
        return '%s %s U%s %s'%(_REG[m.group(2)],'Region' if m.group(1)=='منطقه' else 'Championship',m.group(4),cat)
    m=re.match(r'^مباريات القاهره تحت (\d+) \((بنات|اولاد)\) - مباريات فقط$',n)
    if m: return 'Cairo U%s %s - Matches Only'%(m.group(1),'Girls' if m.group(2)=='بنات' else 'Boys')
    m=re.match(r'^مهرجان تحت (\d+) سنه (بنات|اولاد) - منطقه الجيزه$',n)
    if m: return 'Giza Region U%s %s Festival'%(m.group(1),'Girls' if m.group(2)=='بنات' else 'Boys')
    return None
_ST={'الدور الاول':'First Round','ملحق التمهيدي':'Preliminary Play-in','تمهيدي السوبر':'Super Preliminary','تمهيدي النخبه':'Elite Preliminary','قبل نهائي السوبر':'Super Semi-final',
'الدور الأول من النهائيات':'Finals First Round','الدور الأول من النهائيات - الجولة الأولى':'Finals First Round - Leg 1','الدور الأول من النهائيات - الجولة الثانية':'Finals First Round - Leg 2','الدور الأول من النهائيات الجولة الثاني':'Finals First Round - Leg 2','الدورة المجمعة الأولى':'First Round Robin','الدورة المجمعة الثانية':'Second Round Robin','الدور التمهيدي الاول':'First Preliminary Round','الدور التمهيدي الثاني':'Second Preliminary Round','الدور قبل النهائي':'Semi-final','ربع نهائي النخبه':'Elite Quarter-final',
'الدور قبل النهائي - الجوله الاولي':'Semi-final - Leg 1','الدور قبل النهائي - الجوله الثانيه':'Semi-final - Leg 2','المباريات القادمه':'Upcoming Matches',
'دوري النخبه':'Elite League','دوري السوبر':'Super League','دوري السوبر - الدور الثاني':'Super League - Second Round','ملحق الدور التمهيدي':'Preliminary Round Play-in',
'الدور الثاني':'Second Round','النهائيات':'Finals','مباريات':'Matches','الدور التمهيدي':'Preliminary Round','الاياب':'Return Leg','النهائي':'Final','ذهاب واياب':'Home and Away',
'الدور النهائي':'Final Round','كاس السوبر':'Super Cup'}
_ST.update({'مباريات الكروس (التمهيدي الأول)':'Cross Matches (First Preliminary)','مباريات الكروس (التمهيدي الثاني)':'Cross Matches (Second Preliminary)','حتى لقطة الترتيب (26-11-2026)':'Up to the standings snapshot (26-11-2026)','بعد اللقطة':'After the snapshot','الذهاب (الأسابيع 1-7)':'First Leg (Weeks 1-7)'})
_ST={N(k):v for k,v in _ST.items()}
_ST.update({'الدور النهايي - الدوره المجمعه الاولي':'Final Round - Gathered Session 1','الدور النهايي - الدوره المجمعه الثانيه':'Final Round - Gathered Session 2','الدور النهايي - الدوره المجمعه الثالثه':'Final Round - Gathered Session 3','مرحله تحديد المراكز (السوبر)':'Super Placement Round','تحديد المراكز':'Placement Round','الدور التمهيدي - المجموعه الاولي':'Preliminary Round - Group 1','الدور التمهيدي - المجموعه الثانيه':'Preliminary Round - Group 2','الدور التمهيدي - المجموعه الثالثه':'Preliminary Round - Group 3','الدور التمهيدي - المجموعه الرابعه':'Preliminary Round - Group 4','دور الـ8':'Round of 8','دور الـ16':'Round of 16','دور الـ8 - الدور الثاني (مجموعات ذهاب واياب)':'Round of 8 - Second Round (Home & Away Groups)','دور الـ8 - نصف النهايي (ذهاب واياب)':'Round of 8 - Semi-final (Home & Away)','دور الـ8 - نصف نهايي تحديد المراكز 9-12 (ذهاب واياب)':'Round of 8 - Placement 9-12 Semi-final (Home & Away)','مباراه افتتاحيه':'Opening Match','مباريات فقط':'Matches Only'})

_ST.update({'الدوري':'League Round','الدوره المجمعه الاولي (الادوار التمهيديه)':'Gathered Session 1 (Preliminary Rounds)','ربع النهايي':'Quarter-final','نصف النهايي':'Semi-final','قبل النهايي':'Semi-final','الدور الثاني (مجموعات ذهاب واياب)':'Second Round (Home & Away Groups)','نصف النهايي (ذهاب واياب)':'Semi-final (Home & Away)','نصف نهايي تحديد المراكز 9-12 (ذهاب واياب)':'Placement 9-12 Semi-final (Home & Away)','دور الـ4':'Round of 4','الدور التمهيدي - الدور الاول':'Preliminary Round - First Round'})

def stage(ar):
    n=N(ar)
    if n in _ST: return _ST[n]
    m=re.match(r'^تحديد المراكز من (\d+) الي (\d+)$',n)
    if m: return 'Placement %s-%s'%(m.group(1),m.group(2))
    return None
