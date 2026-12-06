import re
R='/tmp/gm/'
CFG={'index.html':dict(l='ar',
 tg='🏆 كأس السوبر المصري لكرة السلة (رجال)',
 tm='<a href="p/t-al-ahly.html">الأهلي</a><span>×</span><span style="color:#fff;font-weight:800">الزمالك</span>',
 wh='الاثنين 14 ديسمبر 2026 | التوقيت يُعلن لاحقاً | الملعب: الصالة الرئيسية بمجمع صالات د. حسن مصطفى، 6 أكتوبر',
 nt='موعد المباراة: الاثنين 14 ديسمبر 2026، والتوقيت يُعلن لاحقاً',
 go='تفاصيل المباراة',href='p/super-men.html',
 TX='كأس السوبر المصري (رجال): الأهلي × الزمالك، الاثنين 14 ديسمبر 2026، والتوقيت يُعلن لاحقاً',U='https://egybasketball.com/p/super-men.html'),
 'en/index.html':dict(l='en',
 tg='🏆 Egyptian Basketball Super Cup (men)',
 tm='<a href="p/t-al-ahly.html">Al Ahly</a><span>×</span><span style="color:#fff;font-weight:800">Zamalek</span>',
 wh='Monday 14 December 2026 | Tip-off time to be announced | Venue: Main Hall, Dr Hassan Moustafa Halls Complex, 6th of October',
 nt='Match date: Monday 14 December 2026. Tip-off time to be announced',
 go='Match details',href='../p/super-men.html',
 TX='Egyptian Super Cup (men): Al Ahly x Zamalek, Mon 14 Dec 2026, tip-off time to be announced',U='https://egybasketball.com/p/super-men.html')}
for f,c in CFG.items():
    s=open(R+f,encoding='utf8').read()
    i=s.index('<div class="cdb" data-l="%s"'%c['l']); j=s.index('<div class="bsh">',i)
    seg=s[i:j]
    seg=re.sub(r'data-t="[^"]+"','data-t="2026-12-14T00:00:00+02:00"',seg,1)
    seg=re.sub(r'<!--SC-->.*?<!--/SC-->','',seg,flags=re.S); seg=re.sub(r'<!--CH-->.*?<!--/CH-->','',seg,flags=re.S)
    seg=re.sub(r'<p class="tg">.*?</p>','<p class="tg">%s</p>'%c['tg'],seg,1,flags=re.S)
    seg=re.sub(r'<div class="tm">.*?</div>','<div class="tm">%s</div>'%c['tm'],seg,1,flags=re.S)
    seg=re.sub(r'<p class="wh">.*?</p>','<p class="wh">%s</p>'%c['wh'],seg,1,flags=re.S)
    seg=re.sub(r'<div class="cdc".*?</div></div></div>','',seg,1,flags=re.S) if False else seg
    seg=re.sub(r'<p class="nt">.*?</p>','<p class="nt">%s</p>'%c['nt'],seg,1,flags=re.S)
    # hide countdown boxes (time TBA)
    seg=seg.replace('<div class="cdc">','<div class="cdc" style="display:none">')
    k=s.index('</script></div></div>',j)+len('</script></div></div>')
    bsh=s[j:k]
    bsh=re.sub(r'<a class="go" href="[^"]*">[^<]*</a>','<a class="go" href="%s">%s</a>'%(c['href'],c['go']),bsh,1)
    bsh=re.sub(r'var U="[^"]*",M="",TX="[^"]*"','var U="%s",M="",TX="%s"'%(c['U'],c['TX']),bsh,1)
    s=s[:i]+seg+bsh+s[k:]
    s=re.sub(r'<!--HPOLL-->.*?<!--/HPOLL-->','<!--HPOLL--><!--/HPOLL-->',s,flags=re.S)
    open(R+f,'w',encoding='utf8').write(s); print(f,'ok','Ittihad' in seg)
