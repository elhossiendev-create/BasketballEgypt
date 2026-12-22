#!/bin/bash
# After recording ANY match result (any tournament): rebuild every page that lists matches by date,
# the competition hub, and the result line on the match page — then run the publish gate.
# Owner rule (21 Dec 2026): a recorded result must never leave a feed card showing no score.
# Usage: bash scripts/central/after_result.sh [ROOT]
set -e
ROOT=${1:-/tmp/gm}
S=$ROOT/scripts
python3 $S/central/matches_strip_row.py "$ROOT" >&2 || true   # p/matches.html + homepage strip + p/matches-*.html
python3 $S/central/matches_en.py "$ROOT" >&2 || true          # English match centre
python3 $S/central/superleague_hub.py "$ROOT" >&2 || true     # competition hub (table + latest results)
python3 $S/central/stage_card_rescore.py "$ROOT" >&2 || true   # a finished match shows its score on the stage page card too
python3 $S/central/match_result_inject.py "$ROOT" --apply >&2 || true   # result line on the match page
python3 $S/central/preflight_audit.py "$ROOT" >&2             # exit 1 if any feed still shows a finished match without its score
