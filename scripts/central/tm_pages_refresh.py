# -*- coding: utf-8 -*-
"""Refresh every team page that already exists (p/t-<slug>.html) from the database.

gen_tm_pages.py builds a team page given team ids; this wrapper finds every team that already has a
page and rebuilds it, so a page can never drift from the standings it links to. A team that fails is
logged and skipped - the rest of the build must keep going.

Usage: tm_pages_refresh.py ROOT
"""
import importlib.util
import os
import re
import sqlite3
import sys
import traceback

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
DB = '/tmp/central/multi_v3.db'


def main():
    spec = importlib.util.spec_from_file_location('gen_tm_pages', '/tmp/central/gen_tm_pages.py')
    # gen_tm_pages.py runs its own argv loop at import time; give it no ids so it builds nothing
    argv = sys.argv
    sys.argv = [argv[0]]
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sys.argv = argv

    c = sqlite3.connect(DB)
    ids = [r[0] for r in c.execute("select id, slug from teams where slug is not null and slug<>''")]
    ok, failed, skipped, redirects = 0, [], 0, 0
    for tid, slug in c.execute("select id, slug from teams where slug is not null and slug<>''"):
        page = '%s/p/t-%s.html' % (ROOT, slug)
        if not os.path.exists(page):
            skipped += 1
            continue
        # a duplicate-team redirect page (meta refresh to the canonical page) is left alone
        head = open(page, encoding='utf-8', errors='ignore').read(4000)
        if re.search(r"http-equiv=[\"']refresh", head, re.I):
            redirects += 1
            continue
        try:
            mod.build(tid)
            ok += 1
        except Exception:
            failed.append(tid)
            traceback.print_exc()
    print('tm_pages_refresh: rebuilt %d team pages (%d without a page, %d redirects kept, %d failed)' % (ok, skipped, redirects, len(failed)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
