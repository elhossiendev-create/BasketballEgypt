# Builds statisticians/referees data blocks and the executives page from table officials. Usage: officials_pages.py ROOT
import re,sqlite3,sys,html
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
c=sqlite3.connect('/tmp/central/multi_v3.db')
def rows(cat): return c.execute('select name,honorific,code,grade,role,branch,gender_inferred,source_url,fetched_at,source_page_modified from officials where category=? order by display_order,id',(cat,)).fetchall()
def rw(path,fn):
    s=open(path,encoding='utf8').read();n=fn(s)
    if n!=s: open(path,'w',encoding='utf8').write(n)
# referees: same order as before
ref=rows('referee')
rtxt='\n'.join('%s|%s|%s|%s'%(r[3],r[0],r[5],r[6] or '') for r in ref)
rw(ROOT+'/p/referees.html',lambda s:re.sub(r'(id="refdata">\n).*?(\n</script>)',lambda m:m.group(1)+rtxt+m.group(2),s,count=1,flags=re.S))
st=rows('statistician')
stxt='\n'.join('%s|%s|%s'%(r[0],r[5],r[2]) for r in st)
rw(ROOT+'/p/statisticians.html',lambda s:re.sub(r'(id="stdata">\n).*?(\n</script>)',lambda m:m.group(1)+stxt+m.group(2),s,count=1,flags=re.S))
# executives page from the statisticians template
def fmt(d): y,m,dd=d.split('-');return '%s/%s/%s'%(dd,m,y)
board=rows('fed_board');ex=rows('fed_exec');reg=rows('region_board')
src=board[0][7];fd=fmt(board[0][8])
_SUEZ=[('ك. محمد متولي','رئيس مجلس الإدارة'),('أ. ناصر يونس','نائب رئيس الفرع وعضو'),('أ. محمد فوزي','أمين الصندوق وعضو'),('ك. مدحت أحمد عبد الرحيم','المدير التنفيذي وعضو'),('ك. محمد عيسى إبراهيم','عضو')]
def _reg_li(r):
    if 'السويس' in (r[5] or ''):
        return "<li><span><b>%s</b></span><small>%s</small><ul>%s</ul><small>المصدر: التصميم الرسمي لتشكيل مجلس إدارة فرع السويس والإسماعيلية (الاتحاد المصري لكرة السلة)، 1/12/2026.</small></li>"%(html.escape(r[5]),'',''.join("<li><span>%s</span><small>%s</small></li>"%x for x in _SUEZ))
    return "<li><span>%s</span><small>غير متاح</small></li>"%html.escape(r[5])

def card(r):
    nm=((r[1]+' ') if r[1] else '')+r[0]
    return "<li><span>%s</span><small>%s</small></li>"%(html.escape(nm),html.escape(r[4] or 'غير متاح'))
body="""<div class='post-body entry-content float-container' id='post-body-7468418779101317740'>
<div class="wp-block-group has-background" style="border-radius:16px;background-color:#FFF4E8;padding-top:20px;padding-right:18px;padding-bottom:20px;padding-left:18px">
<h2 class="wp-block-heading has-text-color" style="color:#1B2A41;font-size:26px;line-height:1.4">🏛 التنفيذيين</h2>
<p style="font-size:17px;line-height:1.9">مجلس إدارة الاتحاد المصري لكرة السلة ومجالس إدارة الفروع، كما نشرها الاتحاد على موقعه الرسمي. أي بيان لم ينشره الاتحاد مكتوب فيه "غير متاح".</p>
<p style="font-size:14px;color:#555">المصدر: <a href="%s">egypt.basketball، الهيكل التنظيمي</a> (تاريخ النقل: %s).</p>
</div>
<style>
#exlist{margin:18px 0}#exlist details{border:2px solid #E8590C;border-radius:14px;background:#FFF4E8;margin:0 0 12px;overflow:hidden}
#exlist summary{padding:14px 18px;font-weight:700;font-size:18px;color:#1B2A41;list-style:none}#exlist summary::-webkit-details-marker{display:none}
#exlist summary:after{content:"\\25BE";float:left;color:#E8590C}#exlist details[open] summary{background:#1B2A41;color:#fff}
#exlist ul{list-style:none;margin:0;padding:6px 18px 12px;background:#fff}
#exlist li{flex-wrap:wrap;display:flex;justify-content:space-between;gap:12px;padding:9px 0;border-bottom:1px solid #f0e2d3}
#exlist li small{color:#777}#exlist p{margin:0;padding:10px 18px 14px;background:#fff}
</style>
<div id="exlist">
<details open><summary>مجلس إدارة الاتحاد (%d)</summary><ul>%s</ul></details>
<details open><summary>الإدارة التنفيذية للاتحاد (%d)</summary><ul>%s</ul></details>
<details><summary>مجلس إدارة كل منطقة (%d فرع)</summary>%s</details>
</div>
</div>
"""%(src,fd,len(board),''.join(card(r) for r in board),len(ex),''.join(card(r) for r in ex),len(reg),
 '<p>غير متاح: الاتحاد لم ينشر أسماء أعضاء مجالس إدارة باقي الفروع على موقعه الرسمي (فرع السويس والإسماعيلية منشور من تصميم رسمي للفرع).</p><ul>'+''.join(_reg_li(r) for r in reg)+'</ul>')
t=open(ROOT+'/p/statisticians.html',encoding='utf8').read()
i=t.find("<div class='post-body");j=t.find("<div class='post-bottom'")
n=t[:i]+body+t[j:]
n=n.replace('statisticians.html','executives.html').replace('الإحصائيون | Egy','التنفيذيون | Egy').replace('"headline": "الإحصائيون"','"headline": "التنفيذيون"')
n=re.sub(r'(<h1 class=\'post-title entry-title\'>\s*)[^<]*','\\1التنفيذيين\n',n,count=1)
n=re.sub(r'("description": ")[^"]*','\\1مجلس إدارة الاتحاد المصري لكرة السلة',n,count=1)
k=n.find("<div class='post-body");n=n[:k].replace('الإحصائيون','التنفيذيون').replace('الإحصائيين','التنفيذيين')+n[k:]
open(ROOT+'/p/executives.html','w',encoding='utf8').write(n)
print('ref',len(ref),'stat',len(st),'board',len(board),'exec',len(ex),'regions',len(reg))
