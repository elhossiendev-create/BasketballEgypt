# خطوات متوقفة في البيلد الليلي

آخر تحديث: 2026-12-07 · الملف ده هو المرجع: أي خطوة تتوقف في `daily.sh` لازم تتكتب هنا بنفس اليوم.

**القاعدة:** ممنوع أي خطوة تعيد كتابة عناوين الصفحات، أو تبني `sitemap.xml` كملف واحد، أو تلمس `robots.txt`. الفهرسة المعتمدة هي: 5 سايت مابات (`sitemap-players/matches/teams/news/pages.xml`) متجمعة في `sitemap.xml` كـ`sitemapindex`، و`robots.txt` فيه `Disallow: /_gen/`.

| # | الخطوة | الملف | سبب الإيقاف | المطلوب قبل الرجوع |
|---|--------|-------|-------------|--------------------|
| 1 | `seo_m.py` (هيد + تيل) | `/tmp/seo_m.py` | بيكتب `sitemap.xml` ملف واحد فيه 9,811 لينك منهم 4,833 صفحة مباراة، وبيكتب `robots.txt` من غير `Disallow: /_gen/` | يتأكد إنه بيكتب الـsitemapindex المكوّن من 5 ملفات، ويحافظ على سطر robots |
| 2 | `seo_p1.py` | `/tmp/seo_p1.py` | بيعيد كتابة عنوان كل صفحة لعنوان طويل محشو بكلمات وبيسيب النتيجة (مثال: «موعد ونتيجة ومكان مباراة ... - بطل المباراة: ...») | يتظبط قالب العنوان يبقى قصير وفيه النتيجة، ويتجرّب على 20 صفحة قبل التعميم |
| 3 | `seo_pages.py` (`POLL_LIVE=1`) | `/tmp/central/seo_pages.py` | نفس مشكلة العنوان الطويل المحشو، على كل صفحات الموقع | نفس شرط رقم 2 |
| 4 | `news_en_auto.py` | `/tmp/central/news_en_auto.py` | قرار المالك: مفيش أخبار أوتوماتيك لا عربي ولا إنجليزي | ما ترجعش |
| 5 | `news_link_on_match.py` | `/tmp/central/news_link_on_match.py` | بيرجّع لينكات `news-match`/`news-preview` جوه صفحات المباريات، والقرار إن الميزة ملغية | ما ترجعش |
| 6 | `academy_page.py` | `/tmp/central/academy_page.py` | محتاج `/tmp/central/academy_template.html` مش موجود؛ والصفحة أصلاً 404 | تتبني الصفحة صح لما المستخدم يطلبها |
| 7 | `slim_pages.py` | `/tmp/central/slim_pages.py` | بيضيف `<link rel=stylesheet href="/assets/shell-*.css">` مكرر كل تشغيل (مش idempotent) | يتظبط يتحقق إن اللينك موجود قبل ما يضيفه |
| 8 | `link_fix.py` | `/tmp/central/link_fix.py` | بيعمل href بايظ في صفحات الروت: `href="p/news.html"'` و`href="p/results.html"#d-premier` | يتصلح ويتراجع على 404.html وindex.html |
| 9 | `nav4.py` | `/tmp/nav4.py` | بيحوّل لينكات النافبار لـ`../index.html` في كل صفحة | يتراجع على عيّنة، والنافبار يفضل زي اللايف |
| 10 | `match_coach.py` | `/tmp/central/match_coach.py` | بيحقن سطر مدرب (`.mco`) في صفحات المباريات — محتوى مش متأكد منه من مصدر | يتأكد مصدر أسماء المدربين |
| 11 | `logo_apply.py` | `/tmp/central/logo_apply.py` | بيستبدل `<img>` اللوجو وينسى `alt="Egy Basketball"` | يتحفظ الـalt |
| 12 | `uni_basketball.py` + `menu_uni.py` | `/tmp/central/uni_basketball.py`, `/tmp/central/menu_uni.py` | بيضيفوا بند «كرة السلة الجامعية» في النافبار لكل الصفحات + صفحة هب مش معتمدة | موافقة المالك على البند والصفحة |
| 13 | توليد صفحات أوتوماتيك جديدة في `news_pages.py` | `/tmp/central/news_pages.py` (نسخة الريبو: `scripts/central/news_pages.py`) | كان بيولّد صفحة `news-match-*`/`news-preview-*` جديدة لكل ماتش ليه صف في جدول الأخبار (28 صفحة اتولدت ليلة 07/12) | **جارد متطبّق:** بيعيد بناء الصفحات الموجودة بس، وأي slug جديد بيبدأ بـ`match-` أو `preview-` بيتخطى |

