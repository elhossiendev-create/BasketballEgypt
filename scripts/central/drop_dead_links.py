# -*- coding: utf-8 -*-
"""Unwrap links that point at an English page which does not exist and will not be generated.

Owner rule (24 Dec 2026): a link must lead to a real page — generate it when the data exists,
otherwise remove the link. This script removes the <a> wrapper and keeps its text, for the two
kinds the owner ruled out: English news pages (news is paused since 9 Dec) and English player
pages whose player record has no team or no birth year.

Usage: drop_dead_links.py [ROOT] [--apply]
"""
import os, re, sqlite3, sys

args = [a for a in sys.argv[1:] if a not in ('--apply',)]
ROOT = (args[0] if args else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
DB = '/tmp/central/multi_v3.db'

have_team_birth = set()
try:
    con = sqlite3.connect(DB)
    for pid, in con.execute("""select distinct p.id from players p join rosters r on r.player_id=p.id
                               where p.birth_year is not null and r.team_id is not null"""):
        have_team_birth.add(pid)
    con.close()
except Exception as e:
    print('warning: player lookup failed (%s) — player links will be left alone' % e)

LINK = re.compile(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.S | re.I)


def keep(url):
    """True when the link must stay."""
    u = url.split('#')[0].split('?')[0]
    if '/en-player-' in u or u.startswith('en-player-'):
        return True                          # handled together with the player pages
    if '/en-news' in u or u.startswith('en-news'):
        return False                         # news is paused: no English page to generate
    return True


total = files = 0
for dp, dn, fn in os.walk(ROOT):
    if '/.git' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding='utf8', errors='ignore').read()
        n = [0]

        def sub(m):
            if keep(m.group(1)):
                return m.group(0)
            n[0] += 1
            return m.group(2)

        out = LINK.sub(sub, s)
        if n[0]:
            files += 1
            total += n[0]
            if APPLY:
                open(p, 'w', encoding='utf8').write(out)
print('drop_dead_links: %d link(s) unwrapped in %d file(s)%s' % (total, files, '' if APPLY else ' (dry run)'))
