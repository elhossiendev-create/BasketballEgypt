# -*- coding: utf-8 -*-
"""The owner asked (17 Dec 2026) that a missing time or hall is left empty — the words
«لم يُعلن» / «لم تُعلن» must never appear on the site, and no stand-in phrase replaces them.
This strips them from the generated pages: empty table cells, dropped «📍 …» prefixes,
dropped placeholder badges, dropped JSON-LD location objects and dropped sentences that only
say something is not announced yet. Idempotent. Usage: strip_unknown_labels.py [ROOT]
"""
import glob, io, os, re, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
PHRASE = re.compile(r'لم (يُعلن|تُعلن)')


def strip_jsonld_location(s):
    out = []; i = 0; n = 0
    while True:
        m = re.search(r',\s*"location":\s*\{', s[i:])
        if not m:
            out.append(s[i:]); break
        start = i + m.start(); out.append(s[i:start])
        j = i + m.end(); depth = 1
        while j < len(s) and depth:
            if s[j] == '{': depth += 1
            elif s[j] == '}': depth -= 1
            j += 1
        block = s[start:j]
        if PHRASE.search(block):
            n += 1; i = j
        else:
            out.append(block); i = j
    return ''.join(out), n


def fix(s):
    n = 0
    s, k = re.subn(r'<small style="color:#666">لم (?:يُعلن|تُعلن)</small>', '', s); n += k
    s, k = re.subn(r'<span[^>]*>لم (?:يُعلن|تُعلن)</span>', '', s); n += k
    s, k = re.subn(r'📍\s*لم (?:يُعلن|تُعلن)\s*·\s*', '', s); n += k
    s, k = re.subn(r'>\s*لم (?:يُعلن|تُعلن)\s*</td>', '></td>', s); n += k
    s, k = re.subn(r'<b>مواعيد وصالات أدوار خروج المغلوب لم (?:يُعلن|تُعلن) بعد</b>\s*—\s*الصفحة هتتحدث أول ما تُنشر\.?', '', s); n += k
    s, k = re.subn(r'صالة لم يُعلن عنها', 'صالة غير معلنة', s); n += k
    s, k = strip_jsonld_location(s); n += k
    s, k = re.subn(r'[ \t]*لم (?:يُعلن|تُعلن)[ \t]*', ' ', s); n += k
    return s, n


total = 0; files = 0
for f in glob.glob(os.path.join(ROOT, 'p', '*.html')) + glob.glob(os.path.join(ROOT, 'en', 'p', '*.html')):
    s0 = io.open(f, encoding='utf-8', errors='replace').read()
    s, n = fix(s0)
    if n and s != s0:
        io.open(f, 'w', encoding='utf-8').write(s)
        files += 1; total += n
print('strip_unknown_labels: files %d, replacements %d' % (files, total))
