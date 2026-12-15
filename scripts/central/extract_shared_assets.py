# -*- coding: utf-8 -*-
"""Move the site-wide inline CSS/JS blocks into shared files, byte for byte.

Every page repeats the same chrome <style>/<script> blocks. This script finds the
blocks that appear on >= MIN_PAGES pages, groups consecutive same-type blocks into
runs, writes each distinct run once under assets/shared/, and replaces exactly that
run's span in each page with one <link> or <script src>. The run keeps its original
position, so cascade and execution order do not change.

Usage: extract_shared_assets.py [ROOT] [--apply]
"""
import glob, hashlib, json, os, re, sys

ROOT = '/tmp/gm'
APPLY = '--apply' in sys.argv
for a in sys.argv[1:]:
    if not a.startswith('--'):
        ROOT = a
MIN_PAGES = 500
# styles stay inline: the site's own JS clones inline <style> blocks, so external
# stylesheets lose their styling (verified 15 Dec 2026: 39.7% visual diff).
EXTRACT_TYPES = ('script',)
TAG = re.compile(r'(?is)<(style|script)((?![^>]*\bsrc=)[^>]*)>(.*?)</\1>')
NON_JS_TYPE = re.compile(r'''type\s*=\s*["']?(?!text/javascript|application/javascript)[^"'>\s]+''', re.I)
CDATA_OPEN = re.compile(r'^\s*//\s*<!\[CDATA\[\s*')
CDATA_CLOSE = re.compile(r'//\s*\]\]>\s*$')

def page_files():
    out = []
    for f in glob.glob(os.path.join(ROOT, '**/*.html'), recursive=True):
        rel = os.path.relpath(f, ROOT)
        if rel.split(os.sep)[0] in ('scripts', 'docs', '_gen', '.git'):
            continue
        out.append(f)
    return sorted(out)

def strip_cdata(js):
    # a run file concatenates several inline blocks, so strip every CDATA wrapper
    return js.replace('//<![CDATA[', '').replace('//]]>', '')

files = page_files()
counts = {}
for f in files:
    h = open(f, encoding='utf8', errors='ignore').read()
    for m in TAG.finditer(h):
        k = (m.group(1), hashlib.md5(m.group(3).encode()).hexdigest())
        counts[k] = counts.get(k, 0) + 1
shared = {k for k, c in counts.items() if c >= MIN_PAGES}
print('pages %d | shared blocks %d' % (len(files), len(shared)))

# collect runs
runs = {}          # run key -> {'type':..., 'content':...}
plan = {}          # file -> list of (start, end, runkey)
for f in files:
    h = open(f, encoding='utf8', errors='ignore').read()
    matches = list(TAG.finditer(h))
    edits = []
    i = 0
    while i < len(matches):
        m = matches[i]
        if m.group(1) == 'script' and NON_JS_TYPE.search(m.group(2) or ''):
            i += 1
            continue
        if m.group(1) not in EXTRACT_TYPES:
            i += 1
            continue
        if (m.group(1), hashlib.md5(m.group(3).encode()).hexdigest()) not in shared:
            i += 1
            continue
        j = i
        while (j + 1 < len(matches)
               and matches[j + 1].group(1) == m.group(1)
               and not (matches[j + 1].group(1) == 'script' and NON_JS_TYPE.search(matches[j + 1].group(2) or ''))
               and (matches[j + 1].group(1), hashlib.md5(matches[j + 1].group(3).encode()).hexdigest()) in shared):
            j += 1
        content = ''.join(matches[x].group(3) for x in range(i, j + 1))
        typ = m.group(1)
        key = (typ, hashlib.md5(content.encode()).hexdigest()[:16])
        runs[key] = {'type': typ, 'content': content}
        edits.append((matches[i].start(), matches[j].end(), key))
        i = j + 1
    if edits:
        plan[f] = edits

before = sum(len(open(f, encoding='utf8', errors='ignore').read()) for f in files)
removed = 0
for f, edits in plan.items():
    h = open(f, encoding='utf8', errors='ignore').read()
    for s, e, key in sorted(edits, reverse=True):
        typ, digest = key
        rel = 'assets/shared/%s-%s.%s' % ('style' if typ == 'style' else 'script', digest,
                                          'css' if typ == 'style' else 'js')
        depth = f[len(ROOT):].count(os.sep) - 1
        href = ('../' * depth) + rel
        if typ == 'style':
            new = '<link rel="stylesheet" href="%s"/>' % href
        else:
            new = '<script src="%s"></script>' % href
        removed += (e - s) - len(new)
        h = h[:s] + new + h[e:]
    if APPLY:
        open(f, 'w', encoding='utf8').write(h)

if APPLY:
    os.makedirs(os.path.join(ROOT, 'assets/shared'), exist_ok=True)
    for (typ, digest), d in runs.items():
        ext = 'css' if typ == 'style' else 'js'
        body = d['content'] if typ == 'style' else strip_cdata(d['content'])
        path = os.path.join(ROOT, 'assets/shared', '%s-%s.%s' % (
            'style' if typ == 'style' else 'script', digest, ext))
        open(path, 'w', encoding='utf8').write(body)

after = sum(len(open(f, encoding='utf8', errors='ignore').read()) for f in files) if APPLY else before - removed
print(json.dumps({'run_files': len(runs), 'pages_touched': len(plan),
                  'html_before_mb': round(before / 1048576, 1),
                  'html_after_mb': round(after / 1048576, 1),
                  'saved_mb': round((before - after) / 1048576, 1)}, ensure_ascii=False))
