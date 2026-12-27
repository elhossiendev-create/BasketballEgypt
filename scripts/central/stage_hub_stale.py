# -*- coding: utf-8 -*-
"""Rebuild the stage hub pages whose group page is newer than the stage page.

Why: stage_hub.py builds p/st-<id>.html by copying the body of its group pages (g-<id>.html).
sync_group_standings.py runs later in the nightly build and rewrites a group's table from the DB,
so a result or an official table entered after stage_hub.py ran left the stage page showing the
previous table for a whole day. This closes that gap: only the stages whose group page is newer are
rebuilt, so the nightly cost stays small.

Usage: stage_hub_stale.py ROOT [--dry]
"""
import os
import sqlite3
import subprocess
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
db = sqlite3.connect('file:/tmp/central/multi_v3.db?mode=ro', uri=True)

stages = [r[0] for r in db.execute('select distinct g.stage_id from groups g '
                                   'join matches m on m.group_id=g.id where g.stage_id is not null')]
stale = []
for sid in stages:
    st = '%s/p/st-%d.html' % (ROOT, sid)
    gfiles = ['%s/p/g-%d.html' % (ROOT, r[0]) for r in db.execute('select id from groups where stage_id=?', (sid,))]
    gfiles = [f for f in gfiles if os.path.exists(f)]
    if not gfiles:
        continue
    if not os.path.exists(st) or max(os.path.getmtime(f) for f in gfiles) > os.path.getmtime(st):
        stale.append(sid)

for sid in stale:
    if DRY:
        print('stale stage hub:', sid)
        continue
    r = subprocess.run(['python3', '/tmp/central/stage_hub.py', ROOT, str(sid)],
                       capture_output=True, text=True)
    out = (r.stdout or '').strip().splitlines()
    print('stage hub rebuilt: %d %s' % (sid, out[-1] if out else ('exit %d' % r.returncode)))
print('stage_hub_stale: %d stage(s) behind, %d rebuilt' % (len(stale), 0 if DRY else len(stale)))
