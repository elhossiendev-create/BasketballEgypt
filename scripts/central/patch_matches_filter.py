# Matches page: the selected day chip decides the list (only "الكل" shows all days). Idempotent.
import sys
f=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm')+'/p/matches.html'
s=open(f,encoding='utf8').read(); o=s
s=s.replace("var allMode = filtering && !pinned, active","var allMode = !!root.querySelector('.dy.on[data-d=\"all\"]'), active")
s=s.replace("(allMode ? ' (كل الأيام)' : '')","(allMode ? ' (كل الأيام)' : ' (في اليوم المحدد)')")
if 'none.textContent' not in s: s=s.replace("none.style.display = (active && n === 0) ? 'block' : 'none';","none.textContent = allMode ? 'لا توجد مباريات بهذه الفلاتر — جرّب مسح بعضها.' : 'لا توجد مباريات بهذه الفلاتر في اليوم المحدد — اختر يوم تاني أو «الكل».'; none.style.display = (active && n === 0) ? 'block' : 'none';")
if s!=o: open(f,'w',encoding='utf8').write(s); print('matches filter patched')
else: print('matches filter already ok')
