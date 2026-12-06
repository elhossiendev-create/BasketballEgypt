# -*- coding: utf-8 -*-
# Confident English fixes (names only, IDs untouched). fix(kind, ar) -> (english, status) or None.
# status 'fix' = approved by me as clear; 'check' = needs the owner's decision.
import re
def nz(s): return re.sub(r'\s+',' ',re.sub('[\u064B-\u065F]','',s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')).replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه'))).strip()
G={ # place/word -> English (keys normalised)
'اسيوط':'Assiut','دسوق':'Desouk','دمنهور':'Damanhour','ارمنت':'Armant','الغردقه':'Hurghada','قنا':'Qena','الاقصر':'Luxor','السويس':'Suez','الاسماعيليه':'Ismailia','المنصوره':'Mansoura','دمياط':'Damietta','الدقهليه':'Dakahlia','كفرالشيخ':'Kafr El Sheikh','بلقاس':'Belqas','ابو حمص':'Abu Homos','رشيد':'Rashid','بيلا':'Bila','ميت غمر':'Mit Ghamr','ميت علوان':'Mit Alwan','شدوان':'Shadwan','شبين الكوم':'Shebin El Kom','راس البر':'Ras El Bar','المثلث':'El Mothalath','برج العرب':'Borg El Arab','الاسكندريه':'Alexandria','سيدي عبد الرحيم':'Sidi Abdel Rahim','البحر الاحمر':'Red Sea','منيه النصر':'Minyat El Nasr','بورسعيد':'Port Said','الجيزه':'Giza','القاهره':'Cairo',
'سيتي':'City','الحريه':'El Horreya','التوفيق':'El Tawfiq','الصيد':'El Seid','الشرطه':'Police','الشعب':'El Shaab','الاهلي':'Ahly','الزمالك':'Zamalek','سموحه':'Smouha','سبورتنج':'Sporting','الاتحاد':'El Ittihad','الامارات':'Emirates','نيوجيزه':'New Giza','الاوليمبي':'Olympic','الجزيره':'Gezira','الزهور':'Zohour','الشمس':'Shams','السكه الحديد':'Railways','المصريه للاتصالات':'Telecom Egypt','مصر للتامين':'Misr Insurance','طلائع الجيش':'Talaea El Gaish','مدينه نصر':'Nasr City','هليوبوليس':'Heliopolis','البنك الاهلي':'Bank Ahly','القناه':'El Qanah','الالومنيوم':'Aluminium','الحوار':'El Hiwar','الشبان':'El Shubban','التجديف':'Rowing','التعليم العالي':'Higher Education','المشروع القومي':'National Project','المشروع':'El Mashrou','المستقبل':'El Mostaqbal','المريخ':'El Merreikh','الامريكيه':'American','الصينيه':'Chinese','كابسي':'Capsi','قارون':'Qarun','رمسيس':'Ramses','مصر للمقاصه':'Misr Clearing','قضاه مصر':'Egypt Judges','الاكاديميه العربيه':'Arab Academy','ترسانه':'Tersana','غزل':'Ghazl','جزيره الورد':'Gezirat El Ward','ستاد المنصوره':'Mansoura Stadium','المدينه المنوره':'El Madina El Monawara','سكر قوص':'Qus Sugar','مدينه العمال':'Workers City','دجله':'Degla','وادي دجله':'Wadi Degla','بنها':'Benha','طنطا':'Tanta','المحله':'Mahalla'}
SPEC={'الومنيوم نجع حمادي':'Aluminium Nag Hammadi', # whole-name overrides (normalised)
'العاب دمنهور':'Damanhour Games','اتحاد دسوق':'Desouk Union','تنميه شبابيه دسوق':'Desouk Youth Development','مسلمين اسيوط':'Muslimeen Assiut','مسلمين ارمنت':'Muslimeen Armant','مسيحيه اسيوط':'Masihiya Assiut','موهوبين البحر الاحمر':'Red Sea Talents','موهوبين الدقهليه':'Dakahlia Talents','الموهوبين اسيوط':'Assiut Talents','اصحاب الجياد':'Ashab El Gyad','ترسانه السويس البحريه':'Suez Marine Tersana','غزل السويس':'Suez Ghazl','منتخب السويس':'Suez Select','هيئه قناه السويس':'Suez Canal Authority','اسيوط الرياضي':'Assiut Sporting','الرياضات البحريه':'Marine Sports','نادي الرياضات البحريه':'Marine Sports Club','نادي الجمهوريه بشبين الكوم':'El Gomhouria Club Shebin El Kom','الجمهوريه بشبين الكوم':'El Gomhouria Shebin El Kom','المعادي الرياضي واليخت':'Maadi Sporting and Yacht','اليخت المصري':'Egyptian Yacht','الصيد المصري':'Egyptian Hunting (El Seid)','التوفيقيه للتنس':'El Tawfiqiya Tennis','بترول اسيوط':'Assiut Petroleum','المنيا':'Minya','المصري':'Masry','الحوار':'El Hiwar','مركز المدينه للتنميه الشبابيه':'City Youth Development Center','مركز شباب السلام بالسويس':'El Salam Youth Center, Suez','مركز شباب السلام':'El Salam Youth Center','مركز شباب المثلث':'El Mothalath Youth Center','م ش التنميه بالمنصوره':'Development Youth Center, Mansoura','م ش ستاد المنصوره':'Mansoura Stadium Youth Center','م ش مدينه العمال بقنا':'Workers City Youth Center, Qena','م ش محافظه قنا':'Qena Governorate Youth Center','ش م الغردقه':'Hurghada Youth Center','ش م قنا':'Qena Youth Center','ش م ارمنت':'Armant Youth Center','شباب بلقاس':'Belqas Youth','نادي شباب بلقاس':'Belqas Youth Club','نادي وادي دجله بدمياط الجديده':'Wadi Degla Club, New Damietta','دجله دمياط':'Degla Damietta','نادي هيئه قناه السويس (المفتوح)':'Suez Canal Authority Club (Open)','نادي الشرطه بالمشايه':'Police Club, El Mashaya','صاله 1 باستاد القاهره الدولي':'Hall 1, Cairo International Stadium','صاله 3 باستاد القاهره الدولي':'Hall 3, Cairo International Stadium','صاله الالومنيوم':'Aluminium Hall','صاله التربيه والتعليم بالمثلث':'Education Directorate Hall, El Mothalath','صاله برج العرب':'Borg El Arab Hall','صاله جامعه المنصوره المغطاه':'Mansoura University Covered Hall','بانوراما اكتوبر':'Panorama October','الاسكندريه':'Alexandria','ملعب 25 يناير - دمياط القديمه':'25 January Court, Old Damietta','ملعب العاب دمنهور':'Damanhour Games Court','ملعب مصر للتامين':'Misr Insurance Court','ملعب المصريه للاتصالات':'Telecom Egypt Court'}
CHECK={'الصيد المصري','الصيد','نادي الصيد','ملعب الصيد','مسيحيه اسيوط','اصحاب الجياد','كابسي','المريخ','المشروع','المشروع القومي','الشبان','الصينيه','الامريكيه','موهوبين البحر الاحمر','موهوبين الدقهليه','الموهوبين اسيوط','ش م ارمنت','م ش الحريه','م ش التوفيق','سكر قوص','ملعب سكر قوص','التوفيقيه للتنس','قارون','جزيره الورد','ملعب جزيره الورد','تنميه شبابيه دسوق'}
def base(ar):
    k=nz(ar)
    if k in SPEC: return SPEC[k]
    if k in G: return G[k]
    m=re.match(r'^(.*?)\s*\(?([ابجد])\)?$',k)
    if m and len(m.group(1))>2:
        b=base(m.group(1))
        if b: return b+' '+{'ا':'A','ب':'B','ج':'C','د':'D'}[m.group(2)]
    for pre,suf in (('ملعب ',' Court'),('نادي ',' Club'),('م ش ',' Youth Center'),('مركز شباب ',' Youth Center'),('ش م ',' Youth Center')):
        if k.startswith(pre):
            r=k[len(pre):]
            if pre=='نادي ' and r.endswith(' الرياضي'):
                b=base(r[:-8]); return b+' Sporting Club' if b else None
            b=base(r); return b+suf if b else None
    ws=k.split(' ')
    if len(ws)>1:
        for n in range(len(ws)-1,0,-1):  # prefix+rest
            a=' '.join(ws[:n]);b=' '.join(ws[n:])
            if a in G and b in G: return G[a]+' '+G[b]
    return None
