# -*- coding: utf-8 -*-
"""قاعدة إملائية لأسماء اللاعبات/اللاعبين على كل الصفحات (قرار المالك ٢ يناير ٢٠٢٧).

«جودي محمد» بالياء المكسورة، مش «جودى». السكربت بيمشي على كل صفحات الموقع والملفات النصية
ويصلّح الإملاء، فالقاعدة بتفضل سارية على أي صفحة جديدة. idempotent.

Usage: name_spelling_guard.py [ROOT] [--apply]
"""
import glob, os, sys

ROOT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/gm').rstrip('/')
APPLY = '--apply' in sys.argv
SKIP = ('scripts', 'templates', 'node_modules', '.git', 'data')

RULES = [('جودى', 'جودي')]

changed = files = 0
for path in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True) + \
            glob.glob(os.path.join(ROOT, '**', '*.json'), recursive=True):
    rel = os.path.relpath(path, ROOT).split(os.sep)
    if any(part in SKIP for part in rel[:-1]):
        continue
    try:
        s = open(path, encoding='utf8').read()
    except (UnicodeDecodeError, OSError):
        continue
    t = s
    for wrong, right in RULES:
        t = t.replace(wrong, right)
    if t != s:
        files += 1
        changed += sum(s.count(w) for w, _ in RULES)
        if APPLY:
            open(path, 'w', encoding='utf8').write(t)

print('name_spelling_guard: %d replacement(s) in %d file(s)%s' % (changed, files, '' if APPLY else ' [dry-run]'))
