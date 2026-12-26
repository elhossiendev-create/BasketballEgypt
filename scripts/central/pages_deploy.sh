#!/bin/bash
# Nightly Cloudflare Pages backup deploy. GitHub Pages stays primary; this only mirrors /tmp/gm -> basket-egypt.pages.dev.
# On any failure: exit 1 (the wake prompt tells the agent to report to Main; GitHub is unaffected).
set -e
rsync -a --delete --exclude='.git/' --exclude='.github/' \
  --exclude='scripts/' --exclude='docs/' --exclude='_gen/' \
  --exclude='giza-review.csv' --exclude='.recovered_matches.json' --exclude='*.xlsx' \
  --exclude='_config.yml' --exclude='Gemfile*' --exclude='node_modules/' \
  --exclude='p/m-*.html' --exclude='p/day-*.html' \
  /tmp/gm/ /tmp/pages-site/
# rsync --delete never removes excluded paths, so purge them from staging explicitly
rm -rf /tmp/pages-site/scripts /tmp/pages-site/docs /tmp/pages-site/_gen /tmp/pages-site/.github \
       /tmp/pages-site/giza-review.csv /tmp/pages-site/.recovered_matches.json /tmp/pages-site/_config.yml
find /tmp/pages-site -maxdepth 1 -name '*.xlsx' -delete
# mirror is a preview, not the full site (owner via Main 26 Dec 2026): individual match/day pages stay out
rm -f /tmp/pages-site/p/m-*.html /tmp/pages-site/p/day-*.html
cat > /tmp/pages-site/mirror-note.html <<'HTML'
<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="robots" content="noindex"><title>نسخة معاينة — Egy Basketball</title>
<style>body{font-family:system-ui,Tahoma,sans-serif;background:#FFF4E8;color:#1B2A41;margin:0;padding:40px;line-height:1.8}
h1{color:#E8590C;font-size:26px}a{color:#E8590C}</style></head><body>
<h1>دي نسخة معاينة، مش الموقع الرسمي</h1>
<p>الصفحة دي نسخة سريعة للمعاينة من موقع <strong>Egy Basketball</strong>. الموقع الرسمي الكامل — بكل صفحات الماتشات والنتايج — على
<a href="https://egybasketball.com/">egybasketball.com</a>.</p>
<p dir="ltr" style="text-align:left">This is a preview mirror, not the official site. The full site is
<a href="https://egybasketball.com/">egybasketball.com</a>.</p>
</body></html>
HTML
echo "mirror preview note written"
find /tmp/pages-site -type f | wc -l
export CLOUDFLARE_API_TOKEN=$(cat /home/sandbox/.vault/cloudflare-api-token-basket-egypt-directory-ac90cc/password)
export CLOUDFLARE_ACCOUNT_ID=abbaf8b8a64822be51b9d7f961efe48a
cd /tmp/pages-site
OUT=$(timeout 105 npx --yes wrangler pages deploy . --project-name=basket-egypt --branch=main --commit-dirty=true 2>&1) || { echo "$OUT" | tail -5; exit 1; }
echo "$OUT" | tail -2
echo "$OUT" | grep -q 'Deployment complete' || exit 1
curl -s -L -o /dev/null -w "verify: %{http_code}\n" "https://basket-egypt.pages.dev/p/matches.html"
