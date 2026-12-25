#!/usr/bin/env python3
"""Flip LRM marks around score pairs (86 – 33) to RLM so the bigger/right team's
score sits on the right in RTL flow. Idempotent. Usage: rtl_score_fix.py ROOT PAGE [PAGE...]"""
import re, sys, os

PAT = re.compile('\u200e(\\d{1,3})\u200e\\s*([-\u2013\u2014])\\s*\u200e(\\d{1,3})\u200e')
REP = '\u200f\\1\u200f \\2 \u200f\\3\u200f'

def main():
    if len(sys.argv) < 3:
        print('usage: rtl_score_fix.py ROOT PAGE...'); return 2
    root = sys.argv[1]; changed = 0
    for rel in sys.argv[2:]:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            print('MISSING', rel); continue
        s = open(p, encoding='utf-8').read()
        n = len(PAT.findall(s))
        if not n:
            print('OK   ', rel, '0'); continue
        open(p, 'w', encoding='utf-8').write(PAT.sub(REP, s))
        changed += n
        print('FIXED', rel, n)
    print('total', changed)
    return 0

if __name__ == '__main__':
    sys.exit(main())
