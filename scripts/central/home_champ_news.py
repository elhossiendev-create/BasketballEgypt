# Home page: Murtabit champion article as the first box in the news grid (AR + EN). Idempotent via <!--CHN--> markers.
import sys,re,html,importlib.util
R=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
sp=importlib.util.spec_from_file_location('nl','/tmp/central/news_links.py'); nl=importlib.util.module_from_spec(sp); sp.loader.exec_module(nl)
E=html.escape
ITEMS_AR=[
 ('بطولة إفريقيا للأندية سيدات 2026 | الثلاثاء 8 ديسمبر 2026',
  'قرعة WBLA 2026: الأهلي في المجموعة الأولى مع CNSS الكونغولي وFBA الإيفواري',
  'قرعة بطولة إفريقيا للأندية لكرة السلة سيدات 2026 أقيمت في أبيدجان 8 ديسمبر: المجموعات الثلاثة كاملة، والأهلي حامل اللقب في المجموعة الأولى.',
  'p/news-wbla-2026-draw-groups.html','https://egybasketball.com/p/news-wbla-2026-draw-groups.html'),
 ('بطولة إفريقيا للأندية سيدات 2026 | الجمعة 4 ديسمبر 2026',
  'القاهرة تستضيف بطولة إفريقيا للأندية لكرة السلة سيدات 2026 بمشاركة 12 فريقاً',
  'تفاصيل بطولة إفريقيا للأندية لكرة السلة سيدات 2026 في القاهرة من 11 إلى 20 ديسمبر: الفرق الـ12 ونظام البطولة.',
  'p/news-wbla-2026-cairo-ahly-host.html','https://egybasketball.com/p/news-wbla-2026-cairo-ahly-host.html'),
 ('بطولة إفريقيا للأندية سيدات 2026 | الخميس 3 ديسمبر 2026',
  'تدعيمات قوية لسلة الأهلي سيدات قبل بطولة إفريقيا للأندية 2026',
  'الأهلي سيدات يدعم صفوفه قبل بطولة إفريقيا للأندية 2026 التي يستضيفها في القاهرة.',
  'p/news-wbla-2026-ahly-women-signings.html','https://egybasketball.com/p/news-wbla-2026-ahly-women-signings.html'),
]
ITEMS_EN=[
 ('WBLA 2026 | Tuesday 8 December 2026',
  'WBLA 2026 draw held on 7 December in Abidjan',
  'The draw for the FIBA Women\'s Basketball League Africa 2026 takes place on Monday 7 December 2026 in Abidjan, with holders Al Ahly in the field.',
  'p/en-news-wbla-2026-draw-2026-12-09.html','https://egybasketball.com/en/p/en-news-wbla-2026-draw-2026-12-09.html'),
 ('WBLA 2026 | Friday 4 December 2026',
  'Cairo hosts the FIBA Women\'s Basketball League Africa 2026 with 12 clubs',
  'Everything about WBLA 2026 in Cairo, 11-20 December: the 12 clubs and how the competition works.',
  'p/en-news-wbla-2026-cairo-ahly-host.html','https://egybasketball.com/en/p/en-news-wbla-2026-cairo-ahly-host.html'),
 ('WBLA 2026 | Thursday 3 December 2026',
  'Al Ahly women strengthen their squad before the 2026 African club championship',
  'Al Ahly women add to their roster ahead of the FIBA Women\'s Basketball League Africa 2026 they host in Cairo.',
  'p/en-news-wbla-2026-ahly-women-signings.html','https://egybasketball.com/en/p/en-news-wbla-2026-ahly-women-signings.html'),
]
def box(lang):
    items=ITEMS_AR if lang=='ar' else ITEMS_EN
    out=[]
    for lab,t,d,href,u in items:
        out.append('<!--CHN--><div class="nw"><small>%s</small><h3><a href="%s">%s</a></h3><p>%s</p>%s</div><!--/CHN-->'%(E(lab),href,E(t),E(d),nl.share_row(u,t,lang)))
    return ''.join(out)
for f,lang in (('index.html','ar'),('en/index.html','en')):
    p=R+'/'+f; s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--CHN-->.*?<!--/CHN-->','',s,flags=re.S)
    k='<div class="news">'; i=s.find(k)
    if i<0: print(f,'no anchor'); continue
    i+=len(k); s=s[:i]+box(lang)+s[i:]; open(p,'w',encoding='utf8').write(s); print(f,'ok')
