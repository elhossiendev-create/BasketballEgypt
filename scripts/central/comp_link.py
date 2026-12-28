# Central competition-page resolver: tournament_id -> public page filename, None when no page exists.
# Rules mirror gen_team_pages.py CFG; the file must exist under ROOT/p to be returned (never invent a link).
import os,sqlite3
_C={}
def _cfg(region,code,mx):
    if region==2: return 'c-%s.html'%code
    if region==3: return 's-alexandria-u%d.html'%mx
    if region==4: return ('matches-gz-%s.html'%code) if mx<=13 else 'z-gz-%s.html'%code
    if region==5: return 'z-bhr-%s.html'%code
    if region==6: return 'z-shq-%s.html'%code
    if region==7: return 'z-ps-%s.html'%code
    if region==9: return 'z-gh-%s.html'%code
    if region==11: return 'z-asy-%s.html'%code
    if region==12: return 'z-qlr-%s.html'%code
    if region==14: return 'z-dk-%s.html'%code
    return None
# National competitions (region 8) have no standalone page: link to the verified section anchors
# in results.html / standings.html (anchors confirmed present 2026-11-30).
PAGE_OVR={139:'c-cup-women.html',110:'s-alexandria-first-men.html',111:'s-alexandria-first-women.html',109:'z-ebf-first-b-men-g2.html',102:'z-suez-ismailia.html',103:'z-suez-ismailia.html',104:'z-suez-ismailia.html',105:'z-suez-ismailia.html',106:'z-suez-ismailia.html',107:'z-suez-ismailia.html',82:'z-ebf-cup-u14-girls.html',83:'z-ebf-cup-u14-boys.html',84:'z-ebf-cup-u18-girls.html',85:'z-ebf-cup-u20-girls.html',86:'z-ebf-cup-u20-boys.html',87:'z-ebf-murtabit-r8.html',88:'z-ebf-murtabit-r8.html',81:'z-uni-women-a.html',77:'z-asy-first-b-men.html',56:'super-men.html',57:'z-gz-nokhba-u18-boys.html',117:'c-u8-u9.html'}
NATIONAL={51:'results.html#d-first-men',52:'results.html#d-premier-b-women',53:'results.html#d-murtabit-men',54:'standings.html#d-premier'}
def get(root,tournament_id):
    key=(root,tournament_id)
    if key in _C: return _C[key]
    c=sqlite3.connect('/tmp/central/multi_v3.db')
    r=c.execute("select t.region_id,a.code,a.max_age from tournaments t join age_groups a on a.id=t.age_group_id where t.id=?",(tournament_id,)).fetchone()
    c.close()
    fn=None
    if r:
        if tournament_id in PAGE_OVR:
            f=PAGE_OVR[tournament_id]
            if os.path.exists(root+'/p/'+f): fn=f
        elif tournament_id in NATIONAL:
            f=NATIONAL[tournament_id]
            base,anchor=f.split('#')
            hp=root+'/p/'+base
            if os.path.exists(hp) and ('id="%s"'%anchor) in open(hp,encoding='utf8').read(): fn=f
        else:
            f=_cfg(*r)
            if f and os.path.exists(root+'/p/'+f): fn=f
    _C[key]=fn
    return fn
