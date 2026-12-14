# -*- coding: utf-8 -*-
"""Normalise Egyptian club/team names before matching a zone sheet to the DB.

Rules (owner-approved 14 Dec 2026): drop the «نادى/نادي» prefix, unify alef/hamza forms,
unify ي/ى and ة/ه, collapse spaces, drop tatweel and diacritics, and fold the common
abbreviations used by zone sheets (م ش / م.ش = مركز شباب).
Nothing here guesses a team: it only widens the exact-match net.
"""
import re

_ALEF = re.compile('[إأآا]')
_DROP = re.compile('[\u0640\u064B-\u0652]')

def norm(s):
    if s is None:
        return ''
    s = str(s)
    s = _DROP.sub('', s)
    s = s.replace('ى', 'ي').replace('ة', 'ه')
    s = _ALEF.sub('ا', s)
    s = re.sub(r'[.،,]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    # drop leading نادى / نادي
    s = re.sub(r'^(نادي|نادى)\s+', '', s)
    # abbreviations
    s = re.sub(r'^(م|م\.)\s*ش\s+', 'مركز شباب ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def keys(name):
    """All lookup keys worth trying for a sheet/DB name."""
    n = norm(name)
    out = {n}
    # singular/plural and common variants
    out.add(n.replace('مركز شباب', 'م ش'))
    out.add(n.replace('ال', '', 1) if n.startswith('ال') else 'ال' + n)
    return {k for k in out if k}
