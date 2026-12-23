# -*- coding: utf-8 -*-
# Generic team pages t-tm-XXXXX.html for shared team rows linked from comp pages.
# Content: club + all 2026/27 matches grouped by tournament. Links only to pages that exist.
import re,os,glob,json,sqlite3,datetime,urllib.parse
R='/tmp/gm'; DBP='/tmp/central/multi_v3.db'
db=sqlite3.connect(DBP); db.row_factory=sqlite3.Row
pfiles={os.path.basename(x) for x in glob.glob(R+'/p/*.html')}
# team -> page map from slugmaps
team_page={}
for f in glob.glob('/tmp/central/slugmap_*.json'):
    for pg,(tid,tid_team) in json.load(open(f)).items():
        if pg in pfiles: team_page[(tid,tid_team)]=pg
# tournament -> c page map: scan c-*.html titles for tournament name
tname2page={}
for f in glob.glob(R+'/p/c-*.html'):
    h=open(f,encoding='utf8').read(40000)
    m=re.search(r'<title>([^<|]+)',h)
    if m: tname2page.setdefault(m.group(1).strip(),os.path.basename(f))
REG={2:'منطقة القاهرة',3:'منطقة الإسكندرية',4:'منطقة الجيزة',7:'منطقة بورسعيد'}
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
def ardate(s):
    d=datetime.date.fromisoformat(s); return '%s %d %s %d'%(WD[d.weekday()],d.day,MO[d.month-1],d.year)
def artime(s):
    if not s: return ''
    hh,mm=map(int,s.split(':')[:2]); ap='ص' if hh<12 else 'م'; h12=hh%12 or 12
    return '%d:%02d %s'%(h12,mm,ap)
def club_page(cid):
    for nm in ('club-c%d.html'%cid,):
        if nm in pfiles: return nm
    row=db.execute("select slug from clubs where id=?",(cid,)).fetchone()
    if row and row['slug']:
        nm='club-%s.html'%row['slug']
        if nm in pfiles: return nm
    return None
MCSS='.mc{border:1px solid #f2d9bf;border-radius:10px;padding:8px 10px;margin-bottom:8px;background:#FFF4E8;font-size:14px}.mc small{display:block;color:#555}.mc .vs{font-weight:800;color:#1B2A41;margin:2px 0}.mc .vs a{color:#1B2A41!important}.mc.done{background:#fff}.mc .sc{color:#E8590C}.mc .fin{font-weight:700}@media(min-width:701px){.mc{display:inline-block;width:49%;vertical-align:top;margin-inline-end:1%}}'
TPL=open(R+'/p/t-gezira-club-u18-girls.html',encoding='utf8').read()
OLD_URL='https://egybasketball.com/p/t-gezira-club-u18-girls.html'
OLD_TITLE='الجزيرة - ناشئات تحت 18 سنة: نتائج ومباريات وترتيب كرة السلة'
PB="<div class='post-body entry-content float-container' id='post-body-8537096431507886825'>"
def team_link(tid,tourn_id,name):
    pg=team_page.get((tourn_id,tid))
    if pg: return '<a class="tl" href="%s">%s</a>'%(pg,name)
    return name
