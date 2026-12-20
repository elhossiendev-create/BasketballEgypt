#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep the state word of every stage box honest, from the DB.

Owner rule (via Main, 19-20 Dec 2026): a stage reads «انتهت» only when every one of its matches is
finished, and «جارية» while any match is still to be played (scheduled or postponed) — a match later
today counts. Fixes both places the word appears on a page: the stage box
(<details class="pv-stg" id="stN">) and the path bar (<a class="pv-step" href="#stN">).

Usage: stage_state_fix.py [ROOT] PAGE [PAGE ...] [--dry]
"""
import io, os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
DONE_COL, LIVE_COL = '#2e7d32', '#E8590C'

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    root = '/tmp/gm'
    if args and args[0].startswith('/'):
        root = args.pop(0).rstrip('/')
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    def state_of(sid):
        tot = con.execute('select count(*) c from matches where stage_id=?', (sid,)).fetchone()['c']
        fin = con.execute("select count(*) c from matches where stage_id=? and status='finished'", (sid,)).fetchone()['c']
        pend = con.execute("select count(*) c from matches where stage_id=? and status in ('scheduled','postponed')", (sid,)).fetchone()['c']
        if not tot:
            return None
        if fin == tot:
            return 'انتهت', DONE_COL
        if pend or fin:
            return 'جارية', LIVE_COL
        return None

    for rel in args:
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            print('%s: missing' % rel)
            continue
        s = io.open(path, encoding='utf8').read()
        orig = s
        changes = 0

        def box(m):
            nonlocal changes
            sid = int(m.group(2))
            st = state_of(sid)
            if not st:
                return m.group(0)
            word, col = st
            rest = m.group(5)
            tail = rest[len(rest.split(' · ')[0]):] if ' · ' in rest else ''
            # the trailing «N مباراة» is the stage's match total: keep it equal to the DB count
            tot = con.execute('select count(*) c from matches where stage_id=?', (sid,)).fetchone()['c']
            wordn = 'مباراة واحدة' if tot == 1 else ('مباراتان' if tot == 2 else ('%d مباريات' % tot if tot <= 10 else '%d مباراة' % tot))
            tail = re.sub(r'\d+\s+(?:مباراة|مباريات|مباراتان)(\s*)$', wordn + r'\1', tail)
            new = word + tail
            if m.group(5) == new and m.group(3).lower() == col:
                return m.group(0)
            changes += 1
            return m.group(1) + col + m.group(4) + new + m.group(6)

        s = re.sub(r'(<details class="pv-stg" id="st(\d+)"><summary><span>[^<]*</span><small style="color:)(#[0-9a-fA-F]{6})(">)([^<]*)(</small>)', box, s)

        def step(m):
            nonlocal changes
            sid = int(m.group(2))
            st = state_of(sid)
            if not st:
                return m.group(0)
            word, col = st
            if m.group(7) == word and m.group(3).lower() == col and m.group(5).lower() == col:
                return m.group(0)
            changes += 1
            return m.group(1) + col + m.group(4) + col + m.group(6) + word + m.group(8)

        s = re.sub(r'(<a class="pv-step" href="#st(\d+)" style="border-color:)(#[0-9a-fA-F]{6})("><b>[^<]*</b><small>[^<]*</small><i style="color:)(#[0-9a-fA-F]{6})(">)([^<]*)(</i>)', step, s)

        if s != orig and not dry:
            io.open(path, 'w', encoding='utf8').write(s)
        print('%s: %d stage states%s' % (rel, changes, ' (dry)' if dry else ''))

if __name__ == '__main__':
    main()
