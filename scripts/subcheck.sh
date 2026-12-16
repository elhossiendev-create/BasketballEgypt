#!/bin/bash
# Submission watcher: reads the basket-directory KV directly (Cloudflare API, no admin key needed).
python3 "$(dirname "$0")/central/subcheck.py"
