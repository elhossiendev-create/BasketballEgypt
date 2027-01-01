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
_pol = ("import importlib.util as _iu0, os as _os0\n"
        "_c=[_os0.environ.get('S','')+'/central/match_page_policy.py','/tmp/gm/scripts/central/match_page_policy.py','/tmp/central/match_page_policy.py']\n"
        "_mp0=next((p for p in _c if p and _os0.path.exists(p)), _c[-1])\n"
        "_sp0=_iu0.spec_from_file_location('mpp0',_mp0); _m0=_iu0.module_from_spec(_sp0); _sp0.loader.exec_module(_m0)\n"
        "if not _m0.generation_enabled():\n"
        "    print('match pages: generation OFF by owner decision (1 Jan 2027) - nothing created'); rows=[]\n")
src = src.replace(anchor, anchor + "\n" + _pol +
                                "rows=[r for r in rows if not os.path.exists(ROOT+'/p/m-%d.html'%r[0])]\n"
                                "import importlib.util as _iu\n"
                                "_c2=[(os.environ.get('S','') or '')+'/central/match_page_policy.py','/tmp/gm/scripts/central/match_page_policy.py','/tmp/central/match_page_policy.py']\n"
                                "_mp=next((p for p in _c2 if p and os.path.exists(p)), _c2[-1])\n"
                                "_sp=_iu.spec_from_file_location('mpp',_mp); _mpp=_iu.module_from_spec(_sp); _sp.loader.exec_module(_mpp)\n"
                                "rows=[r for r in rows if _mpp.important(r[23], r[14], r[18], r[0]) and (r[1] or '')>='2026-08-01']\n"
                                "print('match pages missing (policy):',len(rows))", 1)
g = {'__name__': '__main__', '__file__': SRC, 'ROOT': ROOT}
exec(compile(src, 'seo_pages_core', 'exec'), g)
