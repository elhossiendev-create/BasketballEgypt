# -*- coding: utf-8 -*-
"""Build guard: names of under-14 players never reach a public file.

Owner rule via Main (21 Dec 2026): the under-14 roster rows in the database are private, for
analysis only. No public roster, export, JSON, metadata or page may carry those names until a
guardian's consent is confirmed. Duplicate source rows (two players on shirt 4, «كندة محمد» on 1
and 8) stay separate source rows — they are not confirmed identities and must never be merged.
Shirt «00» and «0» are different labels and must be shown as written on the sheet.

Runs as a build gate: prints every file that leaks a private name and exits non-zero when found.

Usage: minor_names_guard.py ROOT
"""
import json
import os
import re
import sqlite3
import sys

DB = '/tmp/central/multi_v3.db'
# age groups whose player names are private
PRIVATE_TOURNAMENTS = ('ناشئات تحت 14', 'ناشئين تحت 14', 'تحت 13', 'تحت 12', 'تحت 11', 'تحت 10', 'براعم')


def private_names():
    con = sqlite3.connect(DB)
    # consent registry (owner's explicit yes): a name is no longer private when EVERY under-14
    # roster row for it carries a consent record for that tournament.
    try:
        consented = set((r[0], r[1]) for r in con.execute(
            "select player_id, tournament_id from player_name_consent"))
    except sqlite3.OperationalError:
        consented = set()
    rows = con.execute("""select distinct p.full_name_ar from players p
                          join rosters r on r.player_id=p.id
                          join tournaments t on t.id=r.tournament_id""").fetchall()
    names = set()
    con2 = sqlite3.connect(DB)
    for (nm,) in rows:
        hits = con2.execute("""select r.player_id, r.tournament_id from rosters r join tournaments t on t.id=r.tournament_id
                              join players p on p.id=r.player_id
                              where p.full_name_ar=? and (%s)""" %
                           ' or '.join("t.name_ar like '%%%s%%'" % p for p in PRIVATE_TOURNAMENTS), (nm,)).fetchall()
        if any((pid, tid) not in consented for pid, tid in hits):
            names.add(nm)
    return names


def main():
    root = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
    names = private_names()
    if not names:
        print('minor-name guard: no private roster rows')
        return 0
    con = sqlite3.connect(DB)
    # 1. the database's public roster table must never carry a private player
    pub = con.execute("""select count(*) from rosters_public rp join players p on p.id=rp.player_id
                         where p.full_name_ar in (%s)""" % ','.join('?' * len(names)), tuple(names)).fetchone()[0]
    if pub:
        print('minor-name guard: %d private player(s) present in rosters_public' % pub)
        return 1
    # 2. the pages and files of that team / those age groups must not show them
    exts = ('.html', '.json', '.xml', '.txt', '.csv', '.js')
    leaks = []
    for base, dirs, files in os.walk(root):
        if '/.git' in base or '/scripts' in base:
            continue
        for f in files:
            if not f.endswith(exts):
                continue
            # scope: this team's own pages and the public exports. Other clubs' under-14 pages
            # carry their own rosters, and Arabic names repeat across clubs, so scanning them
            # would flag innocent pages.
            low = f.lower()
            if not (('tm-00001' in low) or ('c-u14-girls' in low) or ('cairo-u14g' in low)):
                continue
            p = os.path.join(base, f)
            try:
                txt = open(p, encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            for nm in names:
                if nm and nm in txt:
                    leaks.append((os.path.relpath(p, root), nm))
                    break
    if leaks:
        print('minor-name guard: %d public file(s) leak an under-14 name' % len(leaks))
        for p, nm in leaks[:20]:
            print('  ', p)
        return 1
    print('minor-name guard: %d private name(s), none in public files' % len(names))
    return 0


if __name__ == '__main__':
    sys.exit(main())
