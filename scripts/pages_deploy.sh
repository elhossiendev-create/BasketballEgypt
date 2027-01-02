#!/bin/bash
# Nightly Cloudflare Pages backup deploy. GitHub Pages stays primary; this only mirrors /tmp/gm -> basket-egypt.pages.dev.
# On any failure: exit 1 (the wake prompt tells the agent to report to Main; GitHub is unaffected).
set -e
# Cloudflare Pages allows 20,000 files per deployment. Keep the mirror lean:
# code/tooling (scripts/), source data (data/) and CI config never need to be public.
# Publish gate (owner 19 Dec 2026): refuse to deploy a build whose match cards/pages show a recorded
# result as missing, a flipped score, or Arabic in an English title. Report always written.
python3 /tmp/gm/scripts/central/preflight_audit.py /tmp/gm --json > /tmp/central/audit_report.json 2>&1 || true
python3 /tmp/gm/scripts/central/preflight_audit.py /tmp/gm || { echo "AUDIT GATE FAILED — deploy blocked (see /tmp/central/audit_report.json)" >&2; exit 1; }
rsync -a --delete --exclude='.git/' --exclude='scripts/' --exclude='data/' --exclude='.github/' /tmp/gm/ /tmp/pages-site/
# Match pages with no result in finished tournaments, and orphan pages, are not published
# on the mirror (owner rule 19 Dec 2026). The repo and GitHub Pages keep them.
python3 /tmp/gm/scripts/central/pages_prune_matches.py /tmp/pages-site /tmp/central/multi_v3.db || true
# English match pages with zero GA4 views are not published on the mirror (owner 2 Jan 2027)
python3 /tmp/gm/scripts/central/pages_prune_en_matches.py /tmp/pages-site /tmp/gm/data/en-match-views-keep.txt || true
python3 /tmp/gm/scripts/central/prune_dead_news_cards.py /tmp/pages-site --apply || true
# Pruning can leave a link pointing at a page that is no longer in the mirror; repair the relative
# links that still have a real target (owner rule: no broken internal links).
python3 /tmp/gm/scripts/central/fix_local_links.py /tmp/pages-site --apply || true
python3 /tmp/gm/scripts/central/unlink_missing_targets.py /tmp/pages-site --apply || true
FILES=$(find /tmp/pages-site -type f | wc -l)
echo "pages files: $FILES / 20000"
if [ "$FILES" -ge 19900 ]; then
  echo "FATAL: $FILES files — Cloudflare Pages rejects a deployment at 20,000. Nothing was uploaded." >&2
  exit 1
fi
if [ "$FILES" -ge 19000 ]; then
  echo "WARNING: $FILES files — close to the 20,000 Cloudflare Pages limit (85%+). Trim before the next deploy." >&2
fi
export CLOUDFLARE_API_TOKEN=$(cat ${VAULT:-$HOME/.vault}/cloudflare-api-token-basket-egypt-directory-ac90cc/password)
export CLOUDFLARE_ACCOUNT_ID=abbaf8b8a64822be51b9d7f961efe48a
cd /tmp/pages-site
OUT=$(timeout 105 npx --yes wrangler pages deploy . --project-name=basket-egypt --branch=main --commit-dirty=true 2>&1) || { echo "$OUT" | tail -5; exit 1; }
echo "$OUT" | tail -2
echo "$OUT" | grep -q 'Deployment complete' || exit 1
curl -s -L -o /dev/null -w "verify: %{http_code}\n" "https://basket-egypt.pages.dev/p/matches.html"
