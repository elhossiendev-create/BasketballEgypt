#!/bin/bash
# How many files the Cloudflare Pages mirror would upload (20,000 limit).
# Counts the repo minus what pages_deploy.sh excludes (.git/, scripts/, data/, .github/)
# minus the match pages the mirror prunes (no result in a past match, or orphan pages).
cd "${1:-/tmp/gm}" || exit 1
python3 - "$PWD" <<'PY'
import datetime, os, re, sqlite3, sys
root = sys.argv[1]
skip_dirs = {'.git', 'scripts', 'data', '.github'}
total = 0
for dp, dn, fn in os.walk(root):
    top = os.path.relpath(dp, root).split(os.sep)[0]
    if top in skip_dirs:
        continue
    total += len(fn)
today = datetime.date.today().isoformat()
ids, skip = set(), set()
try:
    c = sqlite3.connect('/tmp/central/multi_v3.db')
    for mid, d, sa in c.execute('select id, match_date, score_a from matches'):
        ids.add(mid)
        if sa is None and (not d or d < today):
            skip.add(mid)
except Exception:
    pass
pruned = 0
for base in ('p', 'en/p'):
    d = os.path.join(root, base)
    if not os.path.isdir(d):
        continue
    for f in os.listdir(d):
        m = re.fullmatch(r'm-(\d+)\.html', f)
        if m and (int(m.group(1)) in skip or int(m.group(1)) not in ids):
            pruned += 1
print("pages files: %d / 20000 (repo %d, mirror prunes %d match pages)" % (total - pruned, total, pruned))
if total - pruned >= 19000:
    print("WARNING: above 19000 (85% of the Cloudflare Pages limit)")
PY
