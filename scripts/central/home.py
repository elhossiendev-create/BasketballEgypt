import re,html,os,sys,posixpath
sys.path.insert(0,'/tmp')
exec(open('/tmp/gen.py').read().split('# ---- generate')[0])
ROOT=os.environ.get('SITE_ROOT','/tmp/prev')
esc=html.escape
def team(ns,ar): return teams.get((ns,ar))
# data: Premier B group 1 standings
pb=[]
for t in teams.values():
    for r in t['standings']:
        if r.get('comp_en')=='Premier B League, Men' and r.get('grp_en')=='Group 1': pb.append((int(r['row'][0]),t,r['row']))
pb.sort(key=lambda x:x[0])
# today's U13 fixtures (first 4 rows each of boys/girls) from teams fixtures
u13=[]
seen=set()
for t in teams.values():
    for f in t['fixtures']:
        if f['cat_ar'].startswith('تحت 13') and f['time']:
            key=(f['cat_ar'],f['time'],tuple(sorted([t['ar'],f['opp']])))
            if key in seen: continue
            seen.add(key); u13.append((f['cat_ar'],f['cat_en'],f['time'],t,f))
u13.sort(key=lambda x:(x[2],x[0]))
PAGES={'index.html':'ar','p/basketball-egypt.html':'ar','en/index.html':'en','en/p/en.html':'en'}
T={'ar':dict(
 hero='كرة السلة المصرية',sub='النتائج والمباريات والترتيب في مكان واحد',
 tiles=[('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>','المباريات','p/matches.html','الجدول والنتائج'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4h10v6a5 5 0 0 1-10 0zM7 6H3v2a4 4 0 0 0 4 4M17 6h4v2a4 4 0 0 1-4 4M12 15v4M8 21h8"/></svg>','البطولات','p/results.html','كل البطولات'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-4 3-6 6.500-6s6.500 2 6.500 6"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14c3 0 4.500 1.500 4.500 4.500"/></svg>','الفرق','p/teams.html','كل الفرق'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="8" rx="9" ry="4"/><path d="M3 8v8c0 2.200 4 4 9 4s9-1.800 9-4V8M7 10v8M17 10v8"/></svg>','الأندية','p/clubs.html','كل الأندية'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="7" r="4"/><path d="M4 21c0-5 3.500-8 8-8s8 3 8 8"/></svg>','اللاعبون','p/players.html','قريباً'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 3v18M3 12h18M5.500 5.500c4 3 9 3 13 0M5.500 18.500c4-3 9-3 13 0"/></svg>','المدربين','p/coaches.html','ملفات المدربين'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.200 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/></svg>','الملاعب','p/courts.html','المواقع والخريطة'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10l9-6 9 6M5 10v10h14V10M9 20v-6h6v6"/></svg>','الأكاديميات','p/rent-academies.html','ملاعب وأكاديميات')],
 up='مباريات قادمة',all='عرض الكل',tour='البطولات',st='الترتيب',news='آخر الأخبار',res_h='آخر النتائج',
 dec_t='دوري المرتبط: النهائي (مباراة فاصلة للرجال)',dec_d='الاثنين 30 نوفمبر 2026',dec_tm='7:00 م',nov='الملعب غير محدد',
 today='السبت 28 نوفمبر 2026',pbn='الممتاز ب رجال، المجموعة الأولى (حتى 27-11-2026)',full='الترتيب الكامل',
 hdr=['#','الفريق','لعب','فوز','خسارة','النقاط'],
 tours=[('دوري المرتبط','p/results.html#d-murtabit-men','p/standings.html#d-premier'),('الممتاز ب رجال','p/results.html#d-premier-b','p/standings.html#d-premier-b'),('الدرجة الأولى رجال','p/results.html#d-first-men','p/standings.html#d-first-men'),('الدرجة الأولى سيدات','p/results.html#d-first-women','p/standings.html#d-first-women'),('بورسعيد ناشئين','p/z-ps-u14-boys.html','p/standings.html#d-ps-youth'),('القاهرة','p/results.html#d-stages','p/competitions-2026-27.html'),('بطولات الإسكندرية','alex/p/_9.html','alex/p/_4.html')],
 rs='النتائج',stl='الترتيب',
 n1=('دوري المرتبط | الجمعة 27 نوفمبر 2026','نهائي المرتبط يتعادل ومباراة فاصلة تحسم اللقب','الاتحاد السكندري كسب الأهلي في الإياب 96-84، والأهلي كسب فئة 16 سنة 73-56. اللقب يتقرر في مباراة فاصلة للرجال يوم الاثنين 30 نوفمبر الساعة 7:00 م.','p/basketball-egypt.html#murtabit-final'),
 n2=('الممتاز ب رجال | الجمعة 27 نوفمبر 2026','نتائج وترتيب الممتاز ب رجال بعد جولة الجمعة','تحديث جدول الترتيب للمجموعتين بعد مباريات الجمعة 27 نوفمبر.','p/results.html#d-premier-b'),
 n3=('الدرجة الأولى سيدات | حتى 15 نوفمبر 2026','ترتيب المجموعات الست للدرجة الأولى سيدات','جداول الترتيب لكل المجموعات حتى 15 نوفمبر 2026.','p/standings.html#d-first-women'),
 n_en=None),
 'en':dict(
 hero='Egyptian Basketball',sub='Results, fixtures and standings in one place',
 tiles=[('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>','Matches','p/en-matches.html','Fixtures and results'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4h10v6a5 5 0 0 1-10 0zM7 6H3v2a4 4 0 0 0 4 4M17 6h4v2a4 4 0 0 1-4 4M12 15v4M8 21h8"/></svg>','Tournaments','p/en-results.html','All tournaments'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-4 3-6 6.500-6s6.500 2 6.500 6"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14c3 0 4.500 1.500 4.500 4.500"/></svg>','Teams','p/en-teams.html','All teams'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="8" rx="9" ry="4"/><path d="M3 8v8c0 2.200 4 4 9 4s9-1.800 9-4V8M7 10v8M17 10v8"/></svg>','Clubs','p/en-clubs.html','All clubs'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="7" r="4"/><path d="M4 21c0-5 3.500-8 8-8s8 3 8 8"/></svg>','Players','p/en-players.html','Coming soon'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 3v18M3 12h18M5.500 5.500c4 3 9 3 13 0M5.500 18.500c4-3 9-3 13 0"/></svg>','Coaches','p/en-coaches.html','Coach profiles'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.200 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/></svg>','Courts','p/en-courts.html','Locations and map'),('<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10l9-6 9 6M5 10v10h14V10M9 20v-6h6v6"/></svg>','Academies','p/en-rent-academies.html','Courts and academies')],
 up='Upcoming matches',all='View all',tour='Tournaments',st='Standings',news='Latest news',res_h='Latest results',
 dec_t='Murtabit League: Final (men\'s deciding game)',dec_d='Monday 30 November 2026',dec_tm='7:00 PM',nov='Venue not set',
 today='Saturday 28 November 2026',pbn='Premier B League, Men, Group 1 (as of 27-11-2026)',full='Full standings',
 hdr=['#','Team','P','W','L','Pts'],
 tours=[('Murtabit League','p/en-results.html#d-murtabit-men','p/en-standings.html#d-premier'),('Premier B, men','p/en-results.html#d-premier-b','p/en-standings.html#d-premier-b'),('First Division, men','p/en-results.html#d-first-men','p/en-standings.html#d-first-men'),('First Division, women','p/en-results.html#d-first-women','p/en-standings.html#d-first-women'),('Port Said youth','p/en-z-ps-u14-boys.html','p/en-standings.html#d-ps-youth'),('Cairo','p/en-results.html#d-stages','p/en-competitions.html'),('Alexandria tournaments','../alex-en/p/alexandria-home.html','../alex-en/p/teams.html')],
 rs='Results',stl='Standings',
 n1=('Murtabit League | Friday 27 November 2026','Murtabit final level, a deciding game will settle the title','Ittihad Alexandria beat Al Ahly 96-84 in the second leg. Al Ahly won the U16 game 73-56. The title is decided in a men\'s deciding game on Monday 30 November at 7:00 PM.','p/en.html#murtabit-final'),
 n2=('Premier B, men | Friday 27 November 2026','Premier B men results and standings after Friday\'s round','Standings updated for both groups after Friday 27 November.','p/en-results.html#d-premier-b'),
 n3=('First Division, women | as of 15 November 2026','First Division women: standings of the six groups','Standings of all groups up to 15 November 2026.','p/en-standings.html#d-first-women'))}
CSS="""<style data-hm='1'>.hm{max-width:1200px;margin:0 auto;font-family:inherit}.hm *{box-sizing:border-box}
.hm .hero2{background:linear-gradient(135deg,#1B2A41,#2d4466);color:#fff;border-radius:16px;padding:28px 22px;position:relative;overflow:hidden}.hm .hero2:after{content:'';position:absolute;inset-inline-start:-50px;top:-70px;width:200px;height:200px;border-radius:50%;border:26px solid rgba(232,89,12,.3);pointer-events:none}
.hm .hero2 h1{margin:0 0 6px;font-size:34px;line-height:1.3;color:#fff}.hm .hero2 p{margin:0 0 18px;font-size:17px;color:#FFE3D1}
.hm .tiles{display:grid;grid-template-columns:repeat(8,1fr);gap:10px;position:relative;z-index:2}.hm .tiles a{display:block;text-align:center;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.25);border-radius:12px;padding:12px 4px;color:#fff!important;text-decoration:none;font-weight:800;font-size:15px}.hm .tiles a b{display:block;height:28px;margin-bottom:4px}.hm .tiles svg{display:inline-block}.hm .tiles a small{display:block;font-weight:400;font-size:12px;color:#FFE3D1}.hm .tiles a:hover{background:#E8590C}
.hm .cols{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin-top:16px}.hm .card{background:#fff;border:1px solid #f2d9bf;border-top:4px solid #E8590C;border-radius:14px;padding:12px 14px}.hm .card h2{margin:0 0 10px;font-size:18px;color:#1B2A41;display:flex;justify-content:space-between;align-items:center;gap:8px}.hm .card h2 a{font-size:13px;color:#E8590C!important;font-weight:700;text-decoration:none}
.hm .mc{border:1px solid #f2d9bf;border-radius:10px;padding:8px 10px;margin-bottom:8px;background:#FFF4E8;font-size:14px}.hm .mc small{display:block;color:#555}.hm .mc .vs{font-weight:800;color:#1B2A41}
.hm table{width:100%;border-collapse:collapse;font-size:14px}.hm td,.hm th{padding:6px 4px;border-bottom:1px solid #f2d9bf;text-align:center}.hm th{color:#1B2A41;font-size:12px}.hm td:nth-child(2){text-align:start;font-weight:700}
.hm .tl2{display:flex;justify-content:space-between;gap:6px;align-items:center;padding:9px 10px;border:1px solid #f2d9bf;border-radius:10px;margin-bottom:8px;background:#FFF4E8;font-weight:800;color:#1B2A41}.hm .tl2 span a{font-size:13px;color:#fff!important;background:#E8590C;border-radius:14px;padding:3px 10px;text-decoration:none;margin-inline-start:4px}
.hm .news{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin-top:16px}.hm .nw{background:#fff;border:1px solid #f2d9bf;border-top:4px solid #1B2A41;border-radius:14px;padding:12px 14px}.hm .nw small{color:#E8590C;font-weight:700}.hm .nw h3{background:none!important;border:0!important;padding:0!important;box-shadow:none!important;margin:6px 0;font-size:18px;line-height:1.5;color:#1B2A41}.hm .nw h3 a{color:#1B2A41!important;text-decoration:none}.hm .nw p{margin:0;font-size:14px;line-height:1.8}
.hm .cols2{display:grid;grid-template-columns:1fr 2fr;gap:14px;margin-top:16px;align-items:start}.hm .cols2 .rest{display:grid;gap:14px}.hm .r1{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start}.hm .tl2{flex-wrap:wrap}.hm .mo{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.hm .mo1{background:#fff;border:1px solid #f2d9bf;border-top:4px solid #1B2A41;border-radius:14px;padding:12px 14px}.hm .mo1 h3{margin:0 0 10px;font-size:17px;color:#1B2A41!important;background:none!important;border:0!important;padding:0!important}.hm .mo1 .ph{min-height:110px;border:2px dashed #f2c9a5;border-radius:10px;background:#FFF4E8;display:flex;align-items:center;justify-content:center;color:#a8672f;font-weight:800}
@media(max-width:1099px){.hm .cols2,.hm .r1,.hm .mo{grid-template-columns:1fr}.hm .mo1 .ph{min-height:70px}}
.hm .hero2:after{display:none!important}.hm .hart{position:absolute;inset-inline-end:22px;top:14px;width:130px;height:84px;z-index:1;pointer-events:none}.hm .hart .hoop{position:absolute;inset-inline-start:0;top:0;width:80px;height:80px}.hm .hart .ball{position:absolute;inset-inline-start:70px;top:38px;width:46px;height:46px;filter:drop-shadow(0 4px 6px rgba(0,0,0,.35))}.hm .hero2 h1,.hm .hero2 p{position:relative;z-index:2}.hm .hero2{background:radial-gradient(circle at 15% 20%,rgba(232,89,12,.35),transparent 45%),linear-gradient(135deg,#1B2A41,#2d4466)}
.hm .ni{height:110px;margin:-12px -14px 10px;border-radius:10px 10px 0 0;background:linear-gradient(135deg,#E8590C,#f5902f);display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative}.hm .ni svg{height:64px;width:auto}.hm .ni:before{content:'';position:absolute;inset:0;background:repeating-linear-gradient(135deg,rgba(255,255,255,.08) 0 12px,transparent 12px 24px)}.hm .ni img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.hm .ni svg{position:relative}
.hm .mo1 .ph{flex-direction:column;gap:6px;min-height:120px}.hm .av{width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#E8590C,#f5902f);display:flex;align-items:center;justify-content:center;overflow:hidden;border:3px solid #fff;box-shadow:0 2px 6px rgba(27,42,65,.25)}.hm .av svg{width:44px;height:44px;margin-top:6px}.hm .av img{width:100%;height:100%;object-fit:cover}
.hm .card h2:before{content:'';width:14px;height:14px;border-radius:50%;background:#E8590C;box-shadow:inset 0 0 0 2px #fff,0 0 0 2px #E8590C;flex:none;margin-inline-end:2px}.hm .card h2{justify-content:flex-start}.hm .card h2 a{margin-inline-start:auto}
.hm .card,.hm .nw,.hm .mo1{box-shadow:0 3px 10px rgba(27,42,65,.08)}
@media(max-width:1099px){.hm .hart{width:84px;height:58px;top:12px;inset-inline-end:10px}.hm .hart .hoop{width:52px;height:52px}.hm .hart .ball{inset-inline-start:44px;top:26px;width:30px;height:30px}.hm .hero2 h1,.hm .hero2 p{max-width:calc(100% - 96px)}.hm .ni{height:90px}}
.hm .sec{margin:20px 0 6px;font-size:22px;color:#1B2A41}.hm .welcome{background:#FFF4E8;border-radius:14px;padding:14px 18px;margin-top:16px}
@media(max-width:1099px){.hm .cols,.hm .news{grid-template-columns:1fr}.hm .tiles{grid-template-columns:repeat(4,1fr);gap:6px}.hm .tiles a{font-size:12px;padding:8px 2px}.hm .tiles a b svg{width:22px;height:22px}.hm .tiles a small{display:none}.hm .hero2 h1{font-size:26px}}
@media(max-width:1099px){.hm{display:flex;flex-direction:column}.hm .cols2,.hm .cols2 .rest,.hm .cols2 .rest .r1{display:contents}.hm .hero2{order:0}.hm .sec{order:1}.hm .news{order:2}.hm .r1>.card:first-child{order:3}.hm .cols2>.card{order:4}.hm .r1>.card:last-child{order:5}.hm .mo{order:6}.hm .welcome{order:7}.hm .cols2>.card,.hm .r1>.card,.hm .mo{margin-top:14px}}</style>"""
HART='''<div class="hart" data-slot="hero-photo"><svg viewBox="0 0 100 100" class="hoop" aria-hidden="true"><rect x="8" y="4" width="84" height="52" rx="6" fill="#fff" fill-opacity=".9" stroke="#1B2A41" stroke-width="3"/><rect x="32" y="24" width="36" height="26" fill="none" stroke="#E8590C" stroke-width="3"/><ellipse cx="50" cy="62" rx="22" ry="6" fill="none" stroke="#E8590C" stroke-width="4"/><path d="M28 63l8 30M72 63l-8 30M40 67l4 28M60 67l-4 28M50 68v28M30 78h40M34 90h32" fill="none" stroke="#fff" stroke-width="2.2"/></svg><svg viewBox="0 0 100 100" class="ball" aria-hidden="true"><circle cx="50" cy="50" r="46" fill="#E8590C" stroke="#1B2A41" stroke-width="3.5"/><path d="M50 4v92M4 50h92M17 17c18 18 18 48 0 66M83 17c-18 18-18 48 0 66" fill="none" stroke="#1B2A41" stroke-width="3"/></svg></div>'''
NI=['''<svg viewBox="0 0 100 60" aria-hidden="true"><path d="M36 6h28v18a14 14 0 0 1-28 0zM36 12H22v6a12 12 0 0 0 12 12M64 12h14v6a12 12 0 0 1-12 12M50 38v10M38 54h24" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>''','''<svg viewBox="0 0 100 60" aria-hidden="true"><g transform="translate(25 5) scale(.5)"><circle cx="50" cy="50" r="46" fill="#fff" stroke="#E8590C" stroke-width="3.5"/><path d="M50 4v92M4 50h92M17 17c18 18 18 48 0 66M83 17c-18 18-18 48 0 66" fill="none" stroke="#E8590C" stroke-width="3"/></g><path d="M62 30h24M62 20h30M62 40h18" stroke="#fff" stroke-width="4" stroke-linecap="round"/></svg>''','''<svg viewBox="0 0 100 60" aria-hidden="true"><rect x="22" y="6" width="56" height="48" rx="6" fill="none" stroke="#fff" stroke-width="4"/><path d="M30 20h40M30 31h40M30 42h24" stroke="#fff" stroke-width="4" stroke-linecap="round"/></svg>''']
PERSON='''<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="38" r="17" fill="#fff"/><path d="M16 94c0-22 15-34 34-34s34 12 34 34z" fill="#fff"/></svg>'''
def block(rel,lang):
    t=T[lang]; ar=lang=='ar'
    def R(p): return posixpath.relpath(p.split('#')[0],posixpath.dirname(rel) or '.')+('#'+p.split('#')[1] if '#' in p else '')
    def TL(tm): return '<a class="tl" href="%s">%s</a>'%(R(('p/' if ar else 'en/p/')+tm['slug']+'.html'),esc(tm['ar'] if ar else tm['en']))
    o=['<div class="hm">',CSS]
    o.append('<div class="hero2">'+HART+'<h1>%s</h1><p>%s</p><div class="tiles">%s</div></div>'%(t['hero'],t['sub'],''.join('<a href="%s"><b>%s</b>%s<small>%s</small></a>'%(R(h) if not h.startswith('../') else R('en/'+h[3:] if False else h),i,esc(n),esc(s)) for i,n,h,s in [(a,b,c,d) for a,b,c,d in t['tiles']])))
    # matches col
    mc=['<div class="mc"><small>%s | %s</small><div class="vs">%s × %s</div><small>%s | %s</small></div>'%(esc(t['dec_t']),esc(t['dec_d']),TL(team('c','الاتحاد السكندري')),TL(team('c','الأهلي')),esc(t['dec_tm']),esc(t['nov']))]
    for cat_ar,cat_en,tm,tt,f in u13[:6]:
        o2=team('c',f['opp']); host=f['host'] if ar else (f.get('host_en') or f['host'])
        mc.append('<div class="mc"><small>%s | %s</small><div class="vs">%s × %s</div><small>%s %s</small></div>'%(esc(cat_ar if ar else cat_en),esc(t['today']),TL(tt),TL(o2) if o2 else esc(f['opp']),esc(tm),('| '+esc(host)) if host else '| '+t['nov']))
    mcols='<div class="card"><h2>%s <a href="%s">%s</a></h2>%s</div>'%(t['up'],R('p/matches.html' if ar else 'en/p/en-matches.html'),t['all'],''.join(mc))
    tc='<div class="card"><h2>%s</h2>%s</div>'%(t['tour'],''.join('<div class="tl2">%s<span><a href="%s">%s</a><a href="%s">%s</a></span></div>'%(esc(n),R(rh),t['rs'],R(sh),t['stl']) for n,rh,sh in t['tours']))
    rows=''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(r[2][0],TL(tm),r[2][2],r[2][3],r[2][4],r[2][8]) for _,tm,r in [(a,b,{'2':c}) for a,b,c in pb[:6]]) if False else ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'%(row[0],TL(tm),row[2],row[3],row[4],row[8]) for _,tm,row in pb[:6])
    sc='<div class="card"><h2>%s <a href="%s">%s</a></h2><small>%s</small><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'%(t['st'],R('p/standings.html#d-premier-b' if ar else 'en/p/en-standings.html#d-premier-b'),t['full'],esc(t['pbn']),''.join('<th>%s</th>'%h for h in t['hdr']),rows)
    mo=[('لاعب الشهر','مدرب الشهر','حكم الشهر'),('Player of the Month','Coach of the Month','Referee of the Month')][0 if ar else 1]
    soon='قريباً' if ar else 'Coming soon'
    mb=''.join(('<div class="mo1"><h3>%s</h3><div class="ph"><div class="av" data-slot="month-photo">'+PERSON+'</div><span>%s</span></div></div>')%(x,soon) for x in mo)
    o.append('<div class="cols2">%s<div class="rest"><div class="r1">%s%s</div><div class="mo">%s</div></div></div>'%(mcols,tc,sc,mb))
    o.append('<h2 class="sec">%s</h2><div class="news">%s</div>'%(t['news'],''.join(('<div class="nw"><div class="ni" data-slot="news-photo">'+NI[i]+'</div><small>%s</small><h3><a href="%s">%s</a></h3><p>%s</p></div>')%(esc(a),R(d),esc(b),esc(c)) for i,(a,b,c,d) in enumerate([t['n1'],t['n2'],t['n3']]))))
    o.append('</div>')
    return ''.join(o)
n=0
for rel,lang in PAGES.items():
    p=os.path.join(ROOT,rel); s=open(p,encoding='utf8').read()
    s=re.sub(r'<div class="hm">.*?<!--/hm-->','',s,flags=re.S)
    i=s.find('<div class="wp-block-group has-background"')
    if i<0: print('nogroup',rel); continue
    d=0;end=None
    for m in re.finditer(r'<(/?)div\b[^>]*>',s[i:]):
        d+=-1 if m.group(1) else 1
        if d==0: end=i+m.end(); break
    old=s[i:end]
    wel=re.findall(r'<h2[^>]*>.*?</h2>.*',old,re.S)
    welcome=''
    m=re.search(r'(<h2 class="wp-block-heading[^>]*>.*)$',old[:-6],re.S)
    if m: welcome='<div class="welcome">'+re.sub(r'<style.*?</style>','',m.group(1),flags=re.S)+'</div>'
    new=block(rel,lang)
    art=''
    j=old.find('<div id="murtabit-final"')
    if j>=0:
        d=0
        for m in re.finditer(r'<(/?)div\b[^>]*>',old[j:]):
            d+=-1 if m.group(1) else 1
            if d==0: art=old[j:j+m.end()]; break
    new=new[:-6]+'<div style="margin-top:16px">'+art+'</div></div>'
    new=new[:-6]+welcome+'</div><!--/hm-->'
    s=s[:i]+new+s[end:]
    open(p,'w',encoding='utf8').write(s); n+=1; print(rel,len(old),len(new))
