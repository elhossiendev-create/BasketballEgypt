#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Remove roster rows of merged (status='duplicate') players from the hand-built
«لاعبات الفرق الأربعة» tables on the stage pages, so a merged record stops being
printed twice. Never touches rows of active players, never deletes a DB record.

Usage: dedupe_roster_rows.py ROOT PAGE..."""
import os, re, sqlite3, sys

DB = '/tmp/central/multi_v3.db'
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm'
PAGES = sys.argv[2:]

def main():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    dups = list(c.execute("""select p.full_name_ar ar, p.full_name_en en, t.name_ar tar, t.name_en ten
        from rosters r join players p on p.id=r.player_id join teams t on t.id=r.team_id
        where r.status='duplicate'"""))
    if not dups:
        print('no duplicates'); return 0
    total = 0
    for rel in PAGES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('MISSING', rel); continue
        s = open(p, encoding='utf-8').read(); n0 = len(s)
        for d in dups:
            for nm in (d['ar'], d['en']):
                if not nm: continue
                tms = set()
                for tm in (d['tar'], d['ten']):
                    if not tm: continue
                    tms |= {tm, tm.rstrip('A').strip(), tm.replace(' أ', '').strip(), tm[:-1].strip() if tm.endswith('A') else tm}
                for tm in tms:
                    if not tm: continue
                    pat = re.compile(r'<tr><td>[^<]*</td><td class="n">' + re.escape(nm) +
                                     r'</td><td>' + re.escape(tm) + r'</td></tr>')
                    s, k = pat.subn('', s)
                    total += k
        if len(s) != n0:
            open(p, 'w', encoding='utf-8').write(s)
            print('CLEANED', rel)
        else:
            print('OK     ', rel)
    print('rows removed', total)
    return 0

if __name__ == '__main__':
    sys.exit(main())