## نقل السكربتات للريبو (2026-12-07)
- كل مولّدات البيلد بقت في الريبو: `scripts/*.py`، `scripts/central/`، `scripts/learn2/`، و`scripts/daily.sh` هو نقطة التشغيل.
- `scripts/daily.sh` بيعمل هايدريت لـ`/tmp/central` و`/tmp/learn2` من الريبو في بداية كل تشغيل (ما عدا `multi_v3.db` اللي بيفضل في /tmp)، و`/tmp/daily.sh` بقى شيم بيستدعي نسخة الريبو.
- ملاحظة أمان: مسارات الفولت اتشالت من السكربتات قبل الرفع، وبقت بتتقرأ من متغير البيئة `VAULT` (الافتراضي `~/.vault`). الملفات: `subcheck.sh`, `pages_deploy.sh`, `central/backup_api.py`.

## حالة «بانتظار النتيجة» (2026-12-07)
- المباراة اللي تاريخها عدّى وملهاش نتيجة مابقتش تظهر كـ«قادمة»: البادج بقى «بانتظار النتيجة» (EN: Awaiting result) من `scripts/central/match_card.py` (دالة `row`)، وقوايم المباريات بتفرّق بين الماضي والقادم بالتاريخ.
- ملفات القوالب الناقصة رجعت للريبو: `scripts/central/flt.html` و`flt_row.html` — كانوا ضايعين من /tmp وده كان بيوقف بناء `p/matches.html` من غير ما حد ياخد باله.

## ملاحظات تشغيل
- بعد إيقاف الخطوات دي، البيلد الكامل (هيد + تيل) بيطلع فرق عن اللايف مقداره: ختم «آخر تحديث» اليومي + إصلاح لينك 404، ومفيش أي تغيير في عنوان أو نافبار أو سايت ماب أو robots.
- النشر (Pages) بيعمل rsync لكل الشجرة، فمفيش `git add -A`: أي ملف مش متتبَّع بيتنشر برضه. صفحات الأخبار الأوتوماتيك الإنجليزية (en-news-match-*, en-news-rd-*) بتتمسح من الشجرة عشان ما تتنشرش.

## 2026-12-07 — API backup replaced by DB-file backup
- `backup_api.py` (nightly 00:40) fails with HTTP 401: the stored vault login "Basket directory admin (workers.dev)" no longer authenticates the admin API, and the user's passwords are never changed. Replaced by `scripts/central/backup_db.py`: sqlite hot backup of `multi_v3.db` -> gzip -> commit+push to the private backup repo (`/tmp/bk`), keeps last 14. Verified 2026-12-07: 1.6 MB gz, integrity_check ok, pushed.
- Reminder owed to the user: the admin API needs its password saved in the vault before the API-based backup/restore can work again.

## 2026-12-07 — verified_results_pages.py disabled
- Nightly step crashed: `/tmp/central/verified_results.json` was missing after a /tmp wipe (data file only lived in the backup repo). Restored into `scripts/central/verified_results.json` so it survives hydration.
- With the input present the script rebuilds `p/gharbia-u16-boys-results.html` and `p/beheira-u16-girls-results.html` worse than live: it drops the venue links, drops the share row, and rewrites title/og:title to the generic «الأخبار | Egy Basketball». Live pages kept as-is; the step is commented out in `daily.sh` until the generator matches the live template.

## 2026-12-07 (later) — verified_results_pages.py re-enabled
- Rebuilt to match the live template: keeps the page's own shell (head + share row) and only rewrites the results table; keeps an existing specific title and only replaces generic «الأخبار» ones.
- Venue links now come from the real venue pages (`p/v-*.html` titles, exact match after stripping «ملعب » and « لكرة السلة»), never a guess. Verified: gharbia page links v-201/v-202 exactly like live.
- Step un-commented in `daily.sh`. Input data `scripts/central/verified_results.json` lives in the repo so a /tmp wipe can't break it again.

## Box scores (added 2026-12-07)

Not part of the nightly build on purpose. The two pages are generated from the DB by
`scripts/central/box_score_pages.py` after `scripts/central/box_score_import.py` has loaded a
transcribed sheet (`data/box-scores/<date>-<slug>.json`). Both scripts are idempotent: re-running
the import replaces only the rows of the matches it owns, and the page script rewrites only the
`p/box-<match_id>.html` pages of matches that have box rows. Nothing else on the site is touched.

