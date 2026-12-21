# ONE shared match card (the agreed design): competition | date, teams (linked when a team page exists), time | venue (+ map link when the DB has one).
# The WhatsApp / Google Calendar / .ics buttons are added to every .mc card by the shared js/mx.js. Every generator must call card().
import html,datetime,os
sys_path_fix=None
try:
    import match_state as MS
except Exception:
    import sys as _s; _s.path.insert(0,'/tmp/central'); import match_state as MS
EN=(os.environ.get('MC_LANG')=='en')
T_EN={'موعد فقط':'Fixture only','':'TBA','':'Time TBA','قادمة':'Upcoming','بانتظار النتيجة':'Awaiting result','انتهت — النتيجة مش متاحة':'Final — result unavailable','مؤجلة':'Postponed','مباشرة':'Live','انتهت':'Final',' (انسحاب)':' (walkover)'}
def tr(x): return T_EN.get(x,x) if EN else x
_FO_MIDS=None
def _fo_mids():
    """Match ids in tournaments that carry no results (festivals, every age group under 13).
    Rule: docs/data-rules.md (owner decision 2026-12-11)."""
    global _FO_MIDS
    if _FO_MIDS is None:
        import sqlite3 as _s
        _c=_s.connect('/tmp/central/multi_v3.db')
        _FO_MIDS={r[0] for r in _c.execute("""select m.id from matches m join tournaments t on t.id=m.tournament_id
            join age_groups a on a.id=t.age_group_id where a.results_allowed=0 or t.name_ar like '%مهرجان%'""")}
        _c.close()
    return _FO_MIDS

E=html.escape
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MO={1:'يناير',2:'فبراير',3:'مارس',4:'أبريل',5:'مايو',6:'يونيو',7:'يوليو',8:'أغسطس',9:'سبتمبر',10:'أكتوبر',11:'نوفمبر',12:'ديسمبر'}
CSS='<style>.mc{border:1px solid #f2d9bf;border-radius:10px;padding:8px 10px;margin-bottom:8px;background:#FFF4E8;font-size:14px}.mc small{display:block;color:#555}.mc .vs{font-weight:800;color:#1B2A41;margin:2px 0}.mc .vs a{color:#1B2A41!important;text-decoration:underline dotted #E8590C;text-underline-offset:2px}.mc.done{background:#fff}.mc .sc{color:#E8590C}.mc .tb{display:inline-block;white-space:nowrap}.mc .tb .sv{color:#E8590C;margin-inline-start:6px}.mc .vsm{color:#1B2A41;margin:0 6px}.mc .fin{font-weight:700}.mc .pst{color:#B03A2E;font-weight:700}.mc .co{display:block;margin:1px 0 2px;font-size:12px;color:#555}.mc .co a{color:#E8590C!important;font-weight:700;text-decoration:underline!important;text-underline-offset:2px}@media(min-width:701px){.mc{display:inline-block;width:49%;vertical-align:top;margin-inline-end:1%}}</style>'
STG={}   # stage_id -> display label (display_ar override or name_ar)
TNM={}   # tournament_id -> name_ar
LABSID={}  # banner label -> stage id (for the stage hub link)
MULTI=set()  # tournament_ids with more than one stage that has matches
def load_stages(db_path='/tmp/central/multi_v3.db'):
    import sqlite3 as _s
    _c=_s.connect(db_path)
    for sid,tid,nm,disp in _c.execute("select id,tournament_id,name_ar,display_ar from stages"):
        STG[sid]=disp or nm
    for tid,nm in _c.execute("select id,name_ar from tournaments"):
        TNM[tid]=nm
    for tid,n in _c.execute("select s.tournament_id,count(distinct s.id) from stages s join matches m on m.stage_id=s.id group by s.tournament_id"):
        if n>1: MULTI.add(tid)
    for tid,sid in _c.execute('select distinct tournament_id,stage_id from matches where stage_id is not null'):
        LABSID.setdefault(label_for(tid,sid),sid)
def label_for(tid,sid):
    base=TNM.get(tid) or ''
    if tid in MULTI and sid in STG: return (base+' — '+STG[sid]) if base else STG[sid]
    return base or STG.get(sid,'')
