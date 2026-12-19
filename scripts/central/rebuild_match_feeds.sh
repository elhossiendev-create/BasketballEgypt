#!/bin/bash
# After recording ANY match result (any tournament, incl. WBLA/extra pages), rebuild every page
# that lists matches by date so finished matches show their score + «انتهت» instead of the time.
# Usage: bash scripts/central/rebuild_match_feeds.sh [ROOT]
set -e
ROOT=${1:-/tmp/gm}
python3 /tmp/central/matches_strip_row.py "$ROOT"
python3 /tmp/central/matches_en.py "$ROOT"
echo "match feeds rebuilt for $ROOT"
