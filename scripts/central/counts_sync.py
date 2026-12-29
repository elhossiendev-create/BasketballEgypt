# -*- coding: utf-8 -*-
"""Keep the match/team counts printed in competition page descriptions in step with the DB.

The competition pages (p/c-*.html) carry «N مباراة، M فريقًا» in their meta description, og and twitter
tags, written once when the page was generated. Any later match addition makes that number stale, so
this script recomputes both numbers from the database and rewrites them with the Arabic plural the
number needs (1 / 2 / 3-10 / 11+). It touches only those three tags; page bodies are left alone.
Pages whose competition name is not found in the DB are reported and skipped. Idempotent.

Usage: counts_sync.py [ROOT] [--dry]
"""
import glob
import html
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/gm').rstrip('/')
DRY = '--dry' in sys.argv
db = sqlite3.connect('/tmp/central/multi_v3.db')
db.row_factory = sqlite3.Row


def plural_matches(n):
    if n == 1:
        return 'مباراة واحدة'
    if n == 2:
        return 'مباراتان'
    if 3 <= n <= 10:
        return '%d مباريات' % n
    return '%d مباراة' % n


def plural_teams(n):
    if n == 1:
        return 'فريق واحد'
    if n == 2:
        return 'فريقان'
    if 3 <= n <= 10:
        return '%d فرق' % n
    return '%d فريقًا' % n


stats = {}
for t in db.execute('select id, name_ar from tournaments'):
    m = db.execute('select count(*) from matches where tournament_id=?', (t['id'],)).fetchone()[0]
    teams = set()
    for r in db.execute('select team_a_id, team_b_id from matches where tournament_id=?', (t['id'],)):
        teams.add(r[0])
        teams.add(r[1])
    for r in db.execute('select team_id from standings st join groups g on g.id=st.group_id '
                        'join stages s on s.id=g.stage_id where s.tournament_id=?', (t['id'],)):
        teams.add(r[0])
    stats[t['name_ar'].strip()] = (m, len(teams))

TAG = [r'(<meta[^>]*name="description" content=")([^"]*)(")',
       r'(<meta[^>]*property="og:description" content=")([^"]*)(")',
       r'(<meta[^>]*name="twitter:description" content=")([^"]*)(")']
PAT = re.compile(r'(\d+ مبار(?:اة|يات)|مباراتان|مباراة واحدة)\s*،\s*(\d+ فريق(?:ًا|ا)?|\d+ فرق|فريقان|فريق واحد)')

changed = skipped = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'p', 'c-*.html'))):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'name="description" content="([^"]*)"', s)
    if not m:
        continue
    desc = m.group(1)
    name = desc.split(' 2026/2027 على Egy Basketball')[0].strip()
    if name not in stats:
        print('SKIP (no tournament named):', os.path.basename(f), '|', name[:60])
        skipped += 1
        continue
    nm, nt = stats[name]
    good = '%s، %s' % (plural_matches(nm), plural_teams(nt))
    if not PAT.search(desc):
        print('SKIP (no count phrase):', os.path.basename(f))
        skipped += 1
        continue
    if PAT.search(desc).group(0) == good:
        continue
    for pat in TAG:
        def fix(mm, good=good):
            body = mm.group(2)
            if not PAT.search(body):
                return mm.group(0)
            return mm.group(1) + html.escape(PAT.sub(good, html.unescape(body)), quote=True) + mm.group(3)
        s = re.sub(pat, fix, s)
    changed += 1
    print('%-34s %s -> %s' % (os.path.basename(f), PAT.search(desc).group(0), good))
    if not DRY:
        open(f, 'w', encoding='utf-8').write(s)
print('competition pages changed: %d | skipped: %d%s' % (changed, skipped, ' (dry)' if DRY else ''))
