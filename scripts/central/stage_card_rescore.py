#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Make a finished match show its score on the stage pages that carry its card.

Stage pages (p/st-<id>.html) are built once; a match that finished later keeps the fixture form
of its card there («A × B» with no numbers). The zone/competition pages are rebuilt from the DB
and already carry the scored card (team blocks with <b class="sv">), so this copies that exact
card over the stale one — same renderer, no invented markup.

Usage: stage_card_rescore.py ROOT [MATCH_ID ...]   (no ids = every match finished in the last 7 days)
"""
import glob
import os
import re
import sqlite3
import sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
IDS = [int(x) for x in sys.argv[2:]]
DB = '/tmp/central/multi_v3.db'


def block(s, start):
    k, depth = start, 0
    while k < len(s):
        nxt = s.find('<div', k + 1)
        end = s.find('</div>', k + 1)
        if end < 0:
            return None
        if 0 <= nxt < end:
            depth += 1
            k = nxt
        else:
            if depth == 0:
                return s[start:end + 6]
            depth -= 1
            k = end
    return None


def scored_card(mid):
    """the card as the DB-built pages render it (has <b class="sv">)"""
    tag = 'data-mu="m-%d.html"' % mid
    for f in sorted(glob.glob(ROOT + '/p/*.html')):
        if os.path.basename(f).startswith('st-'):
            continue
        s = open(f, encoding='utf-8', errors='ignore').read()
        i = s.find(tag)
        if i < 0:
            continue
        st = s.rfind('<div', 0, i)
        b = block(s, st)
        if b and 'class="sv"' in b:
            return b
    return None


def main():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    ids = IDS
    if not ids:
        ids = [r[0] for r in db.execute(
            "select id from matches where status='finished' and score_a is not null "
            "and match_date >= date('now','-7 day')")]
    pages = sorted(glob.glob(ROOT + '/p/st-*.html'))
    done = 0
    for mid in ids:
        r = db.execute("select id,status,score_a,score_b from matches where id=?", (mid,)).fetchone()
        if not r or r['status'] != 'finished' or r['score_a'] is None:
            print('skip m-%d: not a finished match with a score' % mid)
            continue
        card = scored_card(mid)
        if not card:
            print('skip m-%d: no scored card on any page to copy' % mid)
            continue
        tag = 'data-mu="m-%d.html"' % mid
        for p in pages:
            s = open(p, encoding='utf-8').read()
            i = s.find(tag)
            if i < 0:
                continue
            st = s.rfind('<div', 0, i)
            old = block(s, st)
            if not old or 'class="sv"' in old:
                continue
            s = s.replace(old, card, 1)
            open(p, 'w', encoding='utf-8').write(s)
            print('rescored m-%d on %s' % (mid, os.path.basename(p)))
            done += 1
    print('stage cards rescored:', done)


if __name__ == '__main__':
    main()