def build(tid):
    t=db.execute("select t.*,c.name_ar cname,c.slug cslug from teams t left join clubs c on c.id=t.club_id where t.id=?",(tid,)).fetchone()
    name=t['name_ar']; slug=t['slug'] or ('tm-%05d'%tid)
    fn='t-%s.html'%slug
    matches=db.execute("""select m.*,ta.name_ar an,tb.name_ar bn,v.name_ar vn,tr.name_ar trn,tr.region_id
      from matches m join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id
      left join venues v on v.id=m.venue_id join tournaments tr on tr.id=m.tournament_id
      where (m.team_a_id=? or m.team_b_id=?) and m.status<>'cancelled' and m.match_date>='2026-08-01' order by m.match_date""",(tid,tid)).fetchall()
    bytr={}
    for m in matches: bytr.setdefault((m['tournament_id'],m['trn']),[]).append(m)
    # a group whose table is locked to an official federation sheet: the team page must show that
    # record, not the few matches we happen to hold (owner via Main, 23 Dec 2026)
    LOCKED={}
    for _r in db.execute("""select s.tournament_id, st.played, st.wins, st.losses, t.name_ar
                            from standings st join official_standings_groups o on o.group_id=st.group_id
                            join groups g on g.id=st.group_id join stages s on s.id=g.stage_id
                            join tournaments t on t.id=s.tournament_id
                            where st.team_id=?""",(tid,)):
        LOCKED[_r[0]]=(_r[1],_r[2],_r[3],_r[4])
    parts=['<div dir="rtl" style="text-align:right"><h1 class="pt">%s</h1>'%name]
    club=club_page(t['club_id'])
    cname=t['cname'] or name
    parts.append('<p><small>%s · الموسم 2026/2027</small></p>'%('النادي: '+ (('<a href="%s">%s</a>'%(club,cname)) if club else cname)))
    # basic data
    parts.append('<div class="tw"><table dir="rtl" style="width:100%;border-collapse:collapse;font-size:14px"><tbody>')
    def row(k,v): parts.append('<tr><td style="border:1px solid #bbb;padding:4px;background:#FFF3EA;font-weight:700;width:38%">'+k+'</td><td style="border:1px solid #bbb;padding:4px;background:#FFF3EA">'+v+'</td></tr>')
    row('اسم الفريق',name); row('النادي', ('<a href="%s">%s</a>'%(club,cname)) if club else cname)
    row('الموسم','2026/2027'); row('عدد البطولات هذا الموسم',str(len(bytr)))
    parts.append('</tbody></table></div>')
    last_played=None
    for (trid,trn),ms in sorted(bytr.items(),key=lambda kv:kv[0][1]):
        played=[m for m in ms if m['score_a'] is not None and m['score_b'] is not None]
        nosult=[m for m in ms if (m['score_a'] is None or m['score_b'] is None) and m['status']=='finished']
        up=[m for m in ms if (m['score_a'] is None or m['score_b'] is None) and m['status']!='finished']
        w=sum(1 for m in played if (m['score_a']>m['score_b'])==(m['team_a_id']==tid))
        l=len(played)-w
        rec_locked=LOCKED.get(trid)
        if rec_locked: w,l=rec_locked[1],rec_locked[2]
        if played:
            d=max(m['match_date'] for m in played if m['match_date'])
            if d and (not last_played or d>last_played): last_played=d
        tpage=tname2page.get(trn)
        parts.append('<h2>%s%s</h2>'%(('<a href="%s">%s</a>'%(tpage,trn)) if tpage else trn,
            (' <small>(%d مباراة، %d فوز، %d خسارة)</small>'%(rec_locked[0],w,l)) if rec_locked else
             ((' <small>(%d فوز، %d خسارة)</small>'%(w,l)) if played else '')))
        parts.append('<style>%s</style>'%MCSS)
        def card(m,mode='up'):
            ml='m-%d.html'%m['id']
            dtxt=ardate(m['match_date']) if m['match_date'] else 'موعد يُحدد لاحقا'
            dcell=('<a href="%s">%s</a>'%(ml,dtxt)) if ml in pfiles else dtxt
            s='<div class="mc%s" data-mu="m-%d.html"><small>%s</small>'%(' done' if mode!='up' else '',m['id'],dcell)
            a=team_link(m['team_a_id'],trid,m['an']); b=team_link(m['team_b_id'],trid,m['bn'])
            if mode=='done':
                s+='<div class="vs">%s <span class="sc">%d - %d</span> %s</div>'%(a,m['score_a'],m['score_b'],b)
                fin='انتهت' + (' (انسحاب)' if m['is_walkover'] else '')
            elif mode=='nosult':
                s+='<div class="vs">%s <span class="sc">\u2014</span> %s</div>'%(a,b)
                fin=''
            else:
                s+='<div class="vs">%s × %s</div>'%(a,b); fin=None
            tail=[]
            if fin: tail.append('<span class="fin">%s</span>'%fin)
            if m['match_time']: tail.append(artime(m['match_time']))
            if m['vn']: tail.append('📍 %s'%m['vn'])
            s+='<small>%s</small></div>'%' | '.join(tail)
            return s
        for m in played: parts.append(card(m,'done'))
        for m in nosult: parts.append(card(m,'nosult'))
        if up: parts.append('<h3>المباريات القادمة</h3>')
        for m in up: parts.append(card(m,'up'))
    if last_played:
        d=datetime.date.fromisoformat(last_played)
        parts.append('<p style="margin:4px 0"><small>آخر تحديث للبيانات (آخر نتيجة مسجلة): <b>%d/%d/%d</b></small></p>'%(d.day,d.month,d.year))
    parts.append('<p><a href="teams.html">← كل الفرق</a></p>')
    parts.append('</div>')
    content=''.join(parts)
    # --- SEO: title <=60 chars, description 140-155, numbers straight from this team's rows ---
    played_rows=[m for m in matches if m['score_a'] is not None]
    wins=sum(1 for m in played_rows if (m['team_a_id']==tid and m['score_a']>m['score_b']) or (m['team_b_id']==tid and m['score_b']>m['score_a']))
    losses=len(played_rows)-wins
    trn_short=sorted({(m['trn'] or '') for m in matches})[0] if matches else ''
    def _fit(nm, mid, suf=' | Egy Basketball', lim=60):
        base='%s %s'%(nm,mid)
        if len(base)+len(suf)<=lim: return base+suf
        if len(base)<=lim: return base
        return base[:lim]
    title=_fit(name, '2026/2027: النتائج والترتيب')
    last_txt=('آخر نتيجة مسجلة %d/%d/%d'%tuple(reversed([int(x) for x in last_played.split('-')]))) if last_played else 'لسه مفيش نتايج مسجلة'
    draws=len(played_rows)-wins-losses
    rec=('%d فوز و%d خسارة'%(wins,losses))+(' و%d تعادل'%draws if draws>0 else '')
    if LOCKED:
        _lk=sorted(LOCKED.items())[0][1]
        desc=('%s في %s موسم 2026/2027: %d مباراة، %d فوز و%d خسارة حسب جدول الاتحاد، %s. النتائج والترتيب على Egy Basketball.'
              %(name,_lk[3],_lk[0],_lk[1],_lk[2],last_txt))
    else:
        desc=('%s في %s موسم 2026/2027: %d ماتش مسجل، %s، %s. النتائج والمواعيد كاملة على Egy Basketball.'%(name, trn_short or 'البطولات المصرية', len(played_rows), rec, last_txt))
    if len(desc)<140: desc=desc.replace('كاملة على','كاملة ومحدّثة آليًا على')
    if len(desc)>155: desc=desc[:152].rsplit(' ',1)[0]+'.'
    METAD='<meta name="description" content="%s"/>'%desc.replace('"','&quot;')
    url='https://egybasketball.com/p/%s'%fn
    sh=TPL
    i0=sh.index(PB)+len(PB); i1=sh.index('<!--SHR-->')
    sh=sh[:i0]+content+'</div></div>\n'+sh[i1:]
    sh=sh.replace(OLD_URL,url).replace(urllib.parse.quote(OLD_URL,safe=''),urllib.parse.quote(url,safe=''))
    sh=re.sub(r'<title>[^<]*</title>',lambda m:'<title>%s</title>\n%s'%(title,METAD),sh,count=1)
    # og/twitter must carry the same title and description as the page
    for pat in (r'(property=[\"\']og:title[\"\'] content=[\"\'])[^\"\']*', r'(name=[\"\']twitter:title[\"\'] content=[\"\'])[^\"\']*'):
        sh=re.sub(pat, lambda m: m.group(1)+title, sh)
    for pat in (r'(property=[\"\']og:description[\"\'] content=[\"\'])[^\"\']*', r'(name=[\"\']twitter:description[\"\'] content=[\"\'])[^\"\']*'):
        sh=re.sub(pat, lambda m: m.group(1)+desc.replace('"','&quot;'), sh)
    sh=sh.replace(OLD_TITLE,'%s: نتائج ومباريات كرة السلة 2026/2027'%name)
    sh=sh.replace(urllib.parse.quote(OLD_TITLE),urllib.parse.quote('%s: نتائج ومباريات كرة السلة 2026/2027'%name))
    open(R+'/p/'+fn,'w',encoding='utf8').write(sh)
    return fn,len(matches)
import sys
out={}
ids=[int(x) for x in sys.argv[1:]] or [1,3,5,6,11,16,17,21,22,25,26]
for tid in ids:
    fn,n=build(tid); out[fn]=n; print(fn,n)
json.dump(out,open('/tmp/tm_pages.json','w'))