COACH={}  # team_id -> (display name with كابتن first, coach page slug)
def load_coaches(db_path='/tmp/central/multi_v3.db'):
    import sqlite3 as _s
    _c=_s.connect(db_path)
    for cid,tid,role in _c.execute("select coach_id,team_id,role from coach_assignments where is_current=1 and team_id is not null and (role like 'مدرب%' or role='المدير الفني')"):
        r=_c.execute("select name,honorific,profile_slug from coaches where id=?",(cid,)).fetchone()
        if r and tid not in COACH:
            h=r[1] or 'كابتن'
            nm=r[0] if r[0].startswith(h) else h+' '+r[0]
            COACH[tid]=(('المدرب' if role=='مدرب' else role)+': '+nm,r[2])
VENMAP={}  # venue name_ar -> map_url (venue_places through venue_alias; falls back to venues.map_url)
def load_venue_maps(db_path='/tmp/central/multi_v3.db'):
    import sqlite3 as _s
    if VENMAP: return VENMAP
    _c=_s.connect(db_path)
    for name,url in _c.execute("""select v.name_ar, vp.map_url from venues v
        join venue_alias va on va.venue_id=v.id join venue_places vp on vp.id=va.place_id
        where coalesce(vp.map_url,'')<>''"""):
        VENMAP.setdefault((name or '').strip(),url)
    for name,url in _c.execute("select name_ar,map_url from venues where coalesce(map_url,'')<>''"):
        VENMAP.setdefault((name or '').strip(),url)
    return VENMAP
def longdate(ds):
    if not ds: return ''
    d=datetime.date.fromisoformat(ds)
    if EN: return d.strftime('%A %-d %B %Y')
    return '%s %d %s %d'%(WD[d.weekday()],d.day,MO[d.month],d.year)
def timetxt(tm):
    if not tm: return tr('')
    if EN:
        h,m=map(int,tm.split(':')[:2]); return '%d:%02d %s'%((h-1)%12+1,m,'PM' if h>=12 else 'AM')
    h,m=map(int,tm.split(':')[:2]); return '%d:%02d %s'%((h-1)%12+1,m,'م' if h>=12 else 'ص')
def team(name,page,pref):
    return '<a class="tl" href="%s%s">%s</a>'%(pref,page,E(name)) if page else '<span class="tl">%s</span>'%E(name)
_RM=None
def _rm():
    global _RM
    if _RM is None:
        import sqlite3 as _s
        _c=_s.connect('/tmp/central/multi_v3.db'); _RM={r[0] for r in _c.execute("select id from matches where result_missing=1 and status='scheduled' and score_a is null")}; _c.close()
    return _RM
import datetime as _dt
_DW = None
def _dw():
    """Declared wins: a finished match with no recorded score whose winner is known (owner-supplied).
    Returns {match_id: winner team name}."""
    global _DW
    if _DW is None:
        import sqlite3 as _s
        _c = _s.connect('/tmp/central/multi_v3.db')
        try:
            _DW = dict(_c.execute("select w.match_id, t.name_ar from match_declared_win w join teams t on t.id=w.winner_team_id"))
        except _s.OperationalError:
            _DW = {}
        _c.close()
    return _DW
def _today_iso():
    return _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=2))).date().isoformat()


def _no_stage(label):
    """Owner 20 Dec 2026: a match card carries the two teams, the date, the time and the venue —
    never the stage name (it belongs to the section heading above the group)."""
    if not label:
        return label
    out = label
    for lab in sorted({v for v in STG.values() if v}, key=len, reverse=True):
        for sep in (' | ', ' — ', ' - ', ' · '):
            out = out.replace(sep + lab, '').replace(lab + sep, '')
        if out.strip() == lab:
            out = ''
    return out