GEN={'بنات':'Girls','ناشئات':'Girls','اناث':'Girls','انسات':'Women','بنين':'Boys','اولاد':'Boys','ناشئين':'Boys','رجال':'Men','شباب':'Youth','سيدات':'Women'}
def label(l):
    l=nz(l or '')
    if not l: return ''
    if l in ('ا','ب','ج','د'): return {'ا':'A','ب':'B','ج':'C','د':'D'}[l]
    if l=='سيدات': return 'Women'
    m=re.search(r'تحت (\d+)',l); g=[GEN[w] for w in l.split() if w in GEN]
    if m and g: return 'U%s %s'%(m.group(1),g[0])
    return None
def tournament(ar):
    s=nz(ar).replace('الـ8','8').replace('ال8','8').replace(' ـ8',' 8')
    def ag(x):
        m=re.search(r'تحت (\d+)',x)
        if not m: return None
        g=[GEN[w] for w in re.sub(r'[()]',' ',x).split() if w in GEN]
        return 'U%s%s'%(m.group(1),' '+g[0] if g else '')
    PL={'الدقهليه ودمياط':'Dakahlia & Damietta','السويس والاسماعيليه':'Suez & Ismailia','اسيوط':'Assiut','كفرالشيخ':'Kafr El Sheikh','قنا والاقصر والبحر الاحمر':'Qena, Luxor & Red Sea'}
    for p,e in PL.items():
        if p in s:
            a=ag(s)
            if not a: break
            if s.startswith('بطوله'): return '%s Championship %s'%(e,a),'fix'
            if s.startswith('مباريات'): return '%s Fixtures %s (Fixtures Only)'%(e,a),'fix'
            if s.startswith('دوري منطقه'): return '%s Region League %s'%(e,a),'fix'
            if s.startswith('منطقه'): return '%s Region %s'%(e,a),'fix'
    if s=='دوري الدرجه الاولي للرجال - الدقهليه ودمياط': return "First Division Men's League - Dakahlia & Damietta",'fix'
    m=re.match(r'^الدرجه الاولي ب رجال - الدور التمهيدي - المجموعه (الثانيه|الثالثه)$',s)
    if m: return 'First Division B Men - Preliminary Round - Group %d'%(2 if m.group(1)=='الثانيه' else 3),'fix'
    m=re.match(r'^دوري المرتبط - (.+?) - دور 8$',s)
    if m:
        a=ag(m.group(1)); x='Women' if m.group(1)=='سيدات' else a
        if x: return 'Murtabit League - %s - Round of 8'%x,'fix'
    m=re.match(r'^كاس مصر (.+)$',s)
    if m:
        a=ag(m.group(1)); w=m.group(1).split()[0]; g={'انسات':'Women','شباب':'Youth','ناشئات':'Girls','ناشئين':'Boys'}.get(w)
        n=re.search(r'تحت (\d+)',m.group(1))
        if n and g: return 'Egypt Cup U%s %s'%(n.group(1),g),'fix'
    if s.startswith('اولمبياد الجامعات المصريه 54'): return 'Egyptian Universities Olympiad 54 - Basketball League, Female Students, Level 1 (A)','fix'
    return None
def fix(kind,ar):
    if kind=='tournament': return tournament(ar)
    b=base(ar)
    if not b: return None
    return b,('check' if nz(ar) in CHECK else 'fix')
def fixlabel(l): return label(l)
