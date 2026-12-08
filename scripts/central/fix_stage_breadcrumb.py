# -*- coding: utf-8 -*-
"""Fix the BreadcrumbList JSON-LD on stage pages p/st-<id>.html.

Stage hubs inherit their head from a group page, and for stages without a group the
fallback shell carried another tournament's group name ("المجموعة 1: منطقة القاهرة
ناشئين تحت 14 سنة"), so the structured-data breadcrumb named the wrong competition.
This rewrites the third breadcrumb item to the page's own title. Idempotent.

Usage: fix_stage_breadcrumb.py [ROOT]
"""
import re, glob, json, sys, os

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PAT = re.compile(r'("position":3,"name":")[^"]*(")')


def fix_one(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'<title>([^<]*)</title>', s)
    if not m:
        return None
    name = m.group(1).strip()
    if not name or not PAT.search(s):
        return None
    esc = json.dumps(name, ensure_ascii=False)[1:-1]
    new = PAT.sub(lambda mm: mm.group(1) + esc + mm.group(2), s, count=1)
    if new == s:
        return None
    open(path, 'w', encoding='utf8').write(new)
    return name


changed = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'p', 'st-*.html'))):
    if fix_one(f):
        changed += 1
print('stage breadcrumbs fixed:', changed)
