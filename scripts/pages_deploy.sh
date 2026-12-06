#!/bin/bash
# Nightly Cloudflare Pages backup deploy. GitHub Pages stays primary; this only mirrors /tmp/gm -> basket-egypt.pages.dev.
# On any failure: exit 1 (the wake prompt tells the agent to report to Main; GitHub is unaffected).
set -e
rsync -a --delete --exclude='.git/' /tmp/gm/ /tmp/pages-site/
export CLOUDFLARE_API_TOKEN=$(cat ${VAULT:-$HOME/.vault}/cloudflare-api-token-basket-egypt-directory-ac90cc/password)
export CLOUDFLARE_ACCOUNT_ID=abbaf8b8a64822be51b9d7f961efe48a
cd /tmp/pages-site
OUT=$(timeout 105 npx --yes wrangler pages deploy . --project-name=basket-egypt --branch=main --commit-dirty=true 2>&1) || { echo "$OUT" | tail -5; exit 1; }
echo "$OUT" | tail -2
echo "$OUT" | grep -q 'Deployment complete' || exit 1
curl -s -L -o /dev/null -w "verify: %{http_code}\n" "https://basket-egypt.pages.dev/p/matches.html"
