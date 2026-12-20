# Coach pages from DB: index data block (p/coaches.html) + "teams and clubs coached" section on profile pages. Usage: coaches_pages.py ROOT
import re,sqlite3,sys,html
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
import os
sys.path.insert(0,'/tmp/central'); import team_link as TL
c=sqlite3.connect(os.environ.get('COACH_DB','/tmp/central/multi_v3.db'))
for col in ('bio text','photo_url text'):
    try: c.execute('alter table coaches add column '+col)
    except Exception: pass
def build_index():
    global rows
    # index data: grade|name|branch|gender|slug  (grade-less coaches are not listed in the grade groups)
    rows=c.execute("select grade,name,branch,gender_inferred,profile_slug from coaches where grade is not null order by grade,name").fetchall()
    rows.sort(key=lambda r:(re.sub("[\u064b-\u0652]","",r[0]),r[1]))
    txt='\n'.join('|'.join([re.sub('[\u064b-\u0652]','',r[0]),r[1],r[2] or 'غير متاح',r[3] or '']+([r[4]] if r[4] else [])) for r in rows)
    p=ROOT+'/p/coaches.html';s=open(p,encoding='utf8').read()
    n=re.sub(r'(id="coachdata"[^>]*>\n?).*?(\n?</script>)',lambda m:m.group(1)+txt+m.group(2),s,count=1,flags=re.S)
    if n!=s: open(p,'w',encoding='utf8').write(n)
    

# club links: from the clubs index page (exact name -> page)
links={}
cs=open(ROOT+'/p/clubs.html',encoding='utf8').read()
for href,t in re.findall(r'<a[^>]+href=["\']((?:club-)[^"\']+\.html)["\'][^>]*>(.*?)</a>',cs,re.S):
    t=html.unescape(re.sub('<[^>]+>','',t)).strip()
    links.setdefault(t,href)
def sec(cid):
    a=c.execute('''select a.club_id,a.club_text,a.team_id,a.tournament_id,a.role,a.start_date,a.end_date,a.is_current,s.label,cl.name_ar,t.name_ar,ag.code from coach_assignments a left join seasons s on s.id=a.season_id left join clubs cl on cl.id=a.club_id left join teams t on t.id=a.team_id left join tournaments tr on tr.id=a.tournament_id left join age_groups ag on ag.id=tr.age_group_id where a.coach_id=? order by a.is_current desc,a.id''',(cid,)).fetchall()
    cur_li=''; past_li=''
    for club_id,ct,team_id,trn,role,sd,ed,cur,season,cn,tn,agc in a:
        name=cn or ct or 'غير متاح'
        lab=html.escape(tn or name)
        # the tournament's slugmap does not always carry the team (a stage-only tournament, a new
        # team): fall back to the team's own page from team_page_link so the name is never bare
        tl=(TL.get(ROOT,trn,team_id) or TL.get(ROOT,None,team_id)) if team_id else None
        if tl: lab='<a class="tl" href="%s">%s</a>'%(tl,lab)
        elif team_id and agc and os.path.exists(ROOT+'/p/c-%s.html'%agc): lab='<a class="tl" href="c-%s.html">%s</a>'%(agc,lab)
        elif cn and cn in links: lab='<a class="tl" href="%s">%s</a>'%(links[cn],lab)
        per=(season and 'موسم '+season) or ((sd or ed) and '%s إلى %s'%(sd or 'غير متاح',ed or 'غير متاح')) or 'غير متاح'
        row='<li><b>%s</b><br><small>الدور: %s | الفترة: %s | %s</small></li>'%(lab,html.escape(role or 'غير متاح'),html.escape(per),'حالي' if cur else 'الحالة: غير متاح')
        if cur: cur_li+=row
        else: past_li+=row
    out=''
    if cur_li: out+='<h2>الفرق الحالية</h2><ul class="as">%s</ul>'%cur_li
    if past_li: out+='<h2>الفرق والأندية التي دربها سابقاً</h2><ul class="as">%s</ul>'%past_li
    return '<!--assign-->%s<p style="font-size:13px;color:#777">الفترات غير المنشورة تظهر "غير متاح".</p><!--/assign-->'%out if out else ''
# RULE: a coach gets a page when he has real data: at least one coach_assignments row (club/team), OR a bio, OR a photo, OR an existing hand-written page (profile_slug).
# Slug: existing profile_slug, else auto "coach-<federation_code>" (or coach-id<N> without a code). No manual step.
import posixpath
elig=c.execute("""select id,name,grade,branch,federation_code,profile_slug,bio,photo_url from coaches c where profile_slug is not null or bio is not null or photo_url is not null or exists(select 1 from coach_assignments a where a.coach_id=c.id) order by id""").fetchall()
shell=open(ROOT+'/p/coach-ali-samir.html',encoding='utf8').read()
def assign_css(s): return s.replace('<style>','<style>.as{list-style:none;padding:0;margin:0 0 8px}.as li{background:#FFF4E8;border:1px solid #E8590C;border-radius:12px;padding:10px 14px;margin:0 0 8px}.as small{color:#555}',1) if '.as{' not in s else s
made=[]
for cid,name,grade,branch,code,slug,bio,photo in elig:
    if not (slug or bio or photo):
        # staff-only records (no coaching role) get no public page: the template labels everyone 'مدرب'
        roles=[r[0] for r in c.execute('select role from coach_assignments where coach_id=?',(cid,))]
        if roles and not any(('مدرب' in (r or '') or 'مدير فني' in (r or '')) for r in roles):
            continue
    if not slug:
        slug='coach-%s.html'%(code if code else 'id%d'%cid)
        c.execute('update coaches set profile_slug=? where id=?',(slug,cid)); c.commit()
    p=ROOT+'/p/'+slug
    if not os.path.exists(p):
        # auto page from the profile shell
        i=shell.find("<div class='post-body");j=shell.find("<div class='post-bottom'")
        head=shell[:i].replace('علي سمير علي مرسي',name).replace('coach-ali-samir.html',slug)
        head=re.sub(r'<meta[^>]*coach-ali-samir[^>]*>','',head)
        body="<div class='post-body entry-content float-container'><div dir=\"rtl\" style=\"text-align:right\"><h1 class=\"pt\">كابتن %s</h1><p>الدرجة: %s</p><p>الفرع: %s</p><p>كود الاتحاد: %s</p><h2>نبذة</h2><p>%s</p></div></div>"%(html.escape(name),html.escape(grade or 'غير متاح'),html.escape(branch or 'غير متاح'),html.escape(code or 'غير متاح'),html.escape(bio) if bio else 'غير متاح')
        open(p,'w',encoding='utf8').write(head+body+shell[j:])
    s=open(p,encoding='utf8').read()
    s=re.sub(r'<!--assign-->.*?<!--/assign-->','',s,flags=re.S)
    gr=grade
    if gr: s=s.replace('<li>الدرجة: قريباً</li>','<li>الدرجة: %s</li>'%gr)
    block=sec(cid)
    s=s.replace('<h2>نبذة</h2>',block+'<h2>نبذة</h2>',1)
    s=assign_css(s)
    open(p,'w',encoding='utf8').write(s); made.append(slug)
print('pages (rule)',len(made),made)

build_index()
print('index rows',len(rows))