def card(label,ds,tm,a,pa,b,pb,venue=None,map_url=None,postponed=False,pref='p/',href=None,score=None,mid=None,comp_href=None,tids=None):
    if score is None and mid and mid in _rm(): score=(None,None,False)
    dwin=_dw().get(mid) if mid else None
    if not href and mid: href='%sm-%d.html'%(pref if pref=='p/' else '',mid)
    du=(' data-mu="m-%d.html"'%mid) if mid else ''
    lab=E(_no_stage(label))
    if comp_href: lab='<a href="%s">%s</a>'%(comp_href,lab)
    if ds:
        dl=longdate(ds)
        lab+=' | '+('<a href="%s">%s</a>'%(href,dl) if (href and comp_href) else dl)
    if href and not comp_href: lab='<a href="%s">%s</a>'%(href,lab)
    v=E(venue) if venue else ''
    if venue and not map_url:
        if not VENMAP: load_venue_maps()
        map_url=VENMAP.get(venue.strip())
    if venue and map_url: v+=' <a class="mp" href="%s" target="_blank" rel="noopener">الموقع على الخريطة</a>'%E(map_url,quote=True)
    t=('<span class="pst">مؤجلة</span> | ' if postponed else '')+timetxt(tm)
    co=''
    if tids:
        ca=COACH.get(tids[0]); cb=COACH.get(tids[1])
        def cot(x): return ('<a href="%s%s">%s</a>'%(pref,x[1],E(x[0]))) if x and x[1] else (E(x[0]) if x else '')
        parts=[p for p in (cot(ca),cot(cb)) if p]
        if parts: co='<small class="co">'+' | '.join(parts)+'</small>'
    if score is not None:
        sa,sb,wo=score
        if sa is None and dwin:
            vs='%s × %s'%(team(a,pa,pref),team(b,pb,pref))
            t='<span class="fin">انتهت</span> | <span class="pst">فوز %s بدون نتيجة مسجلة</span>'%E(dwin)
            return '<div class="mc done"%s><small>%s</small><div class="vs">%s</div>%s<small>%s</small></div>'%(du,lab,vs,co,t+((' | 📍 '+v) if v else ''))
        vs=('%s × %s'%(team(a,pa,pref),team(b,pb,pref))) if sa is None else '<span class="tb">%s<b class="sv">%s</b></span><span class="vsm">–</span><span class="tb">%s<b class="sv">%s</b></span>'%(team(a,pa,pref),sa,team(b,pb,pref),sb)
        t='<span class="fin">انتهت</span>'+(' <span class="pst">(انسحاب)</span>' if wo else '')+' | '+timetxt(tm if tm else None).replace('','')
        t=t.rstrip(' |')
        return '<div class="mc done"%s><small>%s</small><div class="vs">%s</div>%s<small>%s</small></div>'%(du,lab,vs,co,t+((' | 📍 '+v) if v else ''))
    return '<div class="mc"%s><small>%s</small><div class="vs">%s × %s</div>%s<small>%s</small></div>'%(du,lab,team(a,pa,pref),team(b,pb,pref),co,t+((' | 📍 '+v) if v else ''))

