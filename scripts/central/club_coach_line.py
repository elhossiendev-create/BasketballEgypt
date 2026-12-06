# Club pages: show "المدرب: <name>" (linked, smaller font) next to each team in the club's team list.
# Coach = current coach_assignment (مدرب/المدير الفني). No coach in DB -> no line. Idempotent. Usage: club_coach_line.py ROOT
import os,re,sys,html,sqlite3
ROOT=sys.argv[1] if len(sys.argv)>1 else '/tmp/gm'
E=html.escape
db=sqlite3.connect('/tmp/central/multi_v3.db')
slug2t={}
for tid,sl in db.execute("select team_id,page_slug from team_page_link where lang='ar' and page_slug is not null and page_slug!=''"):
    slug2t.setdefault(sl,tid)
for trn,tid,sl in db.execute("select tournament_id,team_id,page_slug from fixtures_team_link"):
    slug2t.setdefault(sl,tid)
CO={}
for cid,tid,role in db.execute("select coach_id,team_id,role from coach_assignments where is_current=1 and team_id is not null and (role like 'مدرب%' or role='المدير الفني')"):
    r=db.execute("select name,honorific,profile_slug from coaches where id=?",(cid,)).fetchone()
    if r and r[2] and tid not in CO:
        h=r[1] or 'كابتن'; nm=r[0] if r[0].startswith(h) else h+' '+r[0]
        CO[tid]=(('المدرب' if role=='مدرب' else role)+': '+nm,r[2])
MARK='class="cch"'
n_files=n_ins=0
pat=re.compile(r'(<li class="tmr" data-h="([^"]+)"[^>]*><details class="tm"><summary>)(.*?)(</summary>)',re.S)
for fn in os.listdir(ROOT+'/p'):
    if not fn.startswith('club-') or not fn.endswith('.html'): continue
    p=ROOT+'/p/'+fn; s=open(p,encoding='utf8').read(); ch=False
    def repl(m):
        global n_ins,ch
        head,slug,body,tail=m.groups()
        body=re.sub(r'\s*<small class="cch".*?</small>','',body,flags=re.S)  # idempotent refresh
        tid=slug2t.get(slug)
        if not tid and os.path.exists(ROOT+'/p/'+slug):
            _t=open(ROOT+'/p/'+slug,encoding='utf8').read()
            _m=re.search(r'<h1 class="pt">([^<]*)</h1>',_t)
            if _m:
                _n=_m.group(1).strip()
                _n2=_n.replace(' (',' ').replace(')','').strip()
                _r=db.execute("select id from teams where name_ar in (?,?)",(_n,_n2)).fetchone()
                if not _r:
                    _r=db.execute("select t.id from teams t join clubs c on c.id=t.club_id where c.name_ar=? or t.name_ar=? order by t.id limit 1",(_n,_n)).fetchone()
                tid=_r[0] if _r else None
        co=CO.get(tid) if tid else None
        if co:
            body+=' <small class="cch" style="font-weight:400;font-size:12px;color:#555">— <a href="%s" style="color:#E8590C;font-weight:700;text-decoration:underline">%s</a></small>'%(co[1],E(co[0]))
            n_ins+=1; ch=True
        return head+body+tail
    s2=pat.sub(repl,s)
    if s2!=s: open(p,'w',encoding='utf8').write(s2); n_files+=1
print('club pages coach lines:',n_ins,'in',n_files,'files')
