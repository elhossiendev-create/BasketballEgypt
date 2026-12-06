# -*- coding: utf-8 -*-
"""Sync the local DB with the published match pages.

Every published match page p/m-<id>.html carries the full fixture in its <title>:
  "<teamA> <a> - <b> <teamB> — <tournament> — <stage> | <d> <month> <year>"
(or "teamA x teamB" style for scheduled fixtures). This script inserts any match
page whose id is missing from the DB, resolving teams/tournament/stage by name.
It never overwrites an existing row and never guesses an unresolved name.

Usage: sync_from_pages.py ROOT [--apply]
"""
import re, sys, os, glob, sqlite3, datetime

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'

MONTHS = {'يناير':1,'فبراير':2,'مارس':3,'أبريل':4,'ابريل':4,'مايو':5,'يونيو':6,'يوليو':7,
          'أغسطس':8,'اغسطس':8,'سبتمبر':9,'أكتوبر':10,'اكتوبر':10,'نوفمبر':11,'ديسمبر':12}

TITLE_FIN = re.compile(r'^(?P<a>.+?)\s+(?P<sa>\d+)\s*-\s*(?P<sb>\d+)\s+(?P<b>.+?)\s+—\s+(?P<tour>.+?)\s+—\s+(?P<stage>.+?)\s*\|\s*(?P<d>\d{1,2})\s+(?P<mon>\S+)\s+(?P<y>\d{4})$')
TITLE_SCH = re.compile(r'^(?P<a>.+?)\s+[×x]\s+(?P<b>.+?)\s+—\s+(?P<tour>.+?)\s+—\s+(?P<stage>.+?)\s*\|\s*(?P<d>\d{1,2})\s+(?P<mon>\S+)\s+(?P<y>\d{4})$')

c = sqlite3.connect(DB)
teams = {r[1]: r[0] for r in c.execute('select id,name_ar from teams')}
tours = {r[1]: r[0] for r in c.execute('select id,name_ar from tournaments')}
stages = {(r[0], r[1]): r[2] for r in c.execute('select tournament_id,name_ar,id from stages')}
have = {r[0] for r in c.execute('select id from matches')}

files = sorted(glob.glob(ROOT + '/p/m-*.html'))
added = sched = 0
unresolved = {'team': [], 'tour': [], 'date': []}
new_stages = []

def stage_id(tid, name):
    key = (tid, name)
    if key in stages:
        return stages[key]
    nxt = c.execute('select coalesce(max(ordinal),0)+1 from stages where tournament_id=?', (tid,)).fetchone()[0]
    c.execute("insert into stages(tournament_id,name_ar,ordinal,has_standings,stage_type) values(?,?,?,1,'league')", (tid, name, nxt))
    sid = c.execute('select last_insert_rowid()').fetchone()[0]
    stages[key] = sid
    new_stages.append((tid, name, sid))
    return sid

for f in files:
    mid = int(os.path.basename(f)[2:-5])
    if mid in have:
        continue
    try:
        s = open(f, encoding='utf8').read(6000)
    except Exception:
        continue
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    if not m:
        continue
    t = re.sub(r'\s+', ' ', m.group(1)).strip()
    fin = TITLE_FIN.match(t)
    sch = None if fin else TITLE_SCH.match(t)
    g = fin or sch
    if not g:
        continue
    mon = MONTHS.get(g.group('mon'))
    if not mon:
        unresolved['date'].append((mid, g.group('mon')))
        continue
    try:
        date = datetime.date(int(g.group('y')), mon, int(g.group('d'))).isoformat()
    except Exception:
        unresolved['date'].append((mid, t[:60]))
        continue
    def norm(x):
        x = re.sub(r'\s*-\s*بطل المباراة\s*:.*$', '', x)
        x = re.sub(r'\s*\(انسحاب\)\s*$', '', x)
        return x.strip()
    def resolve(x):
        x = norm(x)
        for cand in (x, x.replace(' ب', ' (ب)'), x + ' (أ)'):
            if cand in teams:
                return teams[cand]
        return None
    a, b = g.group('a').strip(), g.group('b').strip()
    ta, tb = resolve(a), resolve(b)
    if ta is None or tb is None:
        unresolved['team'].append((mid, norm(a), norm(b)))
        continue
    tour = g.group('tour').strip()
    if tour not in tours:
        unresolved['tour'].append((mid, tour))
        continue
    tid = tours[tour]
    sid = stage_id(tid, g.group('stage').strip())
    if fin:
        c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,score_a,score_b,
                     status,is_walkover,result_missing,version,notes)
                     values(?,?,?,NULL,?,?,?,?,?,'finished',0,0,1,'synced from published page')""",
                  (mid, tid, sid, date, ta, tb, int(g.group('sa')), int(g.group('sb'))))
        added += 1
    else:
        c.execute("""insert into matches(id,tournament_id,stage_id,group_id,match_date,team_a_id,team_b_id,score_a,score_b,
                     status,is_walkover,result_missing,version,notes)
                     values(?,?,?,NULL,?,?,?,NULL,NULL,'scheduled',0,1,1,'synced from published page')""",
                  (mid, tid, sid, date, ta, tb))
        sched += 1
    have.add(mid)

if APPLY:
    c.commit()
else:
    c.rollback()

print('scanned %d match pages | finished added %d | scheduled added %d | new stages %d | applied=%s'
      % (len(files), added, sched, len(new_stages), APPLY))
for k, v in unresolved.items():
    if v:
        print('unresolved %s: %d  %s' % (k, len(v), v[:5]))
for st in new_stages[:10]:
    print('  new stage', st)