# Kooora-style row (phase 1, preview): whole row links to the match page (stretched link .mrl),
# teams plain text, center time/score + status chip, venue line stays for mx.js (wa/cp buttons).
# Filter/share text reads the competition label from data-cat (flt.html / mx.js fallback to <small>).
def row(label,ds,tm,a,b,venue=None,postponed=False,pref='p/',score=None,mid=None,live=False,attrs=None,mu=None,pa=None,pb=None,rd=None):
    at=''.join(' data-%s="%s"'%(k,E(str(v),quote=True)) for k,v in (attrs or {}).items() if v)
    du=(' data-mu="m-%d.html"'%mid) if mid else ''
    dc=' data-cat="%s"'%E(label,quote=True)
    rl=('<a class="mrl" href="%sm-%d.html" aria-label="%s × %s"></a>'%(pref,mid,E(a),E(b))) if mid else ''
    sm0='<small>%s</small>'%longdate(ds)
    if rd: sm0='<span class="mrd">%s</span>'%tr(rd)+sm0
    v=E(venue) if venue else ''
    if venue and mu: v='<a href="%s" target="_blank" rel="noopener" style="position:relative;z-index:2">%s - الموقع على الخريطة</a>'%(E(mu,quote=True),v)
    tt=timetxt(tm)
    def _tl(nm,pg): return ('<a class="tl" title="%s" href="%s%s" style="position:relative;z-index:2">%s</a>'%(E(nm,quote=True),pref,pg,E(nm))) if pg else ('<span class="tl" title="%s">%s</span>'%(E(nm,quote=True),E(nm)))
    TA=_tl(a,pa)
    TB=_tl(b,pb)
    if score is not None:
        sa,sb,wo=score
        if sa is not None and sa!=sb:
            TA,TB=MS.mark(TA,sa>sb),MS.mark(TB,sb>sa)
        if sa is None:
            midc='<span class="mrs fin">%s</span>'%tr('انتهت')
            if dwin: midc+='<span class="mrs">%s</span>'%tr('فوز %s بدون نتيجة مسجلة'%dwin)
        else:
            midc='<span class="sc">%s - %s</span><span class="mrs fin">%s%s</span>'%(sa,sb,tr('انتهت'),tr(' (انسحاب)') if wo else '')
        return '<div class="mc mcr done"%s%s%s>%s%s<div class="vs mvr">%s<span class="mrm">%s</span>%s</div><small>%s</small></div>'%(du,dc,at,rl,sm0,TA,midc,TB,((tt+' | ') if tm else '')+(('📍 '+v) if v else ''))
    _fo = mid is not None and mid in _fo_mids()
    chip='<span class="mrs live">%s</span>'%tr('مباشرة') if live else ('<span class="mrs p">%s</span>'%tr('ملغاة' if postponed=='x' else 'مؤجلة') if postponed else ('<span class="mrs fo">%s</span>'%tr('موعد فقط') if _fo else ('' if (ds and ds < _today_iso()) else '<span class="mrs">%s</span>'%tr('قادمة'))))
    return '<div class="mc mcr"%s%s%s>%s%s<div class="vs mvr">%s<span class="mrm">%s%s</span>%s</div><small>%s</small></div>'%(du,dc,at,rl,sm0,TA,tt,chip,TB,tt+((' | 📍 '+v) if v else ''))
ROWCSS='.ms .mrd{display:inline-block;background:#E8590C;color:#fff!important;border-radius:7px;padding:0 7px;font-size:11px;font-weight:800;margin:0 0 3px;line-height:1.7}.ms .mcr{position:relative;cursor:pointer;padding:4px 9px;margin-bottom:6px}.ms .mcr small{line-height:1.25}.ms .mcr .mx{margin-top:3px}.ms .mrl{position:absolute;inset:0;z-index:1;border-radius:10px}.ms .mcr:hover{border-color:#E8590C;box-shadow:0 1px 4px rgba(232,89,12,.18)}.ms .mcr .mx{position:relative;z-index:2}.ms .mvr{display:flex;align-items:center;gap:6px;margin:0;font-size:13px}.ms .mvr .tl{flex:1 1 0;min-width:0;overflow-wrap:break-word;word-break:keep-all;line-height:1.3}.ms .mvr .tl:last-child{text-align:left}.ms .mvr a.tl{color:#1B2A41;text-decoration:underline dotted #E8590C;text-underline-offset:2px}.ms .mrm{flex:0 0 auto;text-align:center;font-weight:800;color:#1B2A41}.ms .mrs{display:block;font-size:11px;font-weight:700;color:#777;margin-top:0}.ms .mrs.fin{color:#1B2A41}.ms .mrs.p{color:#C24608}.ms .mrs.fo{color:#8a6d3b}.ms .mrs.live{display:inline-block;background:#C22F2F;color:#fff;border-radius:8px;padding:0 7px}.ms .mc[data-hl="1"]{background:#FFF3C4!important;border-color:#E8C34A!important}.ms .mgh{font-size:13px;color:#1B2A41;margin:8px 0 4px;padding:3px 8px;background:#FFE3CC;border-radius:8px;border-inline-start:4px solid #E8590C}@media(min-width:701px){.ms .mcr{display:block;width:auto;margin-inline-end:0}}'

def banner_link(label,pref='',root='/tmp/gm'):
    """Banner text, linked to the stage hub page when it exists."""
    import html as _h,os as _o
    t=_h.escape(label)
    sid=LABSID.get(label)
    if sid and _o.path.exists('%s/p/st-%d.html'%(root,sid)): return '<a href="%sst-%d.html" style="color:inherit;text-decoration:underline dotted">%s</a>'%(pref,sid,t)
    return t
