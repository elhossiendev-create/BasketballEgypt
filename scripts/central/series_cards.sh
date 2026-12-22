#!/bin/bash
# Render every «من قلب الملعب» card from data/opinion-series.json (1080x1350, site identity, series tag).
# Usage: bash scripts/central/series_cards.sh [ROOT]
set -e
ROOT=${1:-/tmp/gm}
python3 - "$ROOT" <<'PY'
import json, os, subprocess, sys
ROOT = sys.argv[1]
d = json.load(open(os.path.join(ROOT, 'data/opinion-series.json'), encoding='utf-8'))
for c in d['cards']:
    cmd = [sys.executable, os.path.join(ROOT, 'scripts/central/opinion_cover.py'),
           '--layout', c['layout'], '--series', d['series'], '--digits', 'en',
           '--out', os.path.join(ROOT, c['out'])]
    if c['layout'] == 'guest':
        cmd += ['--name', c['name'], '--sub', d['sub']]
        if c.get('role'):
            cmd += ['--role', c['role']]
    subprocess.run(cmd, check=True)
PY
