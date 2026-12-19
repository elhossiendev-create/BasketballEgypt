# -*- coding: utf-8 -*-
"""Region/stage helper for scripts/hubx.py.

Like scripts/zdata.py this used to live in /tmp; it is now in the repo. REG (the region list with
its stage tables) was hand-curated and is not recoverable, so hubx.py refuses to rebuild its blocks
while REG is empty and prints an ALERT instead of writing half a page.

Usage from hubx.py: REG is a list of (region_key, name_ar, name_en, ..., ...) tuples; ages(region),
tables(region, age, lang) and lk(src, page, label) come from the same file.
"""
import os
import posixpath

R = '/tmp/gm/'
REG = []   # must be re-authored: (rk, rar, ren, ha, he)


def ages(rk):
    return []


def tables(rk, age, ar):
    return []


def lk(src, page, label):
    return '<a href="%s">%s</a>' % (posixpath.relpath(page, posixpath.dirname(src)), label)
