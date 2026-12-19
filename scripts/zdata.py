# -*- coding: utf-8 -*-
"""Data module for scripts/zone.py (zone fixture pages).

This file used to live in /tmp and was lost when the sandbox restarted, which made zone.py crash
mid-build. It now lives in the repo. The team map is generated from the database; the Sharqia
fixture blocks (SHQ) and the Port Said rows (PS) are hand-curated fixture lists that could not be
recovered, so they are empty here and zone.py refuses to rebuild the zone pages while they are
empty (it prints an ALERT instead of publishing empty pages).

Regenerate the team map: python3 scripts/central/gen_zhelpers.py --apply
"""
import sqlite3

TEAMS = {}
PST = {}
SA = frozenset()
SB = frozenset()
SF = frozenset()
SHQ = []   # Sharqia fixture blocks: {'k','ar','en','age','g','groups'} — must be re-authored
PS = []    # Port Said rows: (k, ar, en, age, g, rows) — must be re-authored


def _load_teams(db='/tmp/central/multi_v3.db'):
    """Arabic team name -> (page slug, English name) from the database and the team page links."""
    out = {}
    try:
        c = sqlite3.connect(db)
        for name_ar, name_en, slug in c.execute("""
                select t.name_ar, t.name_en, l.page_slug
                  from teams t left join team_page_link l on l.team_id = t.id and l.lang = 'ar'
                 group by t.id"""):
            if name_ar and slug:
                out[name_ar] = (slug.replace('p/', '').replace('.html', ''), name_en or name_ar)
    except Exception:
        return {}
    return out


TEAMS.update(_load_teams())
PST.update(TEAMS)
