#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Flip LRM marks around a score pair (86 – 33) to RLM, so in RTL flow the first
team's score sits on the right (next to the first team's name) and the second
team's on the left. Idempotent; only the pages you name are touched.

Usage: rtl_score_fix.py ROOT PAGE [PAGE...]
"""
import os, re, sys

LRM = chr(0x200E)
RLM = chr(0x200F)
SEP = r'(&ndash;|&mdash;|&#8211;|&#8212;|[-\u2013\u2014])'
PAT = re.compile(LRM + r'(\d{1,3})' + LRM + r'\s*' + SEP + r'\s*' + LRM + r'(\d{1,3})' + LRM)
REP = RLM + r'\1' + RLM + r' \2 ' + RLM + r'\3' + RLM


def main():
    if len(sys.argv) < 3:
        print('usage: rtl_score_fix.py ROOT PAGE...')
        return 2
    root = sys.argv[1]
    changed = 0
    for rel in sys.argv[2:]:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            print('MISSING', rel)
            continue
        s = open(p, encoding='utf-8').read()
        s2, n = PAT.subn(REP, s)
        if n:
            open(p, 'w', encoding='utf-8').write(s2)
            changed += n
            print('FIXED', rel, n)
        else:
            print('OK   ', rel, 0)
    print('total', changed)
    return 0


if __name__ == '__main__':
    sys.exit(main())
