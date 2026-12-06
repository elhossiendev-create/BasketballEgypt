# Central team-name link resolver (DB/generator driven): (tournament_id, team_id) -> team page slug, else the legacy team_page_link slug, else None.
# Reads the per-region slugmaps that gen_team_pages.py writes every daily run, so new teams/pages get links automatically.
import glob,json,os,sqlite3
_M=None;_L=None;_F={}
def _load():
    global _M,_L,_F
    if _M is not None: return
    _M={}
    for f in glob.glob('/tmp/central/slugmap_*.json'):
        try:
            for pg,(t,tm) in json.load(open(f)).items(): _M.setdefault((t,tm),pg)
        except Exception: pass
    _L={}
    _F={}
    c=sqlite3.connect('/tmp/central/multi_v3.db', timeout=30)
    for tid,sl in c.execute("select team_id,page_slug from team_page_link where lang='ar' order by rowid"):
        if sl and tid not in _L: _L[tid]=sl
    try:
        for t,tm,sl in c.execute('select tournament_id,team_id,page_slug from fixtures_team_link'): _F[(t,tm)]=sl
    except Exception: pass
    c.close()
def _sib(tid,team):
    # same team + same age group + same region in a sibling tournament (e.g. elite stage) -> that team page
    c=sqlite3.connect('/tmp/central/multi_v3.db', timeout=30)
    r=c.execute("select t2.id from tournaments t1 join tournaments t2 on t2.age_group_id=t1.age_group_id and t2.region_id=t1.region_id and t2.id<>t1.id where t1.id=?",(tid,)).fetchall()
    c.close()
    for (o,) in r:
        if (o,team) in _M: return _M[(o,team)]
    return None
def get(root,tournament_id,team_id,fallback=None):
    _load()
    if team_id is None: return fallback
    sib=None
    if tournament_id is not None and (tournament_id,team_id) not in _M:
        sib=_sib(tournament_id,team_id)
    for sl in (_M.get((tournament_id,team_id)),_F.get((tournament_id,team_id)),sib,fallback,_L.get(team_id) if tournament_id is None else None):
        if sl and os.path.exists(root+'/p/'+sl): return sl
    return None
