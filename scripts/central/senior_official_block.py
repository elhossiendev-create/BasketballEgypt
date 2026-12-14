# -*- coding: utf-8 -*-
"""يكتب بلوك «الدرجة الأولى رجال» في p/standings.html من جداول الاتحاد الرسمية (imported_standings)
بدل الحساب من ماتشاتنا الناقصة. usage: senior_official_block.py ROOT [--apply]"""
import re,sqlite3,sys,html
ROOT=(sys.argv[1] if len(sys.argv)>1 else '/tmp/gm').rstrip('/'); APPLY='--apply' in sys.argv
db=sqlite3.connect('/tmp/central/multi_v3.db')
rows=db.execute("select group_label,rank,team_name,played,wins,losses,pf,pa,diff,pts,note from imported_standings where tournament_id=51 order by group_label,rank").fetchall()
groups={}
for g,r,n,p,w,l,pf,pa,d,pts,note in rows: groups.setdefault(g,[]).append((r,n,p,w,l,pf,pa,d,pts))
asof='13-12-2026'
TD='<td style="border:1px solid #bbb;padding:3px">%s</td>'
def table(rs):
    hd=''.join('<th style="border:1px solid #bbb;padding:3px;background:#eee">%s</th>'%h for h in ['#','الفريق','لعب','فوز','خسارة','له','عليه','الفارق','النقاط'])
    body=''.join('<tr>'+TD%r+TD%html.escape(n)+TD%p+TD%w+TD%l+TD%pf+TD%pa+TD%('\u200e%s\u200e'%d if d<0 else d)+TD%pts+'</tr>' for r,n,p,w,l,pf,pa,d,pts in rs)
    open_tag = '<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:13px">'
    return open_tag + '<thead><tr>' + hd + '</tr></thead><tbody>' + body + '</tbody></table></div>'
inner='<p>الأرقام الرسمية حتى %s (جداول الاتحاد المصري لكرة السلة).</p>'%asof
for g in ['المجموعة الأولى','المجموعة الثانية','المجموعة الثالثة','المجموعة الرابعة']:
    if g in groups:
        inner+='<h3>الدرجة الأولى رجال — %s (حتى %s)</h3>%s'%(g,asof,table(groups[g]))
inner+('<p style="font-size:13px;color:#6b7280">جدول المجموعة الرابعة فيه فرق ٣٨ نقطة بين مجموع «له» ومجموع «عليه» — '
       'ده في الجدول الرسمي نفسه ومتنقل زي ما هو.</p>')
inner+='<p class="xl" style="margin:8px 0"><a style="display:inline-block;background:#E8590C;color:#fff;border-radius:14px;padding:5px 14px;font-weight:700;text-decoration:none" href="c-first-men.html">🏆 النتائج</a> <a href="standings-first-men.html" style="font-weight:700">صفحة ترتيب الدرجة الأولى رجال</a></p>'
s=open(ROOT+'/p/standings.html',encoding='utf8').read()
i=s.find('<details class="grp" id="d-first-men">'); j=s.find('</details>',i)
assert i>0 and j>i
head=s[i:s.find('<div class="gin">',i)+len('<div class="gin">')]
new=head+inner+'</div></details>'
out=s[:i]+new+s[j+len('</details>'):]
print('block',len(new),'chars; groups',len(groups))
if APPLY:
    open(ROOT+'/p/standings.html','w',encoding='utf8').write(out); print('written')
