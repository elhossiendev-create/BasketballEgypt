# -*- coding: utf-8 -*-
"""Create p/m-<id>.html for matches that have no page yet.

Why this exists: the only per-match page builder is seo_pages.py, which is disabled in daily.sh
(owner rule 07/12: it rewrites every page title into a stuffed one). A new match added to the DB
therefore got a card on the competition page and on matches.html pointing at a page that did not
exist. This runs the same builder, with its title logic unchanged, over the missing pages only.

Usage: match_pages_missing.py ROOT
"""
import io, os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
SRC = '/tmp/central/seo_pages.py'
src = io.open(SRC, encoding='utf8').read()
src = src[:src.index('# groups\n')]          # stop before the group-page loop (seo_groups_only.py owns g- pages)
anchor = "where m.match_date is not null and m.status in('scheduled','finished','postponed')\"\"\").fetchall()"
assert anchor in src, 'seo_pages.py query changed - update the anchor in match_pages_missing.py'
src = src.replace(anchor, anchor + "\nrows=[r for r in rows if not os.path.exists(ROOT+'/p/m-%d.html'%r[0])]\n"
                                "print('match pages missing:',len(rows))", 1)
g = {'__name__': '__main__', '__file__': SRC, 'ROOT': ROOT}
exec(compile(src, 'seo_pages_core', 'exec'), g)
