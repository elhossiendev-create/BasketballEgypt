"""Render two World Cup qualifying hub modules from the verified FIBA data snapshots."""
from pathlib import Path
from datetime import date
from html import escape
import json,re,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm')
data=json.loads((root/'data/wc2027.json').read_text()); extra=json.loads((root/'data/wc2027-hub-results.json').read_text())
article='/p/news-lebanon-world-cup-2027-qualification.html'; assert (root/article[1:]).is_file()
regions={x['key']:x for x in data['regions']}
active={r['code']:(g['letter'],r) for v in regions.values() for g in v['groups'] for r in g['rows']}
focus={'africa':['EGY','TUN','LBA'],'asia':['LBN','JOR','QAT','KSA','SYR','IRQ']}
elim={x['code']:x for x in extra['eliminated_first_round']}
months='يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split()
start='<!--WCHUBFEED-->'; end='<!--/WCHUBFEED-->'
def lk(u,t): return f'<a href="{escape(u,quote=True)}">{escape(t)}</a>'
def table(labels,rows,lang):
 return f'<div style="overflow-x:auto"><table dir="{"rtl" if lang=="ar" else "ltr"}" style="width:100%;border-collapse:collapse;text-align:start"><thead><tr>'+''.join(f'<th scope="col" style="padding:8px;background:#1b2a41;color:#fff;text-align:start">{escape(x)}</th>' for x in labels)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td style="padding:8px;border-bottom:1px solid #eadacb;text-align:start">{x}</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def date_label(d,ar): return f'{d.day} {months[d.month-1]} {d.year}' if ar else d.strftime('%d %B %Y').lstrip('0')
for lang,path in [('ar','p/wc2027.html'),('en','en/p/en-wc2027.html')]:
 ar=lang=='ar'; prefix='wc2027' if ar else 'en-wc2027'; loc={k:prefix+'-'+k+'.html' for k in regions}
 title='آخر نتائج التصفيات' if ar else 'Latest qualifying results'
 items=[]
 for r in extra['results']:
  winner=max(r['home']['score'],r['away']['score'])
  d=date.fromisoformat(r['date'])
  def fmt(t):
   x=f'{escape(t[lang])} <bdi style="display:inline-block;padding:0 .4em">{t["score"]}</bdi>'
   if t['score']==winner: return f'<strong style="color:#0b6b3a">{"✓ " if ar else ""}{x}{"" if ar else " ✓"}</strong>'
   return x
  items.append([f'<time datetime="{d}">{date_label(d,ar)}</time>',fmt(r['home']),fmt(r['away']),lk(r['url'],'تفاصيل المباراة' if ar else 'Game details')])
 scores=table(['التاريخ المحلي','صاحب الأرض والنتيجة','الضيف والنتيجة','المصدر'] if ar else ['Local date','Home and score','Away and score','Source'],items,lang)
 cap='<p style="font-size:.92em;color:#555">'+('ثلاث مباريات من ختام نافذة نوفمبر في الأمريكتين، والتواريخ بتوقيت مكان المباراة.' if ar else 'Three games from the close of the November window in the Americas. Dates are at the venue.')+'</p>'
 links=' · '.join([lk(loc['americas'],'ترتيب الأمريكتين' if ar else 'Americas standings'),lk(prefix+'-news.html','أخبار المونديال' if ar else 'World Cup news')])
 h=start+f'<section id="latest-qualifying-results" dir="{"rtl" if ar else "ltr"}"><h2>{title}</h2>'+scores+cap+'<p>'+links+'</p></section>'
 h+='<section id="arab-teams"><h2>'+('المنتخبات العربية' if ar else 'Arab national teams')+'</h2>'
 for reg,codes in focus.items():
  items=[]
  for code in codes:
   if code in elim:
    r=elim[code]; g=r['group']; label=r[lang]; status='خرج من الدور الأول' if ar else 'Eliminated in the first round'; src=r['url']; ln=lk(src,label)
   else:
    g,r=active[code]; label=r['name_'+lang]; status=('المستضيف: متأهل تلقائيًا' if ar else 'Host: automatically qualified') if r['host'] else (('ضمن التأهل' if ar else 'Qualified') if r['qualified'] else ('لم يضمن التأهل' if ar else 'Not qualified yet'))
    if code in ('LBN','QAT'):
     href=prefix+'-team-'+('lebanon' if code=='LBN' else 'qatar')+'.html'
     assert (root/Path(path).parent/href).is_file(); ln=lk(href,label)
    else: ln=lk(loc[reg],label)
   rank=f'<bdi dir="ltr">{g} / {r["rank"]}</bdi>'
   if code in elim: rank+=' <small>'+('الدور الأول' if ar else 'First round')+'</small>'
   if code=='QAT': rank+=' <small>'+('للمتابعة فقط' if ar else 'For tracking only')+'</small>'
   items.append([ln,rank,str(r['w']),str(r['l']),escape(status)])
  nm=regions[reg]['ar' if ar else 'en']; h+=f'<h3>{lk(loc[reg],nm)}</h3>'+table(['المنتخب','المجموعة / المركز','فوز','خسارة','حالة التأهل'] if ar else ['Team','Group / rank','Wins','Losses','Status'],items,lang)
 h+='<p>'+lk(article,'خبر تأهل لبنان إلى كأس العالم' if ar else 'Read the Lebanon qualification story (Arabic)')+'</p></section>'+end
 p=root/path; old=p.read_text()
 old=re.sub(r'<!--WCHUBFEED-->.*?<!--/WCHUBFEED-->','',old,count=1,flags=re.S)
 anchor='<h2>المناطق الأربعة</h2>' if ar else '<h2>The four regions</h2>'; assert old.count(anchor)==1,path
 if not ar:
  old=old.replace('<div class="nw">','<div class="nw" dir="ltr" style="direction:ltr;text-align:left">',1).replace('<table dir="rtl"','<table dir="ltr"')
 twin='/en/p/en-wc2027.html' if ar else '/p/wc2027.html'
 old=re.sub(r"<p class='src'><a[^>]+hreflang='en'[^>]*>English version</a></p>",lambda _: '<p class="src">'+lk(twin,'English version' if ar else 'النسخة العربية')+'</p>',old,count=1)
 p.write_text(old.replace(anchor,h+anchor,1))