## 2026-12-08 — أربع مولّدات إنجليزي متعطلة (ملفات مصادر ناقصة)
- الخطوات المتعطلة في `scripts/daily.sh` (اتعلّقوا في 08/12): `central/news_en_champion.py`, `central/news_en_stars.py`, `central/news_en_nasr.py`, `central/news_en_anas.py`.
- السبب: الأربعة بيفتحوا `/tmp/central/u_fil.txt` و`u_yk.txt` و`u_y7.txt` (روابط المصادر اللي اتكتبت وقت بناء المقالات) والملفات دي كانت في /tmp وضاعت، وعمرها ما اتكومّتت في الريبو ولا في النسخة الاحتياطية. فالنتيجة `FileNotFoundError` كل ليلة من غير أي تأثير على الموقع.
- الصفحات الأربع موجودة وبتشتغل (كلها 200) ومش بتتعاد بناء كل ليلة:
  - `https://egybasketball.com/en/p/en-news-ittihad-alex-murtabit-champion-2026.html`
  - `https://egybasketball.com/en/p/en-news-stars-anas-osama-ehab-amin-murtabit-final-2026.html`
  - `https://egybasketball.com/en/p/en-news-nasr-city-zohour-murtabit-women-9-12-2026.html`
  - `https://egybasketball.com/en/p/en-news-anas-osama-role-ittihad-title-murtabit-final-2026.html`
- لو المستخدم طلب تعديل في أي واحدة منهم: نصلّحها وقتها (نجيب روابط المصادر أو نعيد بناء الصفحة من بيانات الموقع)، وبعدها ترجع الخطوة في `daily.sh`.

## 2026-12-09: automatic news generators (owner decision)
Disabled in scripts/daily.sh: news_matches.py, cairo_previews.py (both calls), news_u20g_day1.py, news_stage_roundup.py. No new news-match, news-preview or round-up page is generated. Existing pages are untouched. news_pages.py still renders the news table (manual articles).
Policy for new news (owner, 2026-12-09): written by hand only, and only for the important matches: finals and semi-finals, Al Ahly / Zamalek / big clubs, WBLA and national teams, and anything the owner names later. Extra emphasis on Al Ahly: more coverage and more news for their matches than for other clubs. Every other match gets the match page only.

## 2026-12-09: auto news pages out of the sitemaps (owner decision)
scripts/sitemap_guard.py removes every news-match-<id> and news-preview-<id> URL (Arabic and English) from sitemap-news.xml and sitemap-pages.xml. The pages stay live and noindex; only the sitemap entries go. daily.sh runs it at the end of every build so a regenerated sitemap cannot bring them back. Removed 2026-12-09: sitemap-news.xml 713 -> 265 urls, sitemap-pages.xml 3353 -> 3084 urls, and 0 automatic news url is left in either file. news-rd-* and news-leader-* are generated by news_stage_roundup.py and news_matches.py, so they were removed too (owner: remove all automatic news from the sitemaps).

## 2026-12-09: write only if changed (step 1)
scripts/_nowrite.py with scripts/sitecustomize.py (loaded through PYTHONPATH in daily.sh) buffers every file write and only touches the file when the bytes differ; each write logs WROTE or SAME to /tmp/central/writes.log. Measured: run 1 wrote 3744 files (453 were already identical); run 2 still changed 957 pages, so the generators that rewrite their own output are not idempotent yet. Run 2 families: news-match 225, club-c 171, v- 154, news-preview 84, st- 61, news-rd 54, t-team- 47.
Measured again 2026-12-09 with the database held still between runs: the second run changed 25 pages instead of 957 (st-N 10, v-N 3, en-v-N 3, match-venues and its EN twin, index.html, 4 club pages). Those are the remaining non-deterministic generators. team_links.py also crashes on a second consecutive run with KeyError: 23 (scripts/central/team_links.py:117).

## 2026-12-09: all site videos removed (owner decision)
Removed every video block (div.reel, figure.vidfig), the VideoObject JSON-LD, the og:video meta tags and the sitemap video entry, then deleted the 10 mp4 files in video/ (36.7 MB). Pages stay: p/16-days-activism.html, p/news-u14g-final-crowd-2026-12-07.html, p/s-alexandria-u20.html, p/s-cairo-u14.html, p/s-cairo-u14g.html, p/v-scoreboard.html and the two English twins. standings_video.py is disabled in daily.sh so no video block comes back. video/music/hiphop-beat-klaudux-cc0.mp3 was deleted on the owner decision (2026-12-09); video/music/CREDITS.txt keeps the attribution text only, and scripts/central/build_u14g_champion_reel.py still names the removed file while staying disabled. v-scoreboard.html keeps its text, no redirect, waiting for the owner decision.

## 2026-12-09 12:39: no news at all (owner decision)
No news is generated and none is written by hand from now on. The 1021 existing news pages (617 Arabic, 404 English) stay exactly as they are: no deletion, no merge, no edit.
Disabled in daily.sh: news_matches.py, cairo_previews.py (both calls), news_u20g_day1.py, news_stage_roundup.py, news_ahly_zamalek.py, news_series.py. Together with news_en_auto.py and news_link_on_match.py that is every script that inserts a row into the news table.
data/news-frozen.txt lists the 1021 pages. scripts/news_guard.py runs at the end of every build and prints any news page that appeared outside that list, or any frozen page that disappeared; it never deletes anything.
