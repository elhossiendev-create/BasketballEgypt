#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Record one match result from an official source and rebuild every page that shows it.

Owner rules baked in: a wrong-side score is the worst error, so the caller passes the score for
team_a and team_b of the DB row (not the poster's left/right); a finished row is never silently
overwritten; nothing is invented (only the score the source prints).

Usage: record_result.py MATCH_ID SCORE_A SCORE_B [--note TEXT] [--force] [--no-build]
"""
import subprocess
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
ROOT = '/tmp/gm'
CENTRAL = '/tmp/central'

args = [a for a in sys.argv[1:]]
mid = int(args[0]); sa = int(args[1]); sb = int(args[2])
note = None
if '--note' in args:
    note = args[args.index('--note') + 1]
force = '--force' in args
build = '--no-build' not in args

c = sqlite3.connect(DB)
row = c.execute("select ta.name_ar, tb.name_ar, score_a, score_b, status, stage_id from matches m "
                "join teams ta on ta.id=m.team_a_id join teams tb on tb.id=m.team_b_id where m.id=?", (mid,)).fetchone()
if not row:
    sys.exit('no match %d' % mid)
a, b, oa, ob, st, sid = row
if st == 'finished' and (oa, ob) != (sa, sb) and not force:
    sys.exit('m-%d already finished %s-%s (new %s-%s) - pass --force to change' % (mid, oa, ob, sa, sb))
if sa == sb:
    sys.exit('a draw (%d-%d) needs the owner/regulations decision - not written' % (sa, sb))
c.execute("update matches set score_a=?, score_b=?, status='finished', result_missing=0, version=version+1, "
          "notes=coalesce(notes,'')||? where id=?",
          (sa, sb, (' | نتيجة مؤكدة: %s %d – %d %s' % (a, sa, sb, b)) if note is None else ' | ' + note, mid))
c.commit()
print('recorded m-%d: %s %d - %d %s' % (mid, a, sa, sb, b))
if not build:
    sys.exit(0)
subprocess.run([sys.executable, CENTRAL + '/mk_match_pages_only.py', ROOT, str(mid)], check=False)
subprocess.run([sys.executable, CENTRAL + '/stage_hub.py', ROOT, str(sid)], check=False)
subprocess.run([sys.executable, CENTRAL + '/stage_card_rescore.py', ROOT], check=False)
subprocess.run(['bash', CENTRAL + '/after_result.sh', ROOT], check=False)
