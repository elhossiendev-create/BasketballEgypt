#!/bin/bash
# How many files the Cloudflare Pages mirror would upload (20,000 limit).
# Excludes what pages_deploy.sh excludes: .git/, scripts/, data/, .github/.
cd "${1:-/tmp/gm}" || exit 1
N=$(find . -type f -not -path './.git/*' -not -path './scripts/*' -not -path './data/*' -not -path './.github/*' | wc -l)
echo "pages files: $N / 20000"
if [ "$N" -ge 19000 ]; then echo "WARNING: above 19000 (85% of the Cloudflare Pages limit)"; fi
